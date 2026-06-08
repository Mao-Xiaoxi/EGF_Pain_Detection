"""AI 服务配置：密钥、上传目录与大小限制。"""

import os


class Config:
    SECRET_KEY = os.getenv("AI_SERVICE_SECRET_KEY", "ai-service-secret-key")
    UPLOAD_FOLDER = os.getenv("AI_UPLOAD_FOLDER", "/tmp/uploads")
    MAX_CONTENT_LENGTH = 100 * 1024 * 1024  # 100MB
