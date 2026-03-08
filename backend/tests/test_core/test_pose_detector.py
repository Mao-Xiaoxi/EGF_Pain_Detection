"""姿态检测器测试"""

import numpy as np
from backend.app.core.pose.pose_detector import PoseDetector
import cv2
import time


if __name__ == '__main__':
    pose_detector = PoseDetector('D:\code\python\ECG_Pain_Detection\models\weights\yolo26s-pose.pt')
    
    cap = cv2.VideoCapture(0)
    
    if not cap.isOpened():
        print("无法打开摄像头")
        exit()
    while True:
        ret,frame=cap.read()
        if not ret:
            break
        results=pose_detector.predict(frame)
        if results['success']:
            for result in results['data']:
                kpts = result.keypoints.xy[0].cpu().numpy()
                
                # 画关键点
                for (x, y) in kpts:
                    cv2.circle(frame, (int(x), int(y)), 2, (0, 255, 0), -1)
                    
        cv2.imshow('Pose Detection', frame)
        
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    