from .health import health_bp

def init_app(app):
    """注册所有API蓝图"""
    app.register_blueprint(health_bp)
    # 后续可以在这里注册其他API蓝图
