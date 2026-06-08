"""健康检查 API：数据库与 AI 服务连通性探活。"""

import logging

import requests
from flask import Blueprint, jsonify

from ..db.base import db
from config.config import Config

logger = logging.getLogger(__name__)

health_bp = Blueprint("health", __name__, url_prefix="/api")


@health_bp.route("/health", methods=["GET"])
def health():
    """服务存活与依赖连通性检查。"""
    status = {"service": "backend", "status": "healthy", "checks": {}}

    try:
        db.session.execute(db.text("SELECT 1"))
        status["checks"]["database"] = "ok"
    except Exception as exc:
        logger.warning("数据库健康检查失败: %s", exc)
        status["checks"]["database"] = "error"
        status["status"] = "degraded"

    try:
        resp = requests.get(
            f"{Config.AI_SERVICE_URL}/ai/health",
            params={"quick": "1"},
            timeout=Config.AI_SERVICE_HEALTH_TIMEOUT,
        )
        if resp.ok:
            body = resp.json()
            status["checks"]["ai_service"] = (
                "ok" if body.get("model_loaded") else "unloaded"
            )
        else:
            status["checks"]["ai_service"] = "error"
            status["status"] = "degraded"
    except requests.RequestException as exc:
        logger.warning("AI 服务健康检查失败: %s", exc)
        status["checks"]["ai_service"] = "unreachable"
        status["status"] = "degraded"

    # 进程存活即返回 200；依赖异常时 status=degraded，便于编排探活不误杀主服务
    return jsonify(code=200, data=status), 200
