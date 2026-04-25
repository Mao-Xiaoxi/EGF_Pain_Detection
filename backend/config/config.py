import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # 安全密钥
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-key-for-test-only')

    # PostgreSQL 数据库配置
    SQLALCHEMY_DATABASE_URI = f"postgresql://{os.getenv('POSTGRES_USER', 'postgres')}:{os.getenv('POSTGRES_PASSWORD', '030706')}@{os.getenv('POSTGRES_HOST', 'db')}:{os.getenv('POSTGRES_PORT', '5432')}/{os.getenv('POSTGRES_DB', 'EGF_system')}"
    
    # 关闭追踪修改
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # YOLO模型路径
    YOLO_MODEL_PATH = os.path.join(os.path.dirname(__file__), '../app/core/pose/weights/yolo26s-pose.pt')

    # 上传文件配置
    UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), '../../uploads')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB