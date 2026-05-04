from flask import Flask
from flask_cors import CORS
from flask_socketio import SocketIO
from config.config import Config

from .api.auth_routes import auth_bp
from .db.base import db


socketio = SocketIO(
    cors_allowed_origins="*",
    manage_session=False
)


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)

    CORS(app)

    app.register_blueprint(auth_bp)

    socketio.init_app(app)

    with app.app_context():
        db.create_all()

        from .models.user_model import User
        from werkzeug.security import generate_password_hash

        admin_username = Config.DEFAULT_ADMIN_USERNAME
        admin_password = Config.DEFAULT_ADMIN_PASSWORD

        admin_user = User.query.filter_by(username=admin_username).first()
        if not admin_user:
            admin_user = User(
                username=admin_username,
                password_hash=generate_password_hash(admin_password),
                role='admin'
            )
            db.session.add(admin_user)
            db.session.commit()
            print(f"✅ 已创建默认管理员用户: {admin_username}/{admin_password}")

    return app