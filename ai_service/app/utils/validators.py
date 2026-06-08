"""AI 服务请求参数与上传文件校验。"""

import os
from typing import Any, Optional

from werkzeug.utils import secure_filename

ALLOWED_FUSION = frozenset({"average", "weighted", "vote"})
ALLOWED_VIDEO_EXT = frozenset({".mp4", ".avi", ".mov", ".mkv"})
ALLOWED_SIGNAL_EXT = frozenset({".csv", ".txt", ".tsv"})
REQUIRED_MODALITIES = ("video", "ecg", "gsr")


def _ext(filename: Optional[str]) -> str:
    if not isinstance(filename, str) or not filename.strip():
        return ""
    return os.path.splitext(filename.strip())[1].lower()


def validate_upload_files(video_name, ecg_name, gsr_name) -> Optional[str]:
    """校验上传文件扩展名。"""
    if _ext(video_name) not in ALLOWED_VIDEO_EXT:
        return "视频格式不支持，请上传 mp4/avi/mov/mkv"
    if _ext(ecg_name) not in ALLOWED_SIGNAL_EXT:
        return "ECG 文件格式不支持，请上传 csv"
    if _ext(gsr_name) not in ALLOWED_SIGNAL_EXT:
        return "GSR 文件格式不支持，请上传 csv"
    return None


def validate_fusion_method(method: Optional[str]) -> Optional[str]:
    """校验融合方法枚举。"""
    if not isinstance(method, str) or not method.strip():
        return "缺少 fusion_method"
    method = method.strip()
    if method not in ALLOWED_FUSION:
        return f"无效的 fusion_method，可选: {', '.join(sorted(ALLOWED_FUSION))}"
    return None


def safe_upload_filename(field_name: str, original_name: Optional[str]) -> str:
    """生成用于临时目录保存的安全文件名。

    用户上传文件名不参与目录拼接；仅保留原扩展名，避免路径穿越和奇异字符导致保存失败。
    """
    ext = _ext(original_name)
    base = secure_filename(field_name) or "upload"
    return f"{base}{ext}"


def validate_path_payload(file_path: Any) -> Optional[str]:
    """校验 `/ai/infer` 的三模态路径对象。"""
    if not isinstance(file_path, dict):
        return "file_path 必须是包含 video/ecg/gsr 的对象"

    missing = [key for key in REQUIRED_MODALITIES if not file_path.get(key)]
    if missing:
        return f"缺少文件路径: {', '.join(missing)}"

    if _ext(file_path.get("video")) not in ALLOWED_VIDEO_EXT:
        return "视频格式不支持，请使用 mp4/avi/mov/mkv"
    if _ext(file_path.get("ecg")) not in ALLOWED_SIGNAL_EXT:
        return "ECG 文件格式不支持，请使用 csv/txt/tsv"
    if _ext(file_path.get("gsr")) not in ALLOWED_SIGNAL_EXT:
        return "GSR 文件格式不支持，请使用 csv/txt/tsv"
    return None
