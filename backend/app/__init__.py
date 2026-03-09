# backend/app/__init__.py
"""
应用主包，聚合所有业务子模块。
将常用子包导入到命名空间。
"""
# 从顶层包导入扩展实例，避免循环导入问题
from .. import socketio

# 如果需要使用扩展（如数据库、SocketIO），可以在此处声明但不初始化
# from flask_socketio import SocketIO
# socketio = SocketIO()
# from flask_sqlalchemy import SQLAlchemy
# db = SQLAlchemy()

# 定义包的公开接口，明确哪些模块可以被外部导入
__all__ = ['api', 'core', 'services', 'socketio']