# app/services/pose_service.py
from flask import current_app
from ..core.pose.pose_detector import PoseDetector
from ..core.video_process import VideoProcessor
import numpy as np
import cv2
import os

class PoseService:
    def __init__(self, model_path=None):
        # 如果没有提供路径，使用配置路径
        if model_path is None:
            # 尝试从配置获取路径
            try:
                from ...config.config import Config
                model_path = Config.YOLO_MODEL_PATH
            except ImportError:
                # 回退到默认路径
                model_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 
                                         'models', 'weights', 'yolo26s-pose.pt')
        
        print(f"🔄 PoseService初始化，模型路径: {model_path}")
        print(f"📁 模型文件存在: {os.path.exists(model_path)}")
        
        self.process = VideoProcessor()
        try:
            self.detector = PoseDetector(model_path)   # 初始化核心检测器
            print("✅ PoseDetector初始化成功")
        except Exception as e:
            print(f"❌ PoseDetector初始化失败: {e}")
            raise

    def process_frame(self, frame_bytes: bytes) -> dict:
        """"
        Args:
            frame_bytes: 前端发送的二进制图像数据
        Returns:
             dict: 检测结果，包含关键点信息和置信度
        """
        # 将二进制数据转换为图像
        frame=self.process.process_frame(frame_bytes)  
        
        if frame is None:
            return {'error': 'Invalid image data'}
        result = self.detector.predict(frame)       # 调用核心检测
        return result
    
    def process_img(self, frame) -> dict:
        """

        Args:
            frame (numpy.ndarray): 输入图像数据，格式为OpenCV的BGR图像

        Returns:
            dict: 预测结果，包含关键点信息和置信度
        """
        
        if frame is None:
            return {'error': 'Invalid image data'}
        result = self.detector.predict(frame)       # 调用核心检测
        frame_witch_kpts=self.process.postprecess_frame(frame,result['keypoints'])
        return result, frame_witch_kpts
