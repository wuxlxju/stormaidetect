from flask import Flask
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from config import Config
from models import db
from extensions import mail
from routes.auth import auth_bp
from routes.files import files_bp
from routes.admin import admin_bp
from routes.payment import payment_bp
from scheduler import init_scheduler
import os

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    
    # 初始化扩展
    db.init_app(app)
    CORS(app, resources={r"/api/*": {"origins": "*"}})
    jwt = JWTManager(app)
    mail.init_app(app)
    
    # 注册蓝图
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(files_bp, url_prefix='/api/files')
    app.register_blueprint(admin_bp, url_prefix='/api/admin')
    app.register_blueprint(payment_bp, url_prefix='/api/payment')
    
    # 创建必要的目录
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    os.makedirs(app.config['PDF_FOLDER'], exist_ok=True)
    
    # 初始化定时任务
    init_scheduler(app)
    
    # 创建数据库表
    with app.app_context():
        db.create_all()
        # 创建默认管理员账户（如果不存在）
        from models import User
        admin = User.query.filter_by(email='admin@aicheck.com').first()
        if not admin:
            admin = User(
                email='admin@aicheck.com',
                password_hash=User.hash_password('admin123456'),
                is_admin=True,
                points=10000
            )
            db.session.add(admin)
            db.session.commit()
    
    return app

app = create_app()

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000, threaded=True)

