"""检测记录相关的可复用查询与聚合逻辑。"""

from collections import defaultdict
from datetime import datetime
from typing import Iterable, List, Dict, Any

from ..models.user_model import DetectionRecord

DATETIME_FORMAT = "%Y-%m-%d %H:%M:%S"


def _format_datetime(value: datetime) -> str:
    """统一 API 时间格式；数据库字段为非空，此处保留兜底便于测试构造对象。"""
    if not value:
        return ""
    return value.strftime(DATETIME_FORMAT)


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
    for patient_id in sorted(patient_map):
        patient_records = patient_map[patient_id]
        sorted_records = sorted(patient_records, key=lambda r: r.detect_time)
        item: Dict[str, Any] = {
            "patient_id": patient_id,
            "total_result": [r.detect_results for r in sorted_records],
            "detect_time": [
                _format_datetime(r.detect_time) for r in sorted_records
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
        "detect_time": _format_datetime(record.detect_time),
    }
    if include_doctor:
        doctor = record.user
        payload["doctor"] = doctor.username if doctor else "未知医生"
    return payload
