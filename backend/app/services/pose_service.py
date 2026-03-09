# app/services/pose_service.py
from flask import current_app
from ..core.pose.pose_detector import PoseDetector
from ..core.video_process import VideoProcessor
import numpy as np
import cv2

class PoseService:
    def __init__(self,model_path='../../models/weights/yolo26s-pose.pt'):
        self.process=VideoProcessor()
        self.detector = PoseDetector(model_path)   # 初始化核心检测器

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