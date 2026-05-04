from flask import Blueprint, request, jsonify
from ..utils.auth import (
    TOKEN_BLACKLIST,
    hash_password,
    verify_password,
    create_access_token_for_user,
    get_user_by_patient_id,
    register_patient,
    delete_patient,
    get_current_user,
)
from ..utils.permission import admin_required
from ..db.base import db
from ..models.user_model import User
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt, create_refresh_token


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
    data = request.get_json()
    if not data or 'username' not in data or 'password' not in data:
        return jsonify(code=400, msg="参数错误"), 400

    username = data['username']
    password = data['password']
    user = get_user_by_patient_id(username)

    if not user:
        return jsonify(code=402, role='unknow'), 401

    hashed_password = user.password_hash
    role = user.role

    if not verify_password(password, hashed_password):
        return jsonify(code=401, role='unknow'), 401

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
    data = request.get_json()
    if not data or 'username' not in data or 'password' not in data:
        return jsonify(code=400, msg="参数错误"), 400

    name = data.get('name', '未知')
    requested_role = data.get('role', 'pending')
    
    current_user = get_jwt_identity()
    jwt_data = get_jwt()
    current_role = jwt_data.get("role", "pending")
    
    if requested_role in ['admin', 'client']:
        if not current_user or current_role != 'admin':
            return jsonify(code=403, msg="无权限设置角色，请等待管理员分配"), 403
        role = requested_role
    else:
        role = 'pending'

    encrypted_password = hash_password(data['password'])
    success, msg = register_patient(data['username'], encrypted_password, name, role)
    if success:
        return jsonify(code=200, msg=msg), 200
    return jsonify(code=400, msg=msg), 400


@auth_bp.route('/delete', methods=['POST'])
@admin_required
def delete_user():
    data = request.get_json()
    if not data or ('username' not in data):
        return jsonify(code=400, msg="参数错误：需要 username"), 400

    if data['username'] == 'admin':
        return jsonify(code=403, msg="禁止删除管理员账号"), 403

    success, msg = delete_patient(data.get('username'))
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
    data = request.get_json()
    if not data or 'username' not in data or 'role' not in data:
        return jsonify(code=400, msg="参数错误：需要 username 和 role"), 400

    target_username = data['username']
    new_role = data['role']
    
    if new_role not in ['admin', 'client']:
        return jsonify(code=400, msg="无效的角色，可选值：admin, client"), 400
    
    if target_username == 'admin':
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
    pending_list = [{'id': u.id, 'username': u.username, 'created_at': u.created_at} for u in users]
    
    return jsonify(
        code=200,
        data=pending_list,
        count=len(pending_list)
    ), 200