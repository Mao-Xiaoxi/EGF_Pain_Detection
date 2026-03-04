# config/config.py

class Config:
    # YOLO模型配置
    YOLO_MODEL_PATH = 'models/emotion_yolov8.pt'
    YOLO_CONFIDENCE_THRESHOLD = 0.5
    EMOTION_CLASSES = ['happy', 'sad', 'angry', 'surprise', 'fear', 'disgust', 'neutral']