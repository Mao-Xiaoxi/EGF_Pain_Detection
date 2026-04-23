from flask import Flask
from flask_cors import CORS
from config.config import Config

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    
    CORS(app)
    
    # 注册API蓝图
    from .api.ai_routes import ai_bp
    app.register_blueprint(ai_bp)
    
    return app