"""后端配置：数据库、JWT、AI 服务地址等环境变量。"""

import hashlib
import os
from datetime import timedelta


def _normalize_hmac_secret(raw: str, *, env_name: str) -> str:
    """HS256 要求密钥至少 32 字节；过短时用 SHA256 派生，避免 PyJWT 警告且保持确定性。"""
    encoded = raw.encode("utf-8")
    if len(encoded) >= 32:
        return raw
    return hashlib.sha256(f"{env_name}:{raw}".encode("utf-8")).hexdigest()


class Config:
    SECRET_KEY = _normalize_hmac_secret(
        os.getenv("SECRET_KEY", "dev-secret-key-minimum-32-bytes!!"),
        env_name="SECRET_KEY",
    )

    _pg_user = os.getenv("POSTGRES_USER", "egf_user")
    _pg_password = os.getenv("POSTGRES_PASSWORD", "egf_pass")
    _pg_host = os.getenv("POSTGRES_HOST", "db")
    _pg_port = os.getenv("POSTGRES_PORT", "5432")
    _pg_db = os.getenv("POSTGRES_DB", "egf_db")

    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL",
        f"postgresql://{_pg_user}:{_pg_password}@{_pg_host}:{_pg_port}/{_pg_db}",
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), "../../uploads")
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024

    JWT_SECRET_KEY = _normalize_hmac_secret(
        os.getenv("JWT_SECRET", "dev-jwt-secret-key-minimum-32-bytes!!"),
        env_name="JWT_SECRET",
    )
    JWT_ALGORITHM = "HS256"
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(
        minutes=int(os.getenv("JWT_ACCESS_TOKEN_EXPIRES", "30"))
    )
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(
        days=int(os.getenv("JWT_REFRESH_TOKEN_EXPIRES", "7"))
    )
    JWT_TOKEN_LOCATION = ["headers"]
    JWT_HEADER_NAME = "Authorization"
    JWT_HEADER_TYPE = "Bearer"

    DEFAULT_ADMIN_USERNAME = os.getenv("DEFAULT_ADMIN_USERNAME", "admin")
    DEFAULT_ADMIN_PASSWORD = os.getenv("DEFAULT_ADMIN_PASSWORD", "123456")

    AI_SERVICE_URL = os.getenv("AI_SERVICE_URL", "http://ai_service:5001")
    AI_SERVICE_INFER_TIMEOUT = int(os.getenv("AI_SERVICE_INFER_TIMEOUT", "120"))
    AI_SERVICE_HEALTH_TIMEOUT = int(os.getenv("AI_SERVICE_HEALTH_TIMEOUT", "5"))
