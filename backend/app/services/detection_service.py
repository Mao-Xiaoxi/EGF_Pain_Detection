"""检测记录相关的可复用查询与聚合逻辑。"""

from collections import defaultdict
from typing import Iterable, List, Dict, Any, Optional

from ..models.user_model import DetectionRecord


def group_records_by_patient(
    records: Iterable[DetectionRecord],
    *,
    include_doctor: bool = False,
) -> List[Dict[str, Any]]:
    """
    将检测记录按 patient_id 分组，并按检测时间升序排列。

    Args:
        records: 检测记录列表
        include_doctor: 是否在结果中包含操作医生用户名（管理员视图）
    """
    patient_map: Dict[str, list] = defaultdict(list)
    for record in records:
        patient_map[record.patient_id].append(record)

    result: List[Dict[str, Any]] = []
    for patient_id, patient_records in patient_map.items():
        sorted_records = sorted(patient_records, key=lambda r: r.detect_time)
        item: Dict[str, Any] = {
            "patient_id": patient_id,
            "total_result": [r.detect_results for r in sorted_records],
            "detect_time": [
                r.detect_time.strftime("%Y-%m-%d %H:%M:%S") for r in sorted_records
            ],
        }
        if include_doctor:
            doctor = sorted_records[0].user
            item["doctor"] = doctor.username if doctor else "未知医生"
        result.append(item)

    return result


def format_detection_record(
    record: DetectionRecord,
    *,
    include_doctor: bool = False,
) -> Dict[str, Any]:
    """将单条检测记录格式化为 API 响应字段。"""
    payload: Dict[str, Any] = {
        "id": record.id,
        "patient_id": record.patient_id,
        "detect_results": record.detect_results,
        "medical_advice": record.medical_advice,
        "detect_time": record.detect_time.strftime("%Y-%m-%d %H:%M:%S"),
    }
    if include_doctor:
        doctor = record.user
        payload["doctor"] = doctor.username if doctor else "未知医生"
    return payload
