from app.services.pose_service import PoseService
import cv2
import time

test_pose_service = PoseService()


cap=cv2.VideoCapture(3)
while True:
    ret,frame=cap.read()
    if not ret:
        break
    result,frame_with_kpt=test_pose_service.process_img(frame)
    time.sleep(0.1)  # 模拟处理时间
    cv2.imshow('Pose Detection', frame_with_kpt)
    
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break
    