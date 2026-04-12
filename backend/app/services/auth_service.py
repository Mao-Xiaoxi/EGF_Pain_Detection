# 这是修复后的完整认证服务文件
from backend.app.models.user_model import User
from backend.app.db.base import db
from backend.app.core.security import verify_password
from werkzeug.security import generate_password_hash
from flask import current_app

class AuthService:
    @staticmethod
    def register_user(username: str, password: str):
        """
        注册新用户（数据库插入逻辑）
        :param username: 用户名
        :param password: 明文密码
        :return: (成功/失败, 消息)
        """
        try:
            hashed_pw = generate_password_hash(password)
            new_user = User(username=username, password_hash=hashed_pw)
            db.session.add(new_user)
            db.session.commit()
            print(f"✅ 用户 {username} 注册成功！")
            return True, "注册成功"
        
        except Exception as e:
            db.session.rollback()
            print(f"❌ 注册失败：{str(e)}")
            return False, "注册失败，用户名已存在或服务器错误"
        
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
    def delete_user(username: str = None):
        """
        删除用户（支持按ID/用户名删除）
        :param user_id: 用户ID（优先）
        :param username: 用户名
        :return: (成功/失败, 消息)
        """
        try:
            if username:
                user = User.query.filter_by(username=username).first()
            else:
                return False, "参数错误：必须提供用户名"
            if not user:
                return False, "用户不存在"

            db.session.delete(user)
            db.session.commit()

            print(f"✅ 用户删除成功！{'ID:'+str('用户名:'+username)}")
            AuthService.print_all_users()
            return True, "用户删除成功"

        except Exception as e:
            db.session.rollback()
            print(f"❌ 删除用户失败：{str(e)}")
            return False, "删除用户失败，服务器异常"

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