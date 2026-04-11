# backend/app/core/security.py
import jwt
import time
from werkzeug.security import generate_password_hash as _generate_password_hash
from werkzeug.security import check_password_hash
from flask import current_app

# 加密密码（正确写法！）
def generate_password_hash(password: str) -> str:
    return _generate_password_hash(password)

# 校验密码
def verify_password(password_hash: str, password: str) -> bool:
    return check_password_hash(password_hash, password)

# 生成 JWT Token
def create_access_token(user_id: int, username: str) -> str:
    payload = {
        'user_id': user_id,
        'username': username,
        'exp': int(time.time()) + 7200
    }
    token = jwt.encode(
        payload,
        current_app.config['SECRET_KEY'],
        algorithm='HS256'
    )
    return token