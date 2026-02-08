from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, create_refresh_token, jwt_required, get_jwt_identity
from models import db, User
from utils.email_service import send_reset_password_email
from datetime import datetime, timedelta
import secrets

auth_bp = Blueprint('auth', __name__)

# 存储重置密码token（生产环境应使用Redis）
reset_tokens = {}

@auth_bp.route('/register', methods=['POST'])
def register():
    """用户注册"""
    data = request.get_json()
    email = data.get('email', '').strip().lower()
    password = data.get('password', '')
    
    if not email or not password:
        return jsonify({'error': '邮箱和密码不能为空'}), 400
    
    if len(password) < 6:
        return jsonify({'error': '密码长度至少6位'}), 400
    
    # 检查邮箱是否已注册
    if User.query.filter_by(email=email).first():
        return jsonify({'error': '该邮箱已被注册'}), 400
    
    # 创建新用户
    try:
        user = User(
            email=email,
            password_hash=User.hash_password(password),
            points=0  # 新用户0点数
        )
        db.session.add(user)
        db.session.commit()
        
        # 生成访问令牌
        access_token = create_access_token(identity=user.id)
        refresh_token = create_refresh_token(identity=user.id)
        
        return jsonify({
            'message': '注册成功',
            'access_token': access_token,
            'refresh_token': refresh_token,
            'user': user.to_dict()
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'注册失败: {str(e)}'}), 500

@auth_bp.route('/login', methods=['POST'])
def login():
    """用户登录"""
    data = request.get_json()
    email = data.get('email', '').strip().lower()
    password = data.get('password', '')
    
    if not email or not password:
        return jsonify({'error': '邮箱和密码不能为空'}), 400
    
    user = User.query.filter_by(email=email).first()
    
    if not user or not user.check_password(password):
        return jsonify({'error': '邮箱或密码错误'}), 401
    
    if user.is_blocked:
        return jsonify({'error': '账户已被封禁'}), 403
    
    # 更新最后登录时间
    user.last_login = datetime.utcnow()
    db.session.commit()
    
    # 生成访问令牌
    access_token = create_access_token(identity=user.id)
    refresh_token = create_refresh_token(identity=user.id)
    
    return jsonify({
        'access_token': access_token,
        'refresh_token': refresh_token,
        'user': user.to_dict()
    }), 200

@auth_bp.route('/forgot-password', methods=['POST'])
def forgot_password():
    """忘记密码 - 发送重置邮件"""
    data = request.get_json()
    email = data.get('email', '').strip().lower()
    
    if not email:
        return jsonify({'error': '请输入邮箱'}), 400
    
    user = User.query.filter_by(email=email).first()
    
    if user:
        # 生成重置token
        reset_token = secrets.token_urlsafe(32)
        reset_tokens[reset_token] = {
            'user_id': user.id,
            'expires_at': datetime.utcnow() + timedelta(hours=24)
        }
        
        # 发送邮件
        if send_reset_password_email(email, reset_token):
            return jsonify({'message': '密码重置邮件已发送，请查收'}), 200
        else:
            return jsonify({'error': '邮件发送失败，请稍后重试'}), 500
    
    # 即使用户不存在也返回成功，防止邮箱枚举
    return jsonify({'message': '如果该邮箱已注册，密码重置邮件已发送'}), 200

@auth_bp.route('/reset-password', methods=['POST'])
def reset_password():
    """重置密码"""
    data = request.get_json()
    token = data.get('token')
    new_password = data.get('password')
    
    if not token or not new_password:
        return jsonify({'error': 'token和密码不能为空'}), 400
    
    if len(new_password) < 6:
        return jsonify({'error': '密码长度至少6位'}), 400
    
    # 验证token
    token_data = reset_tokens.get(token)
    if not token_data:
        return jsonify({'error': '无效或过期的重置链接'}), 400
    
    if datetime.utcnow() > token_data['expires_at']:
        del reset_tokens[token]
        return jsonify({'error': '重置链接已过期'}), 400
    
    # 重置密码
    user = User.query.get(token_data['user_id'])
    if user:
        user.password_hash = User.hash_password(new_password)
        db.session.commit()
        del reset_tokens[token]
        return jsonify({'message': '密码重置成功'}), 200
    
    return jsonify({'error': '用户不存在'}), 404

@auth_bp.route('/refresh', methods=['POST'])
@jwt_required(refresh=True)
def refresh():
    """刷新访问令牌"""
    current_user_id = get_jwt_identity()
    new_token = create_access_token(identity=current_user_id)
    return jsonify({'access_token': new_token}), 200

@auth_bp.route('/me', methods=['GET'])
@jwt_required()
def get_current_user():
    """获取当前用户信息"""
    current_user_id = get_jwt_identity()
    user = User.query.get(current_user_id)
    
    if not user:
        return jsonify({'error': '用户不存在'}), 404
    
    return jsonify({'user': user.to_dict()}), 200

