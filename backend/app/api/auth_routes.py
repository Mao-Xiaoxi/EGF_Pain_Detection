from flask import Blueprint, request, jsonify
from ..services.auth_service import AuthService
from ..core.security import create_access_token

auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    print(data)
    AuthService.print_all_users() 
    if not data or 'username' not in data or 'password' not in data:
        return jsonify(code=400, msg="参数错误"), 400

    ok, res = AuthService.authenticate_user(data['username'], data['password'])
    if ok:
        token = create_access_token(res['user_id'], res['username'])
        return jsonify(code=200, msg="登录成功", token=token), 200

    return jsonify(code=402, msg="账号或密码错误"), 401
