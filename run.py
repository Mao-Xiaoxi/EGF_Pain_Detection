# run.py
import logging
import warnings

# 屏蔽无关警告
warnings.filterwarnings("ignore", category=FutureWarning)
warnings.filterwarnings("ignore", category=UserWarning)

# ========== 关键修正：只导入create_app，不直接导入socketio ==========
from backend import create_app

# 全局日志配置
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

# 创建应用实例
app = create_app()

# 从app中获取已绑定的socketio实例（避免循环）
from backend.app import socketio

if __name__ == "__main__":
    
    # 启动socketio服务
    socketio.run(
        app,
        host="0.0.0.0",        # 允许局域网/本机访问
        port=5000,             # 前端连接端口
        debug=False,           # 关闭Debug
        use_reloader=False,    # 禁用自动重载
        log_output=True        # 显示socketio日志
    )