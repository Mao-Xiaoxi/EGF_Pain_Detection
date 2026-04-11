# backend/app/socket_events.py
from flask_socketio import emit
from flask import current_app
from . import socketio
from .services.pose_service import PoseService
import base64
import numpy as np
import cv2

# 创建服务实例（注意：在生产环境中可能需要延迟加载或使用应用上下文）
pose_service = None

def get_pose_service():
    """安全获取PoseService实例（确保在应用上下文中）"""
    global pose_service
    if pose_service is None:
        # 在应用上下文中初始化服务
        with current_app.app_context():
            try:
                pose_service = PoseService()
                print("✅ PoseService实例创建成功")
            except Exception as e:
                print(f" PoseService初始化失败: {e}")
                pose_service = None
                raise
    return pose_service

@socketio.on('connect')
def handle_connect():
    print(' Client connected')
    emit('connected', {'data': 'Connected to pose detection server'})

@socketio.on('disconnect')
def handle_disconnect():
    print(' Client disconnected')

@socketio.on('frame_data')
def handle_frame_data(base64_data):
    """
    接收前端发送的Base64格式视频帧
    :param base64_data: 前端发送的Base64字符串（格式：data:image/jpeg;base64,xxxx）
    """
    try:
        # 解析Base64字符串为二进制图像数据
        # 步骤1：去除Base64前缀（data:image/jpeg;base64,）
        if ',' in base64_data:
            base64_str = base64_data.split(',')[1]
        else:
            base64_str = base64_data
        
        # 步骤2：Base64解码为二进制字节流
        image_bytes = base64.b64decode(base64_str)
        
        # 获取PoseService实例
        service = get_pose_service()
        if service is None:
            emit('message', {
                'code': 500,
                'msg': 'PoseService未初始化',
                'data': None
            })
            return
        
        # 处理帧 - 传入解析后的二进制图像数据
        result = service.process_frame(image_bytes)
        
        # 格式化返回结果，添加疼痛评分
        formatted_result = {
            'code': 200,
            'msg': '姿态检测成功',
            'data': {
                'keypoints': result.get('keypoints', []),
                'num_persons': len(result.get('keypoints', [])),
                'success': result.get('success', False),
                'pain_score': calculate_pain_score(result)
            }
        }
        
        # 将检测结果发送回客户端（前端监听message事件接收）
        emit('message', formatted_result)
        print(f'📤 检测结果已返回：疼痛评分={formatted_result["data"]["pain_score"]}')
        
    except base64.binascii.Error as e:
        error_msg = f'Base64解码失败：{str(e)}'
        print(f'{error_msg}')
        emit('message', {
            'code': 400,
            'msg': error_msg,
            'data': None
        })
    except Exception as e:
        error_msg = f'处理视频帧时出错：{str(e)}'
        print(f' {error_msg}')
        emit('message', {
            'code': 500,
            'msg': error_msg,
            'data': None
        })

def calculate_pain_score(pose_result):
    """
    根据姿态检测结果计算疼痛评分
    """
    if not pose_result.get('success'):
        return 0.0
    
    keypoints = pose_result.get('keypoints', [])
    if not keypoints:
        return 0.0
    
    num_persons = len(keypoints)
    if num_persons > 1:
        return min(8.0, 3.0 + num_persons * 1.5)
    
    # 单个人的情况，基于关键点置信度
    person_keypoints = keypoints[0]
    confidences = [kp.get('confidence', 0.0) for kp in person_keypoints]
    avg_confidence = sum(confidences) / len(confidences) if confidences else 0.0
    
    # 置信度低可能表示姿势异常
    if avg_confidence < 0.5:
        return 6.0
    elif avg_confidence < 0.7:
        return 3.0
    else:
        return 1.0
