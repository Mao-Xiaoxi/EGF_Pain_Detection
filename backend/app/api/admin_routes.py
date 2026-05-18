from flask import Blueprint, request, jsonify
from ..db.base import db
from ..models.user_model import User, DetectionRecord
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
@admin_required  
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
    """
    获取所有病人信息：
    病人姓名(patient_id)、操作医生、所有检测结果、所有检测时间（按时间先后排序）
    """
    # 1. 获取所有去重的病人 ID
    distinct_patients = db.session.query(DetectionRecord.patient_id).distinct().all()
    patient_ids = [p[0] for p in distinct_patients]
    
    result = []
    
    for patient_id in patient_ids:
        # 2. 查询当前病人的 所有检测记录，按时间 正序（最早→最新）
        all_records = (
            DetectionRecord.query
            .filter_by(patient_id=patient_id)
            .order_by(DetectionRecord.detect_time.asc())  # 时间正序：最早在前，最新在后
            .all()
        )
        
        if not all_records:
            continue
        
        # 3. 提取医生信息（取第一条记录的医生即可，同一个病人默认是同一个医生）
        doctor = all_records[0].user
        doctor_name = doctor.username if doctor else "未知医生"
        
        # 4. 遍历所有记录，收集 所有结果 + 所有时间
        total_results = []
        detect_times = []
        for record in all_records:
            total_results.append(record.detect_results)
            detect_times.append(record.detect_time.strftime("%Y-%m-%d %H:%M:%S"))
        
        # 5. 组装返回数据
        result.append({
            "patient_id": patient_id,
            "doctor": doctor_name,
            "total_result": total_results,    # 所有检测结果数组
            "detect_time": detect_times       # 所有检测时间数组
        })
    
    return jsonify(
        code=200,
        total_patients=len(patient_ids),
        data=result,
        msg="Get all patients successfully"
    )

# ------------------------------
# 6. 查询【最近5条】检测记录（按时间最新）
# ------------------------------
@admin_bp.route('/detections/latest', methods=['GET'])
@admin_required
def get_latest_5_detections():
    """
    获取最近5条检测记录，按时间最新排序
    """
    # 查询最近 5 条检测记录（按时间倒序，取前5）
    latest_records = (
        DetectionRecord.query
        .order_by(DetectionRecord.detect_time.desc())  # 最新时间排第一
        .limit(5)  # 只取 5 条
        .all()
    )

    result = []
    for record in latest_records:
        # 获取医生信息
        doctor = record.user
        doctor_name = doctor.username if doctor else "未知医生"

        # 组装返回数据
        result.append({
            "patient_id": record.patient_id,
            "doctor": doctor_name,
            "detect_results": record.detect_results,
            "medical_advice": record.medical_advice,
            "detect_time": record.detect_time.strftime("%Y-%m-%d %H:%M:%S")
        })

    return jsonify(
        code=200,
        data=result,
        msg="Get latest 5 detections successfully"
    )

# ------------------------------
# 7. 删除指定病人的所有检测记录
# ------------------------------
@admin_bp.route('/patient/delete/<string:patient_id>', methods=['DELETE'])
@admin_required
def delete_patient_records(patient_id):
    """
    根据 patient_id 删除该病人的所有检测记录
    ---
    只删除检测记录，不删除用户
    """
    # 1. 查询该病人是否存在检测记录
    records = DetectionRecord.query.filter_by(patient_id=patient_id).all()
    
    if not records:
        return jsonify(code=404, msg=f"未找到病人 {patient_id} 的检测记录"), 404

    # 2. 删除所有记录
    for record in records:
        db.session.delete(record)
    
    db.session.commit()

    return jsonify(
        code=200, 
        msg=f"病人 {patient_id} 的所有检测记录已删除",
        deleted_count=len(records)
    )

# ------------------------------
# 8. 获取系统患者总数（去重）
# ------------------------------
@admin_bp.route('/patients/count', methods=['GET'])
@admin_required
def get_patients_count():
    """
    获取系统所有患者总数（去重 patient_id）
    """
    # 去重统计患者总数
    count = db.session.query(DetectionRecord.patient_id).distinct().count()

    return jsonify(
        code=200,
        data={
            "total_patients_count": count
        },
        msg="获取患者总数成功"
    )