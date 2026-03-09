"""姿态检测器测试"""

import numpy as np
from app.core.pose.pose_detector import PoseDetector
import cv2
import time


if __name__ == '__main__':
    pose_detector = PoseDetector(r'D:\code\python\ECG_Pain_Detection\models\weights\yolo26s-pose.pt')
    if pose_detector.model is None:
        print("模型加载失败，请检查路径和文件是否存在")
        exit()
    cap = cv2.VideoCapture(0)
    
    if not cap.isOpened():
        print("无法打开摄像头")
        exit()
    while True:
        ret,frame=cap.read()
        if not ret:
            break
        results=pose_detector.predict(frame)
        # if results['success']:
        #     print("keypoints:", results['keypoints'])
                    
        cv2.imshow('Pose Detection', frame)
        
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    