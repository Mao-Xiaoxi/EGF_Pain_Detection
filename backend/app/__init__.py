from flask import Flask
from flask_jwt_extended import JWTManager
from flask_cors import CORS
from flask_socketio import SocketIO
from config.config import Config

from .api.auth_routes import auth_bp
from .db.base import db


socketio = SocketIO(
    cors_allowed_origins="*"
)

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # 初始化数据库
    db.init_app(app)

    jwt = JWTManager(app)

    CORS(app)

    app.register_blueprint(auth_bp)

    socketio.init_app(app)

    # 创建数据库表
    with app.app_context():
        db.create_all()
        
        # 创建默认管理员用户
        from .models.user_model import User
        from werkzeug.security import generate_password_hash
        
        # 检查是否已存在admin用户
        admin_user = User.query.filter_by(username='admin').first()
        if not admin_user:
            # 创建admin用户，密码设为'123456'
            admin_user = User(
                username='admin',
                password_hash=generate_password_hash('123456')
            )
            db.session.add(admin_user)
            db.session.commit()
            print("✅ 已创建默认管理员用户: admin/admin123")

    return app