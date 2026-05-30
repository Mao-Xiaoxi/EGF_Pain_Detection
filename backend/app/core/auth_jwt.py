"""JWT 鉴权装饰器：统一入口，避免在多个模块重复实现。"""

from functools import wraps

from flask import jsonify
from flask_jwt_extended import verify_jwt_in_request, get_jwt_identity, get_jwt

from ..models.user_model import User


def _pending_response():
    return jsonify(
        code=401,
        msg="账号待分配权限，请联系管理员",
        role="pending",
    ), 401


def role_required(*required_roles):
    """要求已登录且角色在 required_roles 中。"""

    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            verify_jwt_in_request()
            claims = get_jwt()
            current_role = claims.get("role", "pending")

            if current_role == "pending":
                return _pending_response()

            if current_role not in required_roles:
                return jsonify(
                    code=403,
                    msg=f"无权限，需要角色: {', '.join(required_roles)}，当前角色: {current_role}",
                    role=current_role,
                ), 403

            return fn(*args, **kwargs)

        return wrapper

    return decorator


def admin_required(fn):
    """要求已登录且为管理员。"""

    @wraps(fn)
    def wrapper(*args, **kwargs):
        verify_jwt_in_request()
        claims = get_jwt()
        role = claims.get("role")

        if role == "pending":
            return _pending_response()

        if role != "admin":
            return jsonify(code=403, msg="无管理员权限"), 403

        return fn(*args, **kwargs)

    return wrapper


def client_required(fn):
    return role_required("client")(fn)


def active_required(fn):
    """要求已登录且已通过权限分配（非 pending）。"""

    @wraps(fn)
    def wrapper(*args, **kwargs):
        verify_jwt_in_request()
        claims = get_jwt()
        current_role = claims.get("role", "pending")

        if current_role == "pending":
            return _pending_response()

        return fn(*args, **kwargs)

    return wrapper


def token_required(fn):
    """要求已登录，并将当前 User 实例注入为第一个参数 current_user。"""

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
