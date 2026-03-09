# backend/app/socket_events.py
from flask_socketio import emit
from flask import current_app
from . import socketio
from .services.pose_service import PoseService

# 创建服务实例（注意：在生产环境中可能需要延迟加载或使用应用上下文）
pose_service = None

@socketio.on('connect')
def handle_connect():
    global pose_service
    if pose_service is None:
        # 在应用上下文中初始化服务
        # 从配置获取模型路径
        model_path = current_app.config.get('YOLO_MODEL_PATH', 'models/weights/yolo.pt')
        with current_app.app_context():
            pose_service = PoseService()
    print('Client connected')
    emit('connected', {'data': 'Connected to pose detection server'})

@socketio.on('disconnect')
def handle_disconnect():
    print('Client disconnected')

@socketio.on('frame')
def handle_frame(data):
    """
    接收前端发送的视频帧（base64编码或二进制）
    假设前端发送的是二进制图像数据
    """
    # 处理帧
    result = pose_service.process_frame(data)  # data是二进制图像
    # 将检测结果发送回客户端
    emit('pose_result', result) # 结果数据发送
    