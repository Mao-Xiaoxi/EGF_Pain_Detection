from flask import Flask
from flask_jwt_extended import JWTManager
from flask_cors import CORS
from flask_socketio import SocketIO
from backend.config.config import Config

from backend.app.db.base import db
from .api.auth_routes import auth_bp

from app.api.user_api import user_bp


socketio = SocketIO(
    cors_allowed_origins="*"
)

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    app.config["JWT_SECRET_KEY"] = "test-secret-key-123456"

    JWTManager(app)
    CORS(app)

    db.init_app(app)
    app.register_blueprint(auth_bp)
    app.register_blueprint(user_bp)

    with app.app_context():
        db.create_all()

    socketio.init_app(app)
    from . import socket_events  # 导入 Socket.IO 事件处理模块
    
    return app