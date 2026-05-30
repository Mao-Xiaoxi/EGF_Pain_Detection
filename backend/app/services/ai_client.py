"""调用 AI 推理服务的封装，集中处理超时与网络异常。"""

import logging
from typing import Any, Dict, Optional, Tuple

import requests
from flask import current_app

logger = logging.getLogger(__name__)


class AIServiceError(Exception):
    """AI 服务调用失败。"""

    def __init__(self, message: str, status_code: Optional[int] = None, detail: Any = None):
        super().__init__(message)
        self.status_code = status_code
        self.detail = detail


def infer_upload(
    files: Dict[str, Tuple[str, bytes, str]],
    form_data: Dict[str, str],
) -> Dict[str, Any]:
    """
    转发 multipart 请求到 AI 服务。

    Returns:
        推理结果 dict

    Raises:
        AIServiceError
    """
    url = f"{current_app.config['AI_SERVICE_URL']}/ai/infer-upload"
    timeout = current_app.config.get("AI_SERVICE_INFER_TIMEOUT", 120)

    try:
        response = requests.post(url, files=files, data=form_data, timeout=timeout)
    except requests.Timeout as exc:
        logger.error("AI 服务推理超时 (%ss)", timeout)
        raise AIServiceError("AI 服务响应超时，请稍后重试") from exc
    except requests.ConnectionError as exc:
        logger.error("无法连接 AI 服务: %s", url)
        raise AIServiceError("AI 服务不可用，请确认 ai_service 已启动") from exc
    except requests.RequestException as exc:
        logger.exception("AI 服务请求异常")
        raise AIServiceError("AI 服务请求失败") from exc

    try:
        payload = response.json()
    except ValueError as exc:
        logger.error("AI 服务返回非 JSON: status=%s", response.status_code)
        raise AIServiceError("AI 服务返回格式异常", response.status_code) from exc

    if response.status_code != 200:
        err_msg = payload.get("error") if isinstance(payload, dict) else str(payload)
        raise AIServiceError(
            f"AI 推理失败: {err_msg or response.status_code}",
            response.status_code,
            payload,
        )

    if not isinstance(payload, dict) or "pain_level" not in payload:
        raise AIServiceError("AI 服务返回数据不完整", response.status_code, payload)

    return payload
