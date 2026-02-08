from flask_mail import Message
from flask import current_app
from extensions import mail

def send_reset_password_email(user_email, reset_token):
    """发送密码重置邮件"""
    msg = Message(
        subject='AI检测平台 - 密码重置',
        recipients=[user_email],
        html=f"""
        <html>
        <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
            <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                <h2 style="color: #2c3e50;">密码重置请求</h2>
                <p>您请求重置密码，请点击下面的链接：</p>
                <p>
                    <a href="{current_app.config.get('FRONTEND_URL', 'http://localhost:3000')}/reset-password?token={reset_token}" 
                       style="display: inline-block; padding: 12px 24px; background-color: #3498db; color: white; text-decoration: none; border-radius: 5px;">
                        重置密码
                    </a>
                </p>
                <p>如果按钮无法点击，请复制以下链接到浏览器：</p>
                <p style="word-break: break-all; color: #7f8c8d;">
                    {current_app.config.get('FRONTEND_URL', 'http://localhost:3000')}/reset-password?token={reset_token}
                </p>
                <p style="color: #95a5a6; font-size: 12px; margin-top: 30px;">
                    此链接将在24小时后过期。如果您没有请求重置密码，请忽略此邮件。
                </p>
            </div>
        </body>
        </html>
        """
    )
    try:
        mail.send(msg)
        return True
    except Exception as e:
        print(f"发送邮件失败: {str(e)}")
        return False

def send_verification_email(user_email, verification_token):
    """发送邮箱验证邮件"""
    msg = Message(
        subject='AI检测平台 - 邮箱验证',
        recipients=[user_email],
        html=f"""
        <html>
        <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
            <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                <h2 style="color: #2c3e50;">欢迎注册AI检测平台</h2>
                <p>请点击下面的链接验证您的邮箱：</p>
                <p>
                    <a href="{current_app.config.get('FRONTEND_URL', 'http://localhost:3000')}/verify-email?token={verification_token}" 
                       style="display: inline-block; padding: 12px 24px; background-color: #27ae60; color: white; text-decoration: none; border-radius: 5px;">
                        验证邮箱
                    </a>
                </p>
                <p style="color: #95a5a6; font-size: 12px; margin-top: 30px;">
                    如果您没有注册此账户，请忽略此邮件。
                </p>
            </div>
        </body>
        </html>
        """
    )
    try:
        mail.send(msg)
        return True
    except Exception as e:
        print(f"发送邮件失败: {str(e)}")
        return False

