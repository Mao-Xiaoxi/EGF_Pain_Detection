from flask import Flask
from flask_jwt_extended import JWTManager
from flask_cors import CORS
from flask_socketio import SocketIO
from config.config import Config

from .api.auth_routes import auth_bp


socketio = SocketIO(
    cors_allowed_origins="*"
)

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    jwt = JWTManager(app)

    CORS(app)

    app.register_blueprint(auth_bp)


    socketio.init_app(app)
    from . import socket_events  # 导入 Socket.IO 事件处理模块
    
    return app