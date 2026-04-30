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