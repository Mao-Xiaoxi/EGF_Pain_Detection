import logging
from flask import Blueprint, request, jsonify
import os
import tempfile
import numpy as np
from ..core.EGF_model.models.predictor import PainPredictor

ai_bp = Blueprint('ai', __name__, url_prefix='/ai')

# 初始化预测器
predictor = PainPredictor()


@ai_bp.route('/health', methods=['GET'])
def health_check():
    """
    健康检查接口
    用随机向量调用模型推理，验证模型是否正常工作
    """
    try:
        ecg_random = np.random.randn(1, 1, 2816).astype(np.float32)
        gsr_random = np.random.randn(1, 1, 2816).astype(np.float32)
        facial_random = np.random.randn(1, 75, 3, 224, 224).astype(np.float32)

        result = predictor.model.predict(ecg_random, gsr_random, facial_random, fusion_method='average')
        return jsonify({"status": "healthy", "model_loaded": True})
    except Exception as e:
        logging.error(f"健康检查失败: {e}")
        return jsonify({"status": "unhealthy", "model_loaded": False, "error": str(e)}), 500

@ai_bp.route('/models', methods=['GET'])
def get_models():
    """
    获取可用模型列表
    读取app/core下的子文件夹名称作为模型名称
    """
    core_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'core')
    models = [
        d for d in os.listdir(core_dir)
        if os.path.isdir(os.path.join(core_dir, d))
    ]
    return jsonify(models)

@ai_bp.route('/infer', methods=['POST'])
def infer():
    """
    推理接口（路径方式）
    """
    data = request.json
    file_path = data.get('file_path')
    fusion_method = data.get('fusion_method')
    
    if not file_path:
        return jsonify({"error": "Missing file_path"}), 400
    
    try:
        result = predictor.predict(
            video_path=file_path.get('video'),
            ecg_csv_path=file_path.get('ecg'),
            gsr_csv_path=file_path.get('gsr'),
            fusion_method=fusion_method,
        )
        return jsonify(result), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@ai_bp.route('/infer-upload', methods=['POST'])
def infer_upload():
    """推理接口（上传方式）"""
    try:
        # 保存上传的文件
        video_file = request.files.get('video')
        ecg_file = request.files.get('ecg')
        gsr_file = request.files.get('gsr')
        fusion_method = request.files.get('fusion_method')
        
        if not video_file or not ecg_file or not gsr_file:
            return jsonify({"error": "Missing required files"}), 400
        if not fusion_method:
            return jsonify({"error": "Missing fusion_method"}), 400
        
        # 创建临时目录
        with tempfile.TemporaryDirectory() as temp_dir:
            # 保存文件
            video_path = os.path.join(temp_dir, video_file.filename)
            ecg_path = os.path.join(temp_dir, ecg_file.filename)
            gsr_path = os.path.join(temp_dir, gsr_file.filename)
            video_file.save(video_path)
            ecg_file.save(ecg_path)
            gsr_file.save(gsr_path)
            
            # 执行预测
            result = predictor.predict(
                video_path=video_path,
                ecg_csv_path=ecg_path,
                gsr_csv_path=gsr_path,
                fusion_method = request.files.get('fusion_method')
            )
            return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500