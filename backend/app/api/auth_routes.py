from flask import Blueprint, request, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from ..db.base import db
from ..models.user_model import User
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity,get_jwt,create_refresh_token

#from ..core.security import create_access_token

TOKEN_BLACKLIST = set() #创建临时集合

auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')

def get_user_by_patient_id(patient_id: str):
    """
    根据 patient_id 查询用户
    """
    try:
        user = User.query.filter_by(username=patient_id).first()
        return user
    except Exception as e:
        print(f"查询用户失败: {e}")
        return None

def register_patient(patient_id: str, password: str, name: str = "未知"):
    """注册用户"""
    if get_user_by_patient_id(patient_id):
        return False, "用户名已存在"

    try:
        new_user = User(username=patient_id, password_hash=password)
        db.session.add(new_user)
        db.session.commit()
        return True, "注册成功"
    except Exception as e:
        db.session.rollback()
        return False, f"注册失败：{str(e)}"

def delete_patient(patient_id: str):
    """删除用户"""
    try:
        user = User.query.filter_by(username=patient_id).first()
        if not user:
            return False, "用户不存在"
        
        db.session.delete(user)
        db.session.commit()
        return True, "删除用户成功"
    except Exception as e:
        db.session.rollback()
        return False, f"删除失败：{str(e)}"

# ===================== 调试函数：打印数据库所有内容 =====================
def print_all_database_data():
    """
    打印用户表的所有数据
    """
    try:
        users = User.query.all()
        
        print("=" * 80)
        print(f"📊 数据库表 pm_users 共查询到 {len(users)} 条数据")
        print("=" * 80)
        
        # 遍历打印每一条数据
        for index, user in enumerate(users, 1):
            print(f"\n【第 {index} 条数据】")
            print(f"ID：{user.id}")
            print(f"用户名：{user.username}")
            print(f"创建时间：{user.created_at}")
                
        print("=" * 80)
        print("✅ 数据打印完成！")
        
    except Exception as e:
        print(f"❌ 打印数据失败：{str(e)}")
        
        
@auth_bp.route('/refresh', methods=['POST'])
@jwt_required(refresh=True)  # 仅允许refresh_token访问
def refresh_token():
    """刷新访问令牌，access_token过期后前端自动调用"""
    # 获取当前登录用户身份
    current_user = get_jwt_identity()
    claims = get_jwt()
    role = claims.get("role", "client")

    # 生成新的access_token
    new_access_token = create_access_token(
        identity=current_user,
        additional_claims={"role": role}
    )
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
    # 默认角色为client，admin用户需要手动设置
    role = 'admin' if username == 'admin' else 'client'
    
    if not check_password_hash(hashed_password, password):
        return jsonify(code=401, role='unknow'), 401

    access_token = create_access_token(identity=username, additional_claims={"role": role})
    refresh_token = create_refresh_token(identity=username, additional_claims={"role": role})

    return jsonify(
        code=200,
        access_token=access_token,   # 用于接口鉴权
        refresh_token=refresh_token, # 用于刷新token
        role=role
    ), 200

@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    if not data or 'username' not in data or 'password' not in data:
        return jsonify(code=400, msg="参数错误"), 400

    name = data.get('name', '未知')
    encrypted_password=generate_password_hash(data['password'])
    success, msg = register_patient(data['username'], encrypted_password, name)
    #print_all_database_data()  
    if success:
        return jsonify(code=200, msg=msg), 200
    return jsonify(code=400, msg=msg), 400

@auth_bp.route('/delete', methods=['POST'])
@jwt_required()
def delete_user():
    data = request.get_json()
    if not data or ('username' not in data):
        return jsonify(code=400, msg="参数错误：需要 username"), 400

    current_username = get_jwt_identity()
    jwt_data = get_jwt()
    current_role = jwt_data["role"]
    
    print(current_role)
    if current_role != 'admin':
        return jsonify(code=403, msg="无权限，仅管理员可删除用户"), 403
    if data['username'] == 'admin':
        return jsonify(code=403, msg="禁止删除管理员账号"), 403

    success, msg = delete_patient(data.get('username'))
    if success:
        return jsonify(code=200, msg=msg), 200
    return jsonify(code=400, msg=msg), 400

@auth_bp.route('/logout', methods=['POST'])
@jwt_required()  # 必须登录才能登出
def logout():
    """
    用户登出：将当前Token加入黑名单
    前端调用后，当前Token立即失效，无法再使用
    """
    # 获取当前Token的唯一标识 jti
    jti = get_jwt()["jti"]
    # 加入黑名单
    TOKEN_BLACKLIST.add(jti)
    
    return jsonify(
        code=200,
        msg="登出成功，当前令牌已失效"
    ), 200

