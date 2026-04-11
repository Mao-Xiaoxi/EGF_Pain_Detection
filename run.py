import logging
import warnings

# 屏蔽无关警告
warnings.filterwarnings("ignore", category=FutureWarning)
warnings.filterwarnings("ignore", category=UserWarning)

from backend import create_and_init_app
from backend.app.db.base import db
from backend import socketio  # 你项目里已经导入了 socketio
from flask_socketio import SocketIO

# 全局日志配置
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

# 创建应用实例
app = create_and_init_app()

@app.shell_context_processor
def make_shell_context():
    return {'db': db}

# ===================== 修复代码开始 =====================
# 给你已有的 socketio 加上跨域 + 关闭 session 冲突
socketio.cors_allowed_origins = "*"
socketio.manage_session = False
# ===================== 修复代码结束 =====================

if __name__ == "__main__":
    socketio.run(
        app,
        host="0.0.0.0",
        port=5000,
        debug=True,
        allow_unsafe_werkzeug=True  # 必须加，解决 websocket 报错
    )