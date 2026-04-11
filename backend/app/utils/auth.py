from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from werkzeug.security import generate_password_hash, check_password_hash
from backend.app.db.base import db
from app.models.user_model import User

def hash_password(password: str) -> str:
    return generate_password_hash(password)

def verify_password(password: str, hashed_password: str) -> bool:
    return check_password_hash(hashed_password, password)

def create_access_token_for_user(username: str) -> str:
    return create_access_token(identity=username)

@jwt_required()
def get_current_user():
    current_user_username = get_jwt_identity()
    user = User.query.filter_by(username=current_user_username).first()
    return user