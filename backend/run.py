import logging
import warnings
from flask import Flask
from flask_jwt_extended import JWTManager

warnings.filterwarnings("ignore", category=FutureWarning)
warnings.filterwarnings("ignore", category=UserWarning)

from app import create_app, socketio

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)


def create_and_init_app():
    app = create_app()

    app.config['JWT_SECRET_KEY'] = app.config.get('JWT_SECRET_KEY')
    app.config['JWT_ALGORITHM'] = app.config.get('JWT_ALGORITHM')
    app.config['JWT_ACCESS_TOKEN_EXPIRES'] = app.config.get('JWT_ACCESS_TOKEN_EXPIRES')
    app.config['JWT_REFRESH_TOKEN_EXPIRES'] = app.config.get('JWT_REFRESH_TOKEN_EXPIRES')
    app.config['JWT_TOKEN_LOCATION'] = app.config.get('JWT_TOKEN_LOCATION')
    app.config['JWT_HEADER_NAME'] = app.config.get('JWT_HEADER_NAME')
    app.config['JWT_HEADER_TYPE'] = app.config.get('JWT_HEADER_TYPE')

    from app.api.auth_routes import TOKEN_BLACKLIST
    jwt = JWTManager(app)

    @jwt.token_in_blocklist_loader
    def check_if_token_in_blacklist(jwt_header, jwt_payload):
        return jwt_payload["jti"] in TOKEN_BLACKLIST

    logging.info("✅ create_and_init_app 应用初始化完成")
    return app


app = create_and_init_app()

if __name__ == "__main__":
    socketio.run(
        app,
        host="0.0.0.0",
        port=5000,
        debug=True,
        allow_unsafe_werkzeug=True
    )