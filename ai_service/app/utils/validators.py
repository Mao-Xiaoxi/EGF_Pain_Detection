"""上传与请求参数校验。"""

import os
from typing import Optional

ALLOWED_FUSION = frozenset({"average", "weighted", "vote"})
ALLOWED_VIDEO_EXT = frozenset({".mp4", ".avi", ".mov", ".mkv"})
ALLOWED_SIGNAL_EXT = frozenset({".csv", ".txt", ".tsv"})


def _ext(filename: Optional[str]) -> str:
    if not filename:
        return ""
    return os.path.splitext(filename)[1].lower()


def validate_upload_files(video_name, ecg_name, gsr_name) -> Optional[str]:
    if _ext(video_name) not in ALLOWED_VIDEO_EXT:
        return "视频格式不支持，请上传 mp4/avi/mov/mkv"
    if _ext(ecg_name) not in ALLOWED_SIGNAL_EXT:
        return "ECG 文件格式不支持，请上传 csv"
    if _ext(gsr_name) not in ALLOWED_SIGNAL_EXT:
        return "GSR 文件格式不支持，请上传 csv"
    return None


def validate_fusion_method(method: Optional[str]) -> Optional[str]:
    if not method:
        return "缺少 fusion_method"
    if method not in ALLOWED_FUSION:
        return f"无效的 fusion_method，可选: {', '.join(sorted(ALLOWED_FUSION))}"
    return None
