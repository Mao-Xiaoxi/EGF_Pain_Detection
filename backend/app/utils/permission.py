from functools import wraps
from flask import jsonify
from flask_jwt_extended import get_jwt


def role_required(*required_roles):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            jwt_data = get_jwt()
            current_role = jwt_data.get("role", "pending")
            
            if current_role == 'pending':
                return jsonify(
                    code=401,
                    msg="账号待分配权限，请联系管理员",
                    role='pending'
                ), 401
            
            if current_role not in required_roles:
                return jsonify(
                    code=403,
                    msg=f"无权限，需要角色: {', '.join(required_roles)}，当前角色: {current_role}",
                    role=current_role
                ), 403
            return f(*args, **kwargs)
        return decorated_function
    return decorator


def admin_required(f):
    return role_required('admin')(f)


def client_required(f):
    return role_required('client')(f)


def active_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        jwt_data = get_jwt()
        current_role = jwt_data.get("role", "pending")
        
        if current_role == 'pending':
            return jsonify(
                code=401,
                msg="账号待分配权限，请联系管理员",
                role='pending'
            ), 401
        return f(*args, **kwargs)
    return decorated_function