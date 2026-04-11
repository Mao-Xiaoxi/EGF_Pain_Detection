from flask_sqlalchemy import SQLAlchemy

# 初始化 db
db = SQLAlchemy()

# 给 app 绑定 db
def init_db(app):
    db.init_app(app)
    with app.app_context():
        db.create_all()  # 启动时自动创建表！