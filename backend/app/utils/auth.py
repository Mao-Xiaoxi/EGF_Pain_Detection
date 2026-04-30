from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from werkzeug.security import generate_password_hash, check_password_hash
from ..db.base import db
from ..models.user_model import User


TOKEN_BLACKLIST = set()


def hash_password(password: str) -> str:
    return generate_password_hash(password)


def verify_password(password: str, hashed_password: str) -> bool:
    return check_password_hash(hashed_password, password)


def create_access_token_for_user(username: str, additional_claims: dict = None) -> str:
    return create_access_token(identity=username, additional_claims=additional_claims)


def get_user_by_patient_id(patient_id: str):
    try:
        user = User.query.filter_by(username=patient_id).first()
        return user
    except Exception as e:
        print(f"查询用户失败: {e}")
        return None


def register_patient(patient_id: str, password: str, name: str = "未知", role: str = "pending"):
    if get_user_by_patient_id(patient_id):
        return False, "用户名已存在"

    try:
        new_user = User(username=patient_id, password_hash=password, role=role)
        db.session.add(new_user)
        db.session.commit()
        return True, "注册成功，请等待管理员分配权限"
    except Exception as e:
        db.session.rollback()
        return False, f"注册失败：{str(e)}"


def delete_patient(patient_id: str):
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


@jwt_required()
def get_current_user():
    current_user_username = get_jwt_identity()
    user = User.query.filter_by(username=current_user_username).first()
    return user