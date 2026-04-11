import logging
import warnings
import os
from flask import send_from_directory

# 屏蔽无用警告
warnings.filterwarnings("ignore", category=FutureWarning)
warnings.filterwarnings("ignore", category=UserWarning)

# 日志配置
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

# 从核心 app 导入
from .app import socketio
from .app import create_app
from .app import socket_events

# 前端静态资源路径
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FRONTEND_DIST = os.path.join(BASE_DIR, "frontend", "dist")

def register_frontend_routes(app):
    app.config["FRONTEND_DIST_PATH"] = FRONTEND_DIST

    @app.route("/assets/<path:filename>")
    def serve_static(filename):
        return send_from_directory(os.path.join(FRONTEND_DIST, "assets"), filename)

    @app.route("/<path:filename>")
    def serve_other_static(filename):
        # 放行 socket.io
        if filename.startswith("api/"):
            return app.response_class(status=404)
        # 不要拦截 socket.io！
        return send_from_directory(FRONTEND_DIST, filename)

    @app.route("/")
    def index():
        return send_from_directory(FRONTEND_DIST, "index.html")

# 最终应用创建
def create_and_init_app():
    app = create_app()
    register_frontend_routes(app)

    logging.info("✅ create_and_init_app 应用初始化完成")
    return app

__all__ = ["create_and_init_app", "socketio"]