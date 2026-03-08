# backend/_init__.py

"""
初始化flask应用，标准的工厂模式
"""

from flask import Flask
from flask_cors import CORS
from flask_socketio import SocketIO
import os

socketio = SocketIO()  # 全局未初始化实例

def create_app(config_object='config.config.Config'):
    frontend_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'frontend')
    assetsdir = os.path.join(frontend_path, 'src/assets')
    app = Flask(__name__, 
                template_folder=frontend_path,   # 指向项目根目录下的 frontend
                static_folder=assetsdir)  # 如有静态资源可一并指定
    app.config.from_object(config_object)
    
    # 允许跨域（用于前端Vue访问）
    CORS(app)

    # 初始化 SocketIO（确保 socketio.run() 可用）
    socketio.init_app(app)
    
    from backend.app import socket_events
    
    return app