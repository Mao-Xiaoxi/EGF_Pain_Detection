"""Flask 应用工厂：注册蓝图、扩展、默认管理员与数据库。"""

import logging

from flask import Flask
from flask_cors import CORS
from werkzeug.security import generate_password_hash

from config.config import Config
from .api.auth_routes import auth_bp
from .api.admin_routes import admin_bp
from .api.client_routes import client_bp
from .api.health_routes import health_bp
from .core.error_handlers import register_error_handlers
from .db.base import db
from .extensions import jwt, socketio
from .utils.auth import TOKEN_BLACKLIST

logger = logging.getLogger(__name__)


def _init_default_admin():
    from .models.user_model import User

    admin_username = Config.DEFAULT_ADMIN_USERNAME
    admin_password = Config.DEFAULT_ADMIN_PASSWORD
    admin_user = User.query.filter_by(username=admin_username).first()
    if admin_user:
        return
    admin_user = User(
        username=admin_username,
        password_hash=generate_password_hash(admin_password),
        role="admin",
    )
    db.session.add(admin_user)
    db.session.commit()
    logger.info("已创建默认管理员用户: %s", admin_username)


def create_app() -> Flask:
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    jwt.init_app(app)
    register_error_handlers(app)

    @jwt.token_in_blocklist_loader
    def check_if_token_in_blacklist(_jwt_header, jwt_payload):
        return jwt_payload["jti"] in TOKEN_BLACKLIST

    CORS(app)

    app.register_blueprint(health_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(client_bp)

    socketio.init_app(app)

    with app.app_context():
        from .models.user_model import User, DetectionRecord  # noqa: F401

        try:
            db.create_all()
            _init_default_admin()
        except Exception as exc:
            db.session.rollback()
            logger.error("数据库初始化失败（服务仍将启动，请检查数据库连接）: %s", exc)

    return app
