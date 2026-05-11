from flask import Blueprint, request, jsonify
from ..db.base import db
from ..models.user_model import User
from ..core.auth_jwt import admin_required  # <-- 导入权限验证

admin_bp = Blueprint('admin', __name__, url_prefix='/api/admin')

# ------------------------------
# 1. 获取用户列表
# ------------------------------
@admin_bp.route('/users', methods=['GET'])
@admin_required  # <-- 加这里
def get_all_users():
    users = User.query.all() 
    result = []
    
    for user in users:
        result.append({
            "id": user.id,
            "username": user.username,
            "role": user.role,
            "created_at": user.created_at.strftime("%Y-%m-%d %H:%M:%S")
        })
    
    return jsonify(code=200, data=result)

# ------------------------------
# 2. 修改用户权限
# ------------------------------
@admin_bp.route('/user/change-role/<int:user_id>', methods=['POST'])
@admin_required  # <-- 加这里
def change_user_role(user_id):
    data = request.get_json()
    new_role = data.get('role')

    if new_role not in [User.ROLE_ADMIN, User.ROLE_CLIENT, User.ROLE_PENDING]:
        return jsonify(code=400, msg="无效角色"), 400

    user = User.query.get(user_id)
    if not user:
        return jsonify(code=404, msg="用户不存在"), 404

    user.role = new_role
    db.session.commit()

    return jsonify(code=200, msg="权限修改成功")

# ------------------------------
# 3. 删除用户
# ------------------------------
@admin_bp.route('/user/delete/<int:user_id>', methods=['DELETE'])
@admin_required 
def delete_user(user_id):
    user = User.query.get(user_id)
    if not user:
        return jsonify(code=404, msg="用户不存在"), 404

    db.session.delete(user)
    db.session.commit()

    return jsonify(code=200, msg="用户删除成功")

# ------------------------------
# 4. 管理员创建新用户（可分配角色）
# ------------------------------
@admin_bp.route('/user/create', methods=['POST'])
@admin_required
def create_user():
    data = request.get_json()

    if not data or 'username' not in data or 'password' not in data:
        return jsonify(code=400, msg="参数缺失：username / password"), 400

    username = data.get('username').strip()
    password = data.get('password').strip()
    role = data.get('role', User.ROLE_PENDING).strip()
    if role not in [User.ROLE_ADMIN, User.ROLE_CLIENT, User.ROLE_PENDING]:
        return jsonify(code=400, msg="无效角色，仅支持：admin/client/pending"), 400
    if User.query.filter_by(username=username).first():
        return jsonify(code=409, msg="用户名已存在"), 409

    from werkzeug.security import generate_password_hash
    password_hash = generate_password_hash(password)

    new_user = User(
        username=username,
        password_hash=password_hash,
        role=role
    )

    db.session.add(new_user)
    db.session.commit()

    return jsonify(
        code=200,
        msg="用户创建成功",
        data={
            "id": new_user.id,
            "username": new_user.username,
            "role": new_user.role
        }
    ), 200

# ------------------------------
# 5. 管理员查询所有 patient_id（去重）
# ------------------------------
@admin_bp.route('/patients', methods=['GET'])
@admin_required
def get_all_patients():
    from ..models.user_model import DetectionRecord
    
    records = db.session.query(DetectionRecord.patient_id).distinct().all()
    patient_list = [item[0] for item in records]
    
    return jsonify(
        code=200,
        data=patient_list
    )