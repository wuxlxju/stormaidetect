from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db, User, File, CheckLog, Payment
from datetime import datetime, timedelta
from sqlalchemy import func

admin_bp = Blueprint('admin', __name__)

from functools import wraps

def admin_required(f):
    """管理员权限装饰器"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        current_user_id = get_jwt_identity()
        user = User.query.get(current_user_id)
        if not user or not user.is_admin:
            return jsonify({'error': '需要管理员权限'}), 403
        return f(*args, **kwargs)
    return decorated_function

@admin_bp.route('/dashboard', methods=['GET'])
@jwt_required()
@admin_required
def dashboard():
    """获取仪表盘数据"""
    today = datetime.utcnow().date()
    yesterday = today - timedelta(days=1)
    
    # 总用户数
    total_users = User.query.count()
    
    # 今日新增用户
    new_users_today = User.query.filter(func.date(User.created_at) == today).count()
    
    # 今日检测文件数
    files_today = File.query.filter(func.date(File.created_at) == today).count()
    
    # 今日访问量（检测日志数）
    checks_today = CheckLog.query.filter(func.date(CheckLog.created_at) == today).count()
    
    # 昨日数据（用于对比）
    new_users_yesterday = User.query.filter(func.date(User.created_at) == yesterday).count()
    files_yesterday = File.query.filter(func.date(File.created_at) == yesterday).count()
    checks_yesterday = CheckLog.query.filter(func.date(CheckLog.created_at) == yesterday).count()
    
    # 最近7天的数据
    seven_days_ago = today - timedelta(days=7)
    recent_files = db.session.query(
        func.date(File.created_at).label('date'),
        func.count(File.id).label('count')
    ).filter(File.created_at >= seven_days_ago).group_by(func.date(File.created_at)).all()
    
    recent_users = db.session.query(
        func.date(User.created_at).label('date'),
        func.count(User.id).label('count')
    ).filter(User.created_at >= seven_days_ago).group_by(func.date(User.created_at)).all()
    
    return jsonify({
        'total_users': total_users,
        'new_users_today': new_users_today,
        'new_users_yesterday': new_users_yesterday,
        'files_today': files_today,
        'files_yesterday': files_yesterday,
        'checks_today': checks_today,
        'checks_yesterday': checks_yesterday,
        'recent_files': [{'date': str(r.date), 'count': r.count} for r in recent_files],
        'recent_users': [{'date': str(r.date), 'count': r.count} for r in recent_users]
    }), 200

@admin_bp.route('/users', methods=['GET'])
@jwt_required()
@admin_required
def list_users():
    """获取用户列表"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    search = request.args.get('search', '').strip()
    
    query = User.query
    
    if search:
        query = query.filter(User.email.contains(search))
    
    pagination = query.order_by(User.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    return jsonify({
        'users': [u.to_dict() for u in pagination.items],
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    }), 200

@admin_bp.route('/users/<int:user_id>/block', methods=['POST'])
@jwt_required()
@admin_required
def block_user(user_id):
    """封禁/解封用户"""
    user = User.query.get_or_404(user_id)
    data = request.get_json()
    is_blocked = data.get('is_blocked', True)
    
    user.is_blocked = is_blocked
    db.session.commit()
    
    return jsonify({
        'message': '操作成功',
        'user': user.to_dict()
    }), 200

@admin_bp.route('/users/<int:user_id>/points', methods=['POST'])
@jwt_required()
@admin_required
def update_user_points(user_id):
    """手动修改用户点数"""
    user = User.query.get_or_404(user_id)
    data = request.get_json()
    points = data.get('points')
    
    if points is None:
        return jsonify({'error': '点数不能为空'}), 400
    
    if points < 0:
        return jsonify({'error': '点数不能为负数'}), 400
    
    user.points = points
    db.session.commit()
    
    return jsonify({
        'message': '点数更新成功',
        'user': user.to_dict()
    }), 200

@admin_bp.route('/files', methods=['GET'])
@jwt_required()
@admin_required
def list_all_files():
    """获取所有文件列表"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    pagination = File.query.order_by(File.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    return jsonify({
        'files': [f.to_dict() for f in pagination.items],
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    }), 200

