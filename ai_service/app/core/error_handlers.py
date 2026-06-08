"""AI 服务全局异常处理。"""

import logging

from flask import jsonify
from werkzeug.exceptions import HTTPException

logger = logging.getLogger(__name__)


def register_error_handlers(app):
    @app.errorhandler(413)
    def payload_too_large(_err):
        return jsonify({"error": "上传文件过大"}), 413

    @app.errorhandler(HTTPException)
    def http_exception(err):
        return jsonify({"error": err.description or "请求失败"}), err.code or 500

    @app.errorhandler(Exception)
    def unhandled(err):
        logger.exception("AI 服务未处理异常: %s", err)
        return jsonify({"error": "服务器内部错误"}), 500
