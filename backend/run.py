import logging
import warnings
import os
from flask import send_from_directory

# 屏蔽无关警告
warnings.filterwarnings("ignore", category=FutureWarning)
warnings.filterwarnings("ignore", category=UserWarning)

# 直接从 app 模块导入
from app import create_app
from app import socketio
from app.db.base import db

# 全局日志配置
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

# 前端静态资源路径
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FRONTEND_DIST = os.path.join(os.path.dirname(BASE_DIR), "frontend", "dist")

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

# 创建应用实例
app = create_and_init_app()

@app.shell_context_processor
def make_shell_context():
    return {'db': db}

# 给你已有的 socketio 加上跨域 + 关闭 session 冲突
socketio.cors_allowed_origins = "*"
socketio.manage_session = False

if __name__ == "__main__":
    socketio.run(
        app,
        host="0.0.0.0",
        port=5000,
        debug=True,
        allow_unsafe_werkzeug=True  # 必须加，解决 websocket 报错
    )