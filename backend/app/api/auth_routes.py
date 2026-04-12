from flask import Blueprint, request, jsonify
from ..services.auth_service import AuthService
from ..core.security import create_access_token

from ..db.base import db
from ..models.user_model import User
from werkzeug.security import generate_password_hash

auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    print(data)
    #AuthService.print_all_users() //打印所有用户信息
    if not data or 'username' not in data or 'password' not in data:
        return jsonify(code=400, msg="参数错误"), 400

    ok, res = AuthService.authenticate_user(data['username'], data['password'])
    if ok:
        token = create_access_token(res['user_id'], res['username'])
        if(data['username'] == 'admin'):
            return jsonify(code=200,token=token,role='admin'), 200
        return jsonify(code=200,token=token,role='client'), 200

    return jsonify(code=402,role='unknow'), 401

@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    if not data or 'username' not in data or 'password' not in data:
        return jsonify(code=400, msg="参数错误"), 400
    success, msg = AuthService.register_user(data['username'], data['password'])

    if success:
        return jsonify(code=200, msg=msg), 200
    return jsonify(code=400, msg=msg), 400

# 新增：删除用户接口（POST 请求）
@auth_bp.route('/delete', methods=['POST'])
def delete_user():
    """{
        删除报文格式示例
        {
        "current_user": "admin",
        "username": "test123"
        }
    """
    data = request.get_json()
    if not data or ('username' not in data):
        return jsonify(code=400, msg="参数错误：需要 username"), 400

    current_username = data.get('current_user', '')
    if current_username != 'admin':
        return jsonify(code=403, msg="无权限，仅管理员可删除用户"), 403
    if data['username'] == 'admin':
        return jsonify(code=403, msg="禁止删除管理员账号"), 403

    success, msg = AuthService.delete_user(
        username=data.get('username')
    )
    if success:
        return jsonify(code=200, msg=msg), 200
    return jsonify(code=400, msg=msg), 400
