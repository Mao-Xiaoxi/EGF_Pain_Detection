"""AI 服务 Flask 应用工厂。"""

from flask import Flask
from flask_cors import CORS

from config.config import Config
from .core.error_handlers import register_error_handlers


def create_app() -> Flask:
    app = Flask(__name__)
    app.config.from_object(Config)

    CORS(app)
    register_error_handlers(app)

    from .api.ai_routes import ai_bp

    app.register_blueprint(ai_bp)

    return app
