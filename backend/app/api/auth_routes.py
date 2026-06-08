"""认证 API：登录、注册、刷新令牌、登出与角色分配。"""

from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt, create_refresh_token

from config.config import Config
from ..utils.auth import (
    TOKEN_BLACKLIST,
    hash_password,
    verify_password,
    create_access_token_for_user,
    get_user_by_patient_id,
    register_patient,
)
from ..core.auth_jwt import admin_required
from ..db.base import db
from ..models.user_model import User
from ..utils.validators import (
    PATIENT_ID_MAX_LENGTH,
    USERNAME_MAX_LENGTH,
    normalize_text,
    require_text,
    validate_role,
)


auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')


@auth_bp.route('/refresh', methods=['POST'])
@jwt_required(refresh=True)
def refresh_token():
    current_user = get_jwt_identity()
    claims = get_jwt()
    role = claims.get("role", "client")

    new_access_token = create_access_token_for_user(current_user, {"role": role})
    return jsonify(code=200, access_token=new_access_token), 200


@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json(silent=True) or {}
    username, err = require_text(data, "username", max_length=USERNAME_MAX_LENGTH)
    if err:
        return jsonify(code=400, msg=err), 400
    password, err = require_text(data, "password")
    if err:
        return jsonify(code=400, msg=err), 400

    user = get_user_by_patient_id(username)

    if not user:
        return jsonify(code=401, role='unknown', msg="用户名或密码错误"), 401

    hashed_password = user.password_hash
    role = user.role

    if not verify_password(password, hashed_password):
        return jsonify(code=401, role='unknown', msg="用户名或密码错误"), 401

    access_token = create_access_token_for_user(username, {"role": role})
    refresh_token = create_refresh_token(identity=username, additional_claims={"role": role})
    
    if role == 'pending':
        return jsonify(
            code=200,
            access_token=access_token,
            refresh_token=refresh_token,
            role=role,
            status='pending',
            msg='账号待分配权限，请等待管理员审核'
        ), 200

    return jsonify(
        code=200,
        access_token=access_token,
        refresh_token=refresh_token,
        role=role,
        status='active'
    ), 200


@auth_bp.route('/register', methods=['POST'])
@jwt_required(optional=True)
def register():
    data = request.get_json(silent=True) or {}
    username, err = require_text(data, "username", max_length=PATIENT_ID_MAX_LENGTH)
    if err:
        return jsonify(code=400, msg=err), 400
    password, err = require_text(data, "password")
    if err:
        return jsonify(code=400, msg=err), 400

    name = data.get('name', '未知')
    requested_role = normalize_text(data.get('role')) or User.ROLE_PENDING
    
    current_user = get_jwt_identity()
    jwt_data = get_jwt()
    current_role = jwt_data.get("role", "pending")
    
    if requested_role in [User.ROLE_ADMIN, User.ROLE_CLIENT]:
        if not current_user or current_role != 'admin':
            return jsonify(code=403, msg="无权限设置角色，请等待管理员分配"), 403
        role = requested_role
    else:
        role = User.ROLE_PENDING

    encrypted_password = hash_password(password)
    success, msg = register_patient(username, encrypted_password, name, role)
    if success:
        return jsonify(code=200, msg=msg), 200
    return jsonify(code=400, msg=msg), 400


@auth_bp.route('/logout', methods=['POST'])
@jwt_required()
def logout():
    jti = get_jwt()["jti"]
    TOKEN_BLACKLIST.add(jti)

    return jsonify(
        code=200,
        msg="登出成功，当前令牌已失效"
    ), 200


@auth_bp.route('/check-permission', methods=['GET'])
@jwt_required()
def check_permission():
    current_username = get_jwt_identity()
    jwt_data = get_jwt()
    current_role = jwt_data.get("role", "pending")
    
    return jsonify(
        code=200,
        username=current_username,
        role=current_role,
        status='active' if current_role in ['admin', 'client'] else 'pending'
    ), 200


@auth_bp.route('/assign-role', methods=['POST'])
@admin_required
def assign_role():
    data = request.get_json(silent=True) or {}
    target_username, err = require_text(data, "username", max_length=USERNAME_MAX_LENGTH)
    if err:
        return jsonify(code=400, msg=err), 400

    new_role = normalize_text(data.get('role'))
    role_err = validate_role(new_role, allow_pending=False)
    if role_err:
        return jsonify(code=400, msg=role_err), 400
    
    if target_username == Config.DEFAULT_ADMIN_USERNAME:
        return jsonify(code=403, msg="禁止修改管理员账号角色"), 403

    user = get_user_by_patient_id(target_username)
    if not user:
        return jsonify(code=404, msg="用户不存在"), 404

    user.role = new_role
    db.session.commit()

    return jsonify(
        code=200,
        msg=f"成功将用户 {target_username} 的角色设置为 {new_role}"
    ), 200


@auth_bp.route('/pending-users', methods=['GET'])
@admin_required
def get_pending_users():
    users = User.query.filter_by(role='pending').all()
    pending_list = [
        {
            'id': u.id,
            'username': u.username,
            'created_at': u.created_at.strftime("%Y-%m-%d %H:%M:%S"),
        }
        for u in users
    ]
    
    return jsonify(
        code=200,
        data=pending_list,
        count=len(pending_list)
    ), 200
