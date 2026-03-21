# backend/app/__init__.py
from flask_socketio import SocketIO
import warnings

# 屏蔽无关警告
warnings.filterwarnings("ignore", category=FutureWarning)
warnings.filterwarnings("ignore", category=UserWarning)

# 直接在app模块内定义socketio实例（唯一实例，无循环）
socketio = SocketIO(
    cors_allowed_origins="*",        # 允许所有跨域
    async_mode="threading",          # 稳定优先
    max_http_buffer_size=10 * 1024 * 1024,  # 10MB缓冲区
    ping_timeout=30,
    ping_interval=10,
    allow_upgrades=True,
    manage_session=False            # 禁用会话管理，解决AttributeError
)

# 仅暴露socketio实例，不做任何反向导入
__all__ = ['socketio']
