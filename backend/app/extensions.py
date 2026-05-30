"""Flask 扩展单例，便于在应用工厂与各模块间共享。"""

from flask_jwt_extended import JWTManager
from flask_socketio import SocketIO

jwt = JWTManager()
socketio = SocketIO(cors_allowed_origins="*", manage_session=False)
