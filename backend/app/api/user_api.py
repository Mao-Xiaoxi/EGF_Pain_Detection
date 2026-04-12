
from flask import Blueprint, request, jsonify
from app.services.user_service import UserService
from app.utils.auth import get_current_user
from app.db.base import db


"""测试代码，已弃用"""
user_bp = Blueprint('user', __name__, url_prefix='/api/users')

# 登录接口
@user_bp.route('/', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')

    if not username or not password:
        return jsonify({"error": "用户名和密码不能为空"}), 400

    service = UserService()
    try:
        result = service.login(username, password)
        return jsonify(result)
    except ValueError as e:
        return jsonify({"error": str(e)}), 401

# 注册接口
@user_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')

    if not username or not password:
        return jsonify({"error": "用户名和密码不能为空"}), 400

    service = UserService()
    try:
        result = service.register(username, password)
        return jsonify(result)
    except ValueError as e:
        return jsonify({"error": str(e)}), 400

# 示例受保护路由：获取当前用户信息
@user_bp.route('/me', methods=['GET'])
def get_current_user_info():
    try:
        current_user = get_current_user()
        return jsonify({
            "username": current_user.username,
            "role": current_user.role
        })
    except Exception as e:
        return jsonify({"error": "未授权"}), 401