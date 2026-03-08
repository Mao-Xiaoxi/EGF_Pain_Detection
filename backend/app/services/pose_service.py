# app/services/pose_service.py
from flask import current_app
from ..core.pose.pose_detector import PoseDetector
import numpy as np
import cv2

class PoseService:
    def __init__(self):
        # 从配置获取模型路径
        model_path = current_app.config.get('YOLO_MODEL_PATH', 'models/weights/yolo.pt')
        self.detector = PoseDetector(model_path)   # 初始化核心检测器

    def process_frame(self, frame_bytes: bytes) -> dict:
        # 将字节流解码为 OpenCV 图像
        np_arr = np.frombuffer(frame_bytes, np.uint8)
        frame = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
        if frame is None:
            return {'error': 'Invalid image data'}
        result = self.detector.predict(frame)       # 调用核心检测
        return result