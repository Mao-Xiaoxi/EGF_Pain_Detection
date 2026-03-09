import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'hard-to-guess-string'

    # Flask配置
    DEBUG = True

    # YOLO模型路径
    YOLO_MODEL_PATH = os.path.join(os.path.dirname(__file__), '../../models/weights/yolo26s-pose.pt')

    # 上传文件配置
    UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), '../../uploads')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB
