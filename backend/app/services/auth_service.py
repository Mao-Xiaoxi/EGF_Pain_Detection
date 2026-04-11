# 这是修复后的完整认证服务文件
from backend.app.models.user_model import User
from backend.app.db.base import db
from backend.app.core.security import verify_password
from flask import current_app

class AuthService:
    @staticmethod
    def authenticate_user(username, password):
        try:
            with current_app.app_context():
                # 打印接收的参数（调试用）
                print({"username": username, "password": password})
                
                # 查询用户
                user = User.query.filter_by(username=username).first()
                if not user:
                    return False, None
                
                # 验证密码
                if verify_password(user.password_hash, password):
                    return True, {"user_id": user.id, "username": user.username}
                return False, None
        except Exception as e:
            print("登录异常：", e)
            return False, None

    @staticmethod
    def print_all_users():
        """打印数据库所有用户"""
        try:
            with current_app.app_context():
                all_users = User.query.all()
                
                if not all_users:
                    print("📭 数据库中暂无用户")
                    return
                
                print("\n" + "="*50)
                print("📋 数据库所有用户")
                print("="*50)
                for user in all_users:
                    print(f"ID: {user.id}")
                    print(f"用户名: {user.username}")
                    print(f"创建时间: {user.created_at}")
                    print("-"*30)
        except Exception as e:
            print(f"❌ 查询失败: {e}")