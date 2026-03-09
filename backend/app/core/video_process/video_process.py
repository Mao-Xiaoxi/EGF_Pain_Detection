import numpy as np
import cv2
from typing import Optional, Tuple


class VideoProcessor:
    def __init__(self):
        pass
    
    def process_frame(self, frame_bytes: bytes) -> Optional[np.ndarray]:
        """
        将视频帧的二进制数据转换为OpenCV图像格式
        Args:
            frame_bytes: 视频帧的二进制数据
        Returns:
            转换后的图像，或None如果转换失败
        """
        try:
            # 将字节数据转换为NumPy数组z
            nparr = np.frombuffer(frame_bytes, np.uint8)
            # 解码图像
            img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            img=cv2.resize(img, (640, 480))
            return img
        except Exception as e:
            print(f"Error processing frame: {e}")
            return None
        
    def postprecess_frame(self,frame,keypoints) -> np.ndarray:
        """
        对检测结果进行后处理，绘制关键点等
        Args:
            frame: 原始图像
            keypoints: 检测到的关键点数据
        Returns:
            后处理后的图像
        """
        # 这里可以添加绘制关键点的代码
        for person in keypoints:
            for kp in person:
                x, y, conf = kp['x'], kp['y'], kp['confidence']
                if conf > 0.5:  # 只绘制置信度较高的关键点
                    cv2.circle(frame, (int(x), int(y)), 5, (0, 255, 0), -1)
        return frame