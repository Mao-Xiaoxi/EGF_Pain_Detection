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
            检测结果:keypoijnts, confidence
        """
        device = 'cuda' if self.model.device.type == 'cuda' else 'cpu'
        self.model.to(device)
        results = self.model(image)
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

        # 提取关键点数据
        keypoints = []
        if result.keypoints is not None:
            keypoints_data = result.keypoints.data.cpu().numpy()  # 假设是tensor
            for person in keypoints_data:
                person_keypoints = []
                for kp in person:
                    x, y, conf = kp
                    person_keypoints.append({'x': float(x), 'y': float(y), 'confidence': float(conf)})
                keypoints.append(person_keypoints)

        return {
            'success': True,
            'keypoints': keypoints
        }