from app.models.user_model import User
from backend.app.utils.auth import verify_password, hash_password, create_access_token_for_user
from backend.app.db.base import db



"""测试代码，已弃用"""
class UserService:
    @staticmethod
    def login(username, password):
        if username == 'admin':
            if password == '123456':
                return {
                    "code": 200,
                    "token": "叮咚鸡叮咚鸡",
                    "role": "server"
                }
            else:
                raise ValueError("密码错误")
        elif username == 'patient001':
            if password == '123456':
                return {
                    "code": 100,
                    "token": "哈吉米南北绿豆",
                    "role": "client"
                }
            else:
                raise ValueError("密码错误")
        else:
            raise ValueError("账号错误")

    @staticmethod
    def register(username, password):
        if username == 'admin':
            raise ValueError("用户名已存在")
        else:
            return {
                "code": 200,
                "msg": "注册成功"
            }
        
# class UserService:
#     def login(self, username: str, password: str):
#         # 1. 从数据库查用户
#         user = User.query.filter_by(username=username).first()

#         # 2. 用户不存在 / 密码错误
#         if not user or not verify_password(password, user.hashed_password):
#             raise ValueError("账号或密码错误")

#         # 3. 登录成功 → 生成JWT token
#         access_token = create_access_token_for_user(username)
#         return {
#             "access_token": access_token,
#             "token_type": "bearer",
#             "role": user.role,
#             "username": user.username
#         }

#     def register(self, username: str, password: str):
#         # 检查用户是否已存在
#         existing = User.query.filter_by(username=username).first()
#         if existing:
#             raise ValueError("用户名已存在")

#         # 密码加密
#         hashed_pwd = hash_password(password)

#         # 创建用户
#         new_user = User(
#             username=username,
#             hashed_password=hashed_pwd,
#             role="server"  # 默认医护端
#         )

#         db.session.add(new_user)
#         db.session.commit()

#         return {"msg": "注册成功"}