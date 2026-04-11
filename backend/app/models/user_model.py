from datetime import datetime
from backend.app.db.base import db

class User(db.Model):
    __tablename__ = 'pm_users'
    __table_args__ = {'extend_existing': True}
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    
"""
用户插入示例：

from backend.app import create_app
from backend.app.db.base import db
from backend.app.models.user_model import User
from werkzeug.security import generate_password_hash

app = create_app()
with app.app_context():
    password = "123456"
    hashed_pw = generate_password_hash(password)
    
    # 全新10个中文名字，不会重复
    names = ["小明", "小红", "小刚", "小丽", "小华", "小杰", "小敏", "小勇", "小琪", "小博"]
    
    for name in names:
        u = User(username=name, password_hash=hashed_pw)
        db.session.add(u)
    
    db.session.commit()
    
    # 显示所有用户
    print("\n✅ 10个用户插入成功！")
    for user in User.query.all():
        print(f"ID:{user.id} | 用户名:{user.username}")

"""