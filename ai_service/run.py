"""AI 服务启动入口，监听 5001 端口。"""

import logging
import warnings
import os
from flask import Flask
from flask_cors import CORS

# 屏蔽无关警告
warnings.filterwarnings("ignore", category=FutureWarning)
warnings.filterwarnings("ignore", category=UserWarning)

# 直接从 app 模块导入
from app import create_app

# 全局日志配置
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

# 创建应用实例
app = create_app()

if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5001,
        debug=True
    )