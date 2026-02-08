from flask import Blueprint, request, jsonify, send_file, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from werkzeug.utils import secure_filename
from models import db, User, File, CheckLog
from utils.file_processor import extract_text_from_file, count_words, call_ai_api, generate_pdf_report
from datetime import datetime, timedelta
import os
import uuid

files_bp = Blueprint('files', __name__)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in current_app.config['ALLOWED_EXTENSIONS']

@files_bp.route('/upload', methods=['POST'])
@jwt_required()
def upload_file():
    """上传文件并处理"""
    current_user_id = get_jwt_identity()
    user = User.query.get(current_user_id)
    
    if not user:
        return jsonify({'error': '用户不存在'}), 404
    
    if user.is_blocked:
        return jsonify({'error': '账户已被封禁'}), 403
    
    # 检查点数
    points_required = current_app.config['POINTS_PER_CHECK']
    if user.points < points_required:
        return jsonify({'error': f'点数不足，需要{points_required}点'}), 400
    
    if 'file' not in request.files:
        return jsonify({'error': '没有上传文件'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': '文件名为空'}), 400
    
    if not allowed_file(file.filename):
        return jsonify({'error': '不支持的文件格式，仅支持.docx和.txt'}), 400
    
    try:
        # 保存文件
        filename = secure_filename(file.filename)
        unique_filename = f"{uuid.uuid4()}_{filename}"
        file_path = os.path.join(current_app.config['UPLOAD_FOLDER'], unique_filename)
        file.save(file_path)
        file_size = os.path.getsize(file_path)
        
        # 提取文本
        text = extract_text_from_file(file_path, filename)
        text_stats = count_words(text)
        
        # 字数校验（例如：最少100字，最多50000字）
        if text_stats['word_count'] < 100:
            os.remove(file_path)
            return jsonify({'error': '文件字数过少，至少需要100字'}), 400
        
        if text_stats['word_count'] > 50000:
            os.remove(file_path)
            return jsonify({'error': '文件字数过多，最多支持50000字'}), 400
        
        # 扣除点数
        user.points -= points_required
        db.session.commit()
        
        # 创建文件记录
        file_record = File(
            user_id=user.id,
            filename=unique_filename,
            original_filename=filename,
            file_path=file_path,
            file_size=file_size,
            word_count=text_stats['word_count'],
            status='processing',
            delete_at=datetime.utcnow() + timedelta(hours=current_app.config['FILE_DELETE_HOURS'])
        )
        db.session.add(file_record)
        
        # 记录检测日志
        check_log = CheckLog(
            user_id=user.id,
            file_id=file_record.id,
            points_used=points_required
        )
        db.session.add(check_log)
        db.session.commit()
        
        # 调用AI API
        try:
            ai_analysis = call_ai_api(text)
        except Exception as e:
            file_record.status = 'failed'
            db.session.commit()
            return jsonify({'error': f'AI检测失败: {str(e)}'}), 500
        
        # 生成PDF报告
        pdf_filename = f"{uuid.uuid4()}.pdf"
        pdf_path = os.path.join(current_app.config['PDF_FOLDER'], pdf_filename)
        
        try:
            file_info = {
                'original_filename': filename,
                'file_size': file_size
            }
            generate_pdf_report(file_info, text_stats, ai_analysis, pdf_path)
            file_record.pdf_path = pdf_path
            file_record.status = 'completed'
        except Exception as e:
            file_record.status = 'failed'
            db.session.commit()
            return jsonify({'error': f'PDF生成失败: {str(e)}'}), 500
        
        # 设置PDF删除时间
        file_record.delete_at = datetime.utcnow() + timedelta(hours=current_app.config['FILE_DELETE_HOURS'])
        db.session.commit()
        
        return jsonify({
            'message': '文件处理成功',
            'file': file_record.to_dict(),
            'summary': {
                'ai_score': ai_analysis['overall_score'],
                'human_score': ai_analysis['human_score'],
                'word_count': text_stats['word_count']
            }
        }), 200
        
    except Exception as e:
        db.session.rollback()
        # 清理可能已创建的文件
        if 'file_path' in locals() and os.path.exists(file_path):
            try:
                os.remove(file_path)
            except:
                pass
        return jsonify({'error': f'处理失败: {str(e)}'}), 500

@files_bp.route('/download/<int:file_id>', methods=['GET'])
@jwt_required()
def download_pdf(file_id):
    """下载PDF报告"""
    current_user_id = get_jwt_identity()
    file_record = File.query.get_or_404(file_id)
    
    # 检查权限
    if file_record.user_id != current_user_id:
        user = User.query.get(current_user_id)
        if not user or not user.is_admin:
            return jsonify({'error': '无权访问此文件'}), 403
    
    if not file_record.pdf_path or not os.path.exists(file_record.pdf_path):
        return jsonify({'error': 'PDF文件不存在'}), 404
    
    return send_file(
        file_record.pdf_path,
        as_attachment=True,
        download_name=f"AI检测报告_{file_record.original_filename}.pdf",
        mimetype='application/pdf'
    )

@files_bp.route('/list', methods=['GET'])
@jwt_required()
def list_files():
    """获取用户的文件列表"""
    current_user_id = get_jwt_identity()
    files = File.query.filter_by(user_id=current_user_id).order_by(File.created_at.desc()).all()
    
    return jsonify({
        'files': [f.to_dict() for f in files]
    }), 200

@files_bp.route('/<int:file_id>', methods=['GET'])
@jwt_required()
def get_file(file_id):
    """获取文件详情"""
    current_user_id = get_jwt_identity()
    file_record = File.query.get_or_404(file_id)
    
    # 检查权限
    if file_record.user_id != current_user_id:
        user = User.query.get(current_user_id)
        if not user or not user.is_admin:
            return jsonify({'error': '无权访问此文件'}), 403
    
    return jsonify({'file': file_record.to_dict()}), 200

