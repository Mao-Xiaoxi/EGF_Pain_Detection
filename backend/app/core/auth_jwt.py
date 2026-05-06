from flask import request, jsonify
from functools import wraps
import jwt
from config.config import Config

from ..models.user_model import User

SECRET_KEY = Config.JWT_SECRET_KEY
ALGORITHM = "HS256"

def admin_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        token = None
        auth_header = request.headers.get('Authorization')
        
        if not auth_header:
            return jsonify(code=401, msg="未提供token"), 401
        
        try:
            if auth_header.startswith('Bearer '):
                token = auth_header.split(' ')[1]
            else:
                token = auth_header
        except:
            return jsonify(code=401, msg="token格式错误"), 401

        # 验证 token
        try:
            payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
            role = payload.get("role")

            if role != "admin":
                return jsonify(code=403, msg="无管理员权限"), 403

        except jwt.ExpiredSignatureError:
            return jsonify(code=401, msg="token已过期"), 401
        except jwt.InvalidTokenError:
            return jsonify(code=401, msg="无效token"), 401

        return fn(*args, **kwargs)
    return wrapper

def token_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        token = None
        auth_header = request.headers.get('Authorization')
        if not auth_header:
            return jsonify(code=401, msg="未提供token"), 401

        try:
            # 标准化提取 Bearer token
            if auth_header.startswith('Bearer '):
                token = auth_header.split(' ')[1]
            else:
                token = auth_header
        except:
            return jsonify(code=401, msg="token格式错误"), 401

        try:
            # 解码
            payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])

            username = payload.get("sub")  
            role = payload.get("role")

            if not username:
                return jsonify(code=401, msg="token无效：无法获取用户"), 401

            # 查询用户
            user = User.query.filter_by(username=username).first()
            if not user:
                return jsonify(code=401, msg="用户不存在"), 401

            # 把当前用户传给接口函数
            return fn(current_user=user, *args, **kwargs)

        except jwt.ExpiredSignatureError:
            return jsonify(code=401, msg="token已过期"), 401
        except jwt.InvalidTokenError:
            return jsonify(code=401, msg="无效token"), 401

    return wrapper