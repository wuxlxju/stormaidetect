from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db, User, Payment
from datetime import datetime
import uuid

payment_bp = Blueprint('payment', __name__)

@payment_bp.route('/create-order', methods=['POST'])
@jwt_required()
def create_order():
    """创建支付订单"""
    current_user_id = get_jwt_identity()
    user = User.query.get(current_user_id)
    
    if not user:
        return jsonify({'error': '用户不存在'}), 404
    
    data = request.get_json()
    amount = data.get('amount')  # 支付金额（元）
    payment_method = data.get('payment_method')  # wechat 或 alipay
    
    if not amount or amount <= 0:
        return jsonify({'error': '支付金额无效'}), 400
    
    if payment_method not in ['wechat', 'alipay']:
        return jsonify({'error': '支付方式无效'}), 400
    
    # 计算点数（例如：1元 = 10点）
    points_rate = 10
    base_points = int(amount * points_rate)
    
    # 计算赠送点数
    bonus = 0
    if amount >= 200:
        bonus = 400
    elif amount >= 100:
        bonus = 150
    elif amount >= 50:
        bonus = 50
    
    points = base_points + bonus
    
    # 生成订单号
    transaction_id = f"{payment_method}_{uuid.uuid4().hex[:16]}"
    
    # 创建支付记录
    payment = Payment(
        user_id=user.id,
        amount=amount,
        points=points,
        payment_method=payment_method,
        transaction_id=transaction_id,
        status='pending'
    )
    db.session.add(payment)
    db.session.commit()
    
    # 这里应该调用实际的支付接口（微信/支付宝）
    # 返回支付信息（实际应该返回支付二维码或支付链接）
    payment_data = {
        'order_id': transaction_id,
        'amount': amount,
        'points': points,
        'payment_method': payment_method,
        # 实际应该返回支付二维码URL或支付链接
        'payment_url': f'/mock-payment/{transaction_id}'  # 模拟
    }
    
    return jsonify({
        'message': '订单创建成功',
        'payment': payment_data
    }), 200

@payment_bp.route('/status/<transaction_id>', methods=['GET'])
@jwt_required()
def payment_status(transaction_id):
    """查询支付状态"""
    current_user_id = get_jwt_identity()
    payment = Payment.query.filter_by(transaction_id=transaction_id).first()
    
    if not payment:
        return jsonify({'error': '订单不存在'}), 404
    
    if payment.user_id != current_user_id:
        return jsonify({'error': '无权访问此订单'}), 403
    
    return jsonify({
        'status': payment.status,
        'amount': payment.amount,
        'points': payment.points,
        'created_at': payment.created_at.isoformat() if payment.created_at else None,
        'completed_at': payment.completed_at.isoformat() if payment.completed_at else None
    }), 200

@payment_bp.route('/callback', methods=['POST'])
def payment_callback():
    """支付回调（由支付平台调用）"""
    # 这里应该验证支付平台的签名
    data = request.get_json()
    transaction_id = data.get('transaction_id')
    status = data.get('status')  # success 或 failed
    
    if not transaction_id:
        return jsonify({'error': '缺少订单号'}), 400
    
    payment = Payment.query.filter_by(transaction_id=transaction_id).first()
    if not payment:
        return jsonify({'error': '订单不存在'}), 404
    
    if payment.status != 'pending':
        return jsonify({'error': '订单已处理'}), 400
    
    if status == 'success':
        # 支付成功，增加用户点数
        user = User.query.get(payment.user_id)
        if user:
            user.points += payment.points
            payment.status = 'completed'
            payment.completed_at = datetime.utcnow()
            db.session.commit()
            return jsonify({'message': '支付成功'}), 200
    
    payment.status = 'failed'
    db.session.commit()
    return jsonify({'error': '支付失败'}), 400

@payment_bp.route('/history', methods=['GET'])
@jwt_required()
def payment_history():
    """获取支付历史"""
    current_user_id = get_jwt_identity()
    payments = Payment.query.filter_by(user_id=current_user_id).order_by(Payment.created_at.desc()).all()
    
    return jsonify({
        'payments': [{
            'id': p.id,
            'amount': p.amount,
            'points': p.points,
            'payment_method': p.payment_method,
            'status': p.status,
            'created_at': p.created_at.isoformat() if p.created_at else None,
            'completed_at': p.completed_at.isoformat() if p.completed_at else None
        } for p in payments]
    }), 200

@payment_bp.route('/mock-complete/<transaction_id>', methods=['POST'])
@jwt_required()
def mock_complete_payment(transaction_id):
    """模拟完成支付（仅用于开发测试）"""
    current_user_id = get_jwt_identity()
    payment = Payment.query.filter_by(transaction_id=transaction_id).first()
    
    if not payment:
        return jsonify({'error': '订单不存在'}), 404
    
    if payment.user_id != current_user_id:
        return jsonify({'error': '无权访问此订单'}), 403
    
    if payment.status != 'pending':
        return jsonify({'error': '订单已处理'}), 400
    
    # 模拟支付成功
    user = User.query.get(payment.user_id)
    if user:
        user.points += payment.points
        payment.status = 'completed'
        payment.completed_at = datetime.utcnow()
        db.session.commit()
        return jsonify({'message': '支付成功', 'points': user.points}), 200
    
    return jsonify({'error': '用户不存在'}), 404
