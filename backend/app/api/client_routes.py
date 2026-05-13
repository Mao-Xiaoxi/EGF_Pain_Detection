from flask import Blueprint, request, jsonify
from ..core.auth_jwt import token_required  # 通用登录验证
from ..db.base import db
from ..models.user_model import User, DetectionRecord
from datetime import datetime
import requests

# 客户端蓝图
client_bp = Blueprint('client', __name__, url_prefix='/api/client')

# ------------------------------
# 1. 获取【当前登录用户】的检测历史
# ------------------------------
@client_bp.route('/detection/history', methods=['GET'])
@token_required  # 必须登录
def get_detection_history(current_user):
    records = DetectionRecord.query.filter_by(user_id=current_user.id).order_by(DetectionRecord.detect_time.desc()).all()

    result = []
    for r in records:
        result.append({
            "id": r.id,
            "patient_id": r.patient_id,
            "detect_results": r.detect_results,
            "detect_time": r.detect_time.strftime("%Y-%m-%d %H:%M:%S"),
            "medical_advice": r.medical_advice
        })

    return jsonify(code=200, data=result)

# 测试接口
@client_bp.route('/test/save_detection', methods=['POST'])
@token_required 
def test_save_detection(current_user):
    """
    测试接口：仅测试检测记录提交到数据库
    不传文件、不调用AI，直接模拟数据入库
    """
    try:
        pain_level = 3.5        
        prob = [0.1, 0.3, 0.6]    
        detect_results = [float(pain_level)]

        record = DetectionRecord(
            user_id=current_user.id,
            patient_id='李四',
            detect_results=detect_results,
            medical_advice=f"[测试数据] 疼痛等级: {pain_level}",
            detect_time=datetime.utcnow()
        )

        db.session.add(record)
        db.session.commit()

        return jsonify(
            code=200,
            msg="✅ 测试接口：数据库保存成功",
            data={
                "user_id": current_user.id,
                "pain_level": pain_level,
                "prob": prob,
                "record_id": record.id,
                "test_mode": True
            }
        )

    except Exception as e:
        # 出错回滚
        db.session.rollback()
        return jsonify(
            code=500,
            msg="❌ 测试接口：数据库保存失败",
            error=str(e)
        ), 500

# 2. 上传文件 → AI推理 → 保存结果到数据库
@client_bp.route('/detection/infer-upload', methods=['POST'])
@token_required
def detect_and_save(current_user):
    try:
        # 1. 获取前端上传的文件
        video = request.files.get('video')
        ecg = request.files.get('ecg')
        gsr = request.files.get('gsr')
        fusion_method = request.form.get('fusion_method', 'average')

        if not video or not ecg or not gsr:
            return jsonify(code=400, msg="请上传全部文件"), 400

        # 2. 直接转发文件给 AI（正确接口！）
        ai_url = "http://ai_service:5001/ai/infer-upload"

        files = {
            'video': (video.filename, video.read(), video.content_type),
            'ecg': (ecg.filename, ecg.read(), ecg.content_type),
            'gsr': (gsr.filename, gsr.read(), gsr.content_type),
        }

        data = {'fusion_method': fusion_method}

        # 发送
        ai_response = requests.post(ai_url, files=files, data=data, timeout=120)
        ai_result = ai_response.json()

        if ai_response.status_code != 200:
            return jsonify(code=500, msg="AI服务错误", error=ai_result), 500

        # 3. 结果返回
        pain_level = ai_result.get('pain_level', 0)
        record = DetectionRecord(
            user_id=current_user.id,
            patient_id=video.filename,
            detect_results=[float(pain_level)],
            medical_advice=f"疼痛等级: {pain_level}",
        )
        db.session.add(record)
        db.session.commit()

        return jsonify(code=200, data=ai_result)

    except Exception as e:
        db.session.rollback()
        return jsonify(code=500, error=str(e)), 500