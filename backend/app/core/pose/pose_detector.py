"""
姿势检测器模块
基于YOLOv26的人体姿态估计，辅助疼痛识别
"""

from ultralytics import YOLO
import cv2

class PoseDetector:
    def __init__(self,model_path):
        self.model_path = model_path
        self.model=None
        self.load_model()

    def load_model(self):
        self.model=YOLO(self.model_path)

    def detect_pose(self, image):
        """
        Args:
            image:输入图像
        :return:
            检测结果
        """
        results=self.model(image)
        return results[0]

    def predict(self, image):
        """
        统一的预测接口
        Args:
            image: 输入图像
        Returns:
            格式化后的结果
        """
        result = self.detect_pose(image)

        return {
            'success': True,
            'data': result
        }