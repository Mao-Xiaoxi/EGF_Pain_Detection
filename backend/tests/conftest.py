"""pytest  fixtures：应用上下文与测试客户端。"""

import os

import pytest

# 测试环境固定密钥，避免 docker compose 注入的短 JWT_SECRET 触发 PyJWT 警告
os.environ["SECRET_KEY"] = "test-secret-key-minimum-32-bytes!!"
os.environ["JWT_SECRET"] = "test-jwt-secret-key-32bytes-min!!"
os.environ.setdefault("JWT_ACCESS_TOKEN_EXPIRES", "30")
os.environ.setdefault("JWT_REFRESH_TOKEN_EXPIRES", "7")
os.environ.setdefault("POSTGRES_USER", "test")
os.environ.setdefault("POSTGRES_PASSWORD", "test")
os.environ.setdefault("POSTGRES_HOST", "localhost")
os.environ.setdefault("POSTGRES_PORT", "5432")
os.environ.setdefault("POSTGRES_DB", "test")
os.environ.setdefault("AI_SERVICE_URL", "http://localhost:59999")


@pytest.fixture
def app_context():
    """仅加载 Flask 配置，不初始化数据库表（供 AI 客户端等单元测试）。"""
    from app import create_app

    application = create_app()
    application.config.update(
        TESTING=True,
        AI_SERVICE_URL="http://ai-service.test:5001",
        AI_SERVICE_INFER_TIMEOUT=5,
    )
    with application.app_context():
        yield application


@pytest.fixture
def app():
    """完整应用；本地无 PostgreSQL 时跳过集成测试。"""
    from app import create_app
    from app.db.base import db

    application = create_app()
    application.config.update(
        TESTING=True,
        JWT_SECRET_KEY="test-jwt-secret-key-32bytes-min!!",
        SECRET_KEY="test-secret-key-minimum-32-bytes!!",
    )

    try:
        with application.app_context():
            db.drop_all()
            db.create_all()
    except Exception as exc:
        pytest.skip(f"集成测试需要 PostgreSQL（detect_results 使用 ARRAY 类型）: {exc}")

    with application.app_context():
        yield application
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()
