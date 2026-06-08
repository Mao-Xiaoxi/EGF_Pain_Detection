"""AI 推理 API：健康检查、模型列表、路径/上传推理。"""

import logging
import os
import tempfile
from pathlib import Path

import numpy as np
from flask import Blueprint, jsonify, request

from ..core.EGF_model.models.predictor import PainPredictor
from ..utils.validators import (
    safe_upload_filename,
    validate_fusion_method,
    validate_path_payload,
    validate_upload_files,
)

logger = logging.getLogger(__name__)

ai_bp = Blueprint("ai", __name__, url_prefix="/ai")

predictor = PainPredictor()


def _list_core_models() -> list:
    core_dir = Path(__file__).resolve().parent.parent / "core"
    return [
        item.name
        for item in core_dir.iterdir()
        if item.is_dir() and not item.name.startswith("_")
    ]


@ai_bp.route("/health", methods=["GET"])
def health_check():
    """健康检查。quick=1 时仅检查模型是否已加载（供编排探活）。"""
    if request.args.get("quick") == "1":
        loaded = getattr(predictor, "model", None) is not None
        if loaded:
            return jsonify({"status": "healthy", "model_loaded": True})
        return jsonify({"status": "unhealthy", "model_loaded": False}), 503

    try:
        ecg_random = np.random.randn(1, 1, 2816).astype(np.float32)
        gsr_random = np.random.randn(1, 1, 2816).astype(np.float32)
        facial_random = np.random.randn(1, 75, 3, 224, 224).astype(np.float32)

        predictor.model.predict(
            ecg_random, gsr_random, facial_random, fusion_method="average"
        )
        return jsonify({"status": "healthy", "model_loaded": True})
    except Exception as exc:
        logger.error("健康检查失败: %s", exc)
        return jsonify(
            {"status": "unhealthy", "model_loaded": False, "error": str(exc)}
        ), 500


@ai_bp.route("/models", methods=["GET"])
def get_models():
    """返回 app/core 下已注册的模型目录名称。"""
    return jsonify(_list_core_models())


@ai_bp.route("/infer", methods=["POST"])
def infer():
    """推理接口（服务器本地路径）。"""
    data = request.get_json(silent=True) or {}
    file_path = data.get("file_path")
    fusion_method = data.get("fusion_method")

    path_err = validate_path_payload(file_path)
    if path_err:
        return jsonify({"error": path_err}), 400

    fusion_err = validate_fusion_method(fusion_method)
    if fusion_err:
        return jsonify({"error": fusion_err}), 400

    try:
        result = predictor.predict(
            video_path=file_path.get("video"),
            ecg_csv_path=file_path.get("ecg"),
            gsr_csv_path=file_path.get("gsr"),
            fusion_method=fusion_method,
        )
        return jsonify(result), 200
    except Exception as exc:
        logger.exception("路径推理失败")
        return jsonify({"error": str(exc)}), 500


@ai_bp.route("/infer-upload", methods=["POST"])
def infer_upload():
    """推理接口（multipart 文件上传，推荐）。"""
    try:
        video_file = request.files.get("video")
        ecg_file = request.files.get("ecg")
        gsr_file = request.files.get("gsr")
        fusion_method = request.form.get("fusion_method")

        if not video_file or not ecg_file or not gsr_file:
            return jsonify({"error": "Missing required files"}), 400

        fusion_err = validate_fusion_method(fusion_method)
        if fusion_err:
            return jsonify({"error": fusion_err}), 400

        file_err = validate_upload_files(
            video_file.filename, ecg_file.filename, gsr_file.filename
        )
        if file_err:
            return jsonify({"error": file_err}), 400

        with tempfile.TemporaryDirectory() as temp_dir:
            video_path = os.path.join(
                temp_dir,
                safe_upload_filename("video", video_file.filename),
            )
            ecg_path = os.path.join(
                temp_dir,
                safe_upload_filename("ecg", ecg_file.filename),
            )
            gsr_path = os.path.join(
                temp_dir,
                safe_upload_filename("gsr", gsr_file.filename),
            )
            video_file.save(video_path)
            ecg_file.save(ecg_path)
            gsr_file.save(gsr_path)

            result = predictor.predict(
                video_path=video_path,
                ecg_csv_path=ecg_path,
                gsr_csv_path=gsr_path,
                fusion_method=fusion_method,
            )
            return jsonify(result)
    except Exception as exc:
        logger.exception("上传推理失败")
        return jsonify({"error": str(exc)}), 500
