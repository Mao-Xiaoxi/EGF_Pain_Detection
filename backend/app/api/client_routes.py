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
        video = request.files.get('video')
        ecg = request.files.get('ecg')
        gsr = request.files.get('gsr')
        fusion_method = request.form.get('fusion_method', 'average')
        
        patient_name = request.form.get('patient_name', '').strip()

        if not video or not ecg or not gsr:
            return jsonify(code=400, msg="请上传全部文件"), 400
        if not patient_name:
            return jsonify(code=400, msg="请输入病人姓名"), 400

        ai_url = "http://egf-ai-service:5001/ai/infer-upload"

        files = {
            'video': (video.filename, video.read(), video.content_type),
            'ecg': (ecg.filename, ecg.read(), ecg.content_type),
            'gsr': (gsr.filename, gsr.read(), gsr.content_type),
        }

        data = {
                'fusion_method': fusion_method,
                 'patient_name': patient_name 
                }

        print("successfully saved files, starting prediction...")
        ai_response = requests.post(ai_url, files=files, data=data, timeout=120)
        ai_result = ai_response.json()

        if ai_response.status_code != 200:
            print("AI service error:", ai_result)
            return jsonify(code=500, msg="AI服务错误", error=ai_result), 500
        pain_level = ai_result.get('pain_level', 0)
        record = DetectionRecord(
            user_id=current_user.id,
            patient_id=patient_name, 
            detect_results=[float(pain_level)],
            medical_advice=f"疼痛等级: {pain_level}",
        )
        
        db.session.add(record)
        db.session.commit()

        return jsonify(code=200, data=ai_result)

    except Exception as e:
        db.session.rollback()
        print("错误详情：", str(e)) 
        return jsonify(code=500, error=str(e)), 500
    
# ------------------------------
# 【医生专用】获取当前医生诊断的所有病人列表
# ------------------------------
@client_bp.route('/patients', methods=['GET'])
@token_required  # 必须是登录的医生
def get_my_patients(current_user):
    """
    返回当前登录医生的所有病人（去重），包含：
    病人ID、所有检测结果数组、所有检测时间数组（按时间先后排序）
    """
    # 1. 获取当前医生的所有检测记录
    all_records = DetectionRecord.query.filter_by(
        user_id=current_user.id
    ).all()

    # 2. 按 patient_id 分组（去重）
    patient_map = {}
    for record in all_records:
        pid = record.patient_id
        if pid not in patient_map:
            patient_map[pid] = []
        patient_map[pid].append(record)

    # 3. 组装返回数据
    result = []
    for patient_id, records in patient_map.items():
        # 按时间正序排序（最早 → 最新）
        sorted_records = sorted(records, key=lambda x: x.detect_time)
        
        # 收集所有结果和时间
        total_result = [r.detect_results for r in sorted_records]
        detect_time = [r.detect_time.strftime("%Y-%m-%d %H:%M:%S") for r in sorted_records]

        result.append({
            "patient_id": patient_id,
            "total_result": total_result,    # 所有检测结果
            "detect_time": detect_time        # 所有检测时间
        })

    return jsonify(
        code=200,
        total_patients=len(result),
        data=result,
        msg="Get my patients successfully"
    )

# ------------------------------
# 【医生专用】删除指定病人的所有检测记录
# ------------------------------
@client_bp.route('/patient/delete/<string:patient_id>', methods=['DELETE'])
@token_required
def delete_my_patient(current_user, patient_id):
    """
    删除当前登录医生 自己的 某个病人全部检测记录
    只能删自己的病人，安全隔离
    """
    try:
        # 只删除当前医生的记录（安全！）
        records = DetectionRecord.query.filter_by(
            user_id=current_user.id,
            patient_id=patient_id
        ).all()

        if not records:
            return jsonify(code=404, msg="未找到该病人的检测记录"), 404

        # 批量删除
        for record in records:
            db.session.delete(record)
        
        db.session.commit()
        return jsonify(
            code=200,
            msg=f"病人 {patient_id} 的所有记录已删除",
            deleted_count=len(records)
        )

    except Exception as e:
        db.session.rollback()
        return jsonify(code=500, msg="删除失败", error=str(e)), 500


# ------------------------------
# 【医生专用】删除单条检测记录（按记录ID）
# ------------------------------
@client_bp.route('/detection/delete/<int:record_id>', methods=['DELETE'])
@token_required
def delete_detection_record(current_user, record_id):
    """
    删除单条检测记录，只能删自己的
    """
    record = DetectionRecord.query.filter_by(
        id=record_id,
        user_id=current_user.id
    ).first()

    if not record:
        return jsonify(code=404, msg="记录不存在或无权限删除"), 404

    try:
        db.session.delete(record)
        db.session.commit()
        return jsonify(code=200, msg="检测记录已删除")
    
    except Exception as e:
        db.session.rollback()
        return jsonify(code=500, msg="删除失败", error=str(e)), 500