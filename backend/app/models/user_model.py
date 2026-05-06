from datetime import datetime
from ..db.base import db

class User(db.Model):
    __tablename__ = 'pm_users'
    __table_args__ = {'extend_existing': True}
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), default='pending', nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    ROLE_ADMIN = 'admin'
    ROLE_CLIENT = 'client'
    ROLE_PENDING = 'pending'

class DetectionRecord(db.Model):
    __tablename__ = 'pm_detection_records'  # 表名
    __table_args__ = {'extend_existing': True}

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer,
        db.ForeignKey('pm_users.id', ondelete='CASCADE'),  # 用户删除，检测记录也删除
        nullable=False,
        index=True  # 加速查询
    )

    # 3. 检测结果：最多20个 [0,10] 浮点数（数组存储）
    # ARRAY(float) → 存 [1.2, 3.5, 8.9] 这种格式
    detect_results = db.Column(
        db.ARRAY(db.Float),
        nullable=False,
        default=[]  # 默认空列表
    )

    detect_time = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        nullable=False
    )

    medical_advice = db.Column(
        db.Text,
        nullable=True  # 可以为空
    )
    user = db.relationship('User', backref=db.backref('detection_records', lazy=True))