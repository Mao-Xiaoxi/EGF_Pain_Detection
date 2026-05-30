"""全局异常与 JWT 错误处理，统一 API 响应格式。"""

import logging

from flask import jsonify
from flask_jwt_extended.exceptions import JWTExtendedException
from sqlalchemy.exc import SQLAlchemyError
from werkzeug.exceptions import HTTPException

logger = logging.getLogger(__name__)


def register_error_handlers(app):
    @app.errorhandler(400)
    def bad_request(err):
        return jsonify(code=400, msg=getattr(err, "description", "请求参数错误")), 400

    @app.errorhandler(404)
    def not_found(_err):
        return jsonify(code=404, msg="接口不存在"), 404

    @app.errorhandler(405)
    def method_not_allowed(_err):
        return jsonify(code=405, msg="请求方法不允许"), 405

    @app.errorhandler(413)
    def payload_too_large(_err):
        return jsonify(code=413, msg="上传文件过大"), 413

    @app.errorhandler(SQLAlchemyError)
    def database_error(err):
        logger.exception("数据库错误: %s", err)
        from ..db.base import db

        db.session.rollback()
        return jsonify(code=500, msg="数据库操作失败"), 500

    @app.errorhandler(JWTExtendedException)
    def jwt_error(err):
        return jsonify(code=401, msg=str(err) or "认证失败"), 401

    @app.errorhandler(HTTPException)
    def http_exception(err):
        code = err.code if err.code else 500
        return jsonify(code=code, msg=err.description or "请求失败"), code

    @app.errorhandler(Exception)
    def unhandled_exception(err):
        logger.exception("未处理异常: %s", err)
        from ..db.base import db

        db.session.rollback()
        return jsonify(code=500, msg="服务器内部错误"), 500

    @app.teardown_appcontext
    def teardown_db_session(_exc=None):
        from ..db.base import db

        db.session.remove()
