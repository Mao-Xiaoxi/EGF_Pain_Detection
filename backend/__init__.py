# backend/__init__.py
from flask import Flask, jsonify, send_from_directory
from flask_cors import CORS
import logging
import warnings
import os
from .config.config import Config

# 屏蔽无关警告
warnings.filterwarnings("ignore", category=FutureWarning)
warnings.filterwarnings("ignore", category=UserWarning)

# ========== 关键修正：先创建app，再导入socketio（避免循环） ==========
def create_app():
    """创建并初始化 Flask 应用（统一入口）"""
    app = Flask(__name__)
    
    # 1. 加载配置
    app.config.from_object(Config)
    
    # 2. 日志配置
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[logging.StreamHandler()]
    )
    werkzeug_log = logging.getLogger('werkzeug')
    werkzeug_log.setLevel(logging.INFO)
    werkzeug_log.disabled = False
    
    # 3. CORS 配置
    CORS(app, resources={
        r"/*": {
            "origins": "*",
            "methods": ["GET", "POST", "OPTIONS"],
            "allow_headers": "*",
            "supports_credentials": True
        }
    })
    
    # 4. 静态文件服务配置 - 提供前端构建文件
    # 前端构建目录路径：frontend/dist
    frontend_dist_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'frontend', 'dist')
    app.config['FRONTEND_DIST_PATH'] = frontend_dist_path
    
    # logging.info(f"📁 静态文件路径: {frontend_dist_path}")
    # logging.info(f"📁 路径存在: {os.path.exists(frontend_dist_path)}")
    
    # 静态文件路由
    @app.route('/assets/<path:filename>')
    def serve_static(filename):
        logging.info(f"📤 提供静态文件: /assets/{filename}")
        return send_from_directory(os.path.join(frontend_dist_path, 'assets'), filename)
    
    @app.route('/<path:filename>')
    def serve_other_static(filename):
        # 避免覆盖API路由和Socket.IO路径
        if filename.startswith('api/') or filename.startswith('socket.io/'):
            logging.info(f"🚫 跳过路径: {filename}")
            return app.response_class(status=404)
        logging.info(f"📤 提供文件: {filename}")
        return send_from_directory(frontend_dist_path, filename)
    
    # 5. 延迟导入socketio（核心：避免模块加载时的循环）
    from .app import socketio
    # 绑定socketio到app
    socketio.init_app(app)
    
    # 6. 导入socket_events（注册事件，延迟导入避免循环）
    try:
        from .app import socket_events
        logging.info("✅ socket_events.py 模块导入成功，事件已注册")
    except ImportError as e:
        logging.error(f"❌ 导入 socket_events 失败：{e}")
        logging.error("检查项：1.路径是否为 backend/app/socket_events.py  2.依赖是否安装")
    
    # 7. HTTP根路由 - 现在返回前端页面
    @app.route('/')
    def index():
        logging.info("🌐 请求根路由，返回index.html")
        return send_from_directory(frontend_dist_path, 'index.html')
    
    # 8. 保留API信息路由
    @app.route('/api/info')
    def api_info():
        return jsonify({
            "code": 200,
            "msg": "疼痛检测后端服务正常运行",
            "socket_io_info": {
                "url": "ws://localhost:5000/socket.io/",
                "listen_event": "frame_data（Base64 视频帧）",
                "send_events": ["message（检测结果）", "connected（连接确认）"]
            }
        })
    
    logging.info("✅ Flask 应用初始化完成，socketio 已绑定")
    return app

# ========== 关键修正：导出时动态获取socketio（避免模块加载时循环） ==========
@property
def socketio():
    from .app import socketio as _socketio
    return _socketio

# 暴露核心导出项
__all__ = ['create_app']
