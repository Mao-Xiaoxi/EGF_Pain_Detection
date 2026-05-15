from flask import jsonify
from functools import wraps
from flask_jwt_extended import verify_jwt_in_request, get_jwt_identity, get_jwt

from ..models.user_model import User


def admin_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        verify_jwt_in_request()
        claims = get_jwt()
        role = claims.get("role")

        if role != "admin":
            return jsonify(code=403, msg="无管理员权限"), 403

        return fn(*args, **kwargs)
    return wrapper


def token_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        verify_jwt_in_request()

        username = get_jwt_identity()
        if not username:
            return jsonify(code=401, msg="token无效：无法获取用户"), 401

        user = User.query.filter_by(username=username).first()
        if not user:
            return jsonify(code=401, msg="用户不存在"), 401

        return fn(current_user=user, *args, **kwargs)
    return wrapper