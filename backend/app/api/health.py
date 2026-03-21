# backend/app/api/health.py
from flask import Blueprint, jsonify
import time

health_bp = Blueprint('health', __name__, url_prefix='/api')

@health_bp.route('/health', methods=['GET'])
def health_check():
    """健康检查接口"""
    return jsonify({
        'code': 200,
        'msg': 'Flask后端运行正常',
        'data': {
            'status': 'healthy',
            'timestamp': time.time(),
            'service': 'ECG Pain Detection Backend'
        }
    })
