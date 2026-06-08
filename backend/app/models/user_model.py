"""数据模型：用户 User 与检测记录 DetectionRecord。"""

from datetime import datetime
from ..db.base import db


class User(db.Model):
    __tablename__ = 'pm_users'
    __table_args__ = {'extend_existing': True}
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), default='pending', nullable=False, index=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    
    ROLE_ADMIN = 'admin'
    ROLE_CLIENT = 'client'
    ROLE_PENDING = 'pending'


class DetectionRecord(db.Model):
    __tablename__ = 'pm_detection_records'
    __table_args__ = {'extend_existing': True}

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer,
        db.ForeignKey('pm_users.id', ondelete='CASCADE'),
        nullable=False,
        index=True
    )
    # patient_id 保存前端传入的病人姓名/标识；长度预留给院内编号或中文姓名组合。
    patient_id = db.Column(db.String(80), nullable=False, index=True)
    
    detect_results = db.Column(
        db.ARRAY(db.Float),
        nullable=False,
        default=list
    )
    
    detect_time = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        nullable=False
    )
    
    # 医嘱建议
    medical_advice = db.Column(
        db.Text,
        nullable=True
    )

    user = db.relationship('User', backref=db.backref('detection_records', lazy=True))
