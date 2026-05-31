"""检测服务单元测试（不依赖数据库，使用内存对象）。"""

from datetime import datetime
from types import SimpleNamespace

from app.services.detection_service import group_records_by_patient, format_detection_record


def _record(user, patient_id, level, dt):
    return SimpleNamespace(
        id=1,
        patient_id=patient_id,
        detect_results=[float(level)],
        detect_time=dt,
        medical_advice=f"等级 {level}",
        user=user,
    )


def test_group_records_by_patient_sorted():
    doctor = SimpleNamespace(username="doc1")
    r1 = _record(doctor, "张三", 1, datetime(2026, 5, 1, 10, 0, 0))
    r2 = _record(doctor, "张三", 2, datetime(2026, 5, 2, 10, 0, 0))
    r3 = _record(doctor, "李四", 0, datetime(2026, 5, 1, 12, 0, 0))

    grouped = group_records_by_patient([r1, r2, r3])
    by_id = {g["patient_id"]: g for g in grouped}

    assert len(by_id) == 2
    assert by_id["张三"]["total_result"] == [[1.0], [2.0]]
    assert by_id["张三"]["detect_time"][0] == "2026-05-01 10:00:00"
    assert by_id["张三"]["detect_time"][1] == "2026-05-02 10:00:00"


def test_group_records_include_doctor():
    doctor = SimpleNamespace(username="admin_doc")
    r = _record(doctor, "王五", 3, datetime(2026, 5, 3, 8, 0, 0))
    grouped = group_records_by_patient([r], include_doctor=True)
    assert grouped[0]["doctor"] == "admin_doc"


def test_format_detection_record_without_doctor():
    doctor = SimpleNamespace(username="d")
    r = _record(doctor, "赵六", 2, datetime(2026, 5, 4, 9, 0, 0))
    r.id = 99
    payload = format_detection_record(r)
    assert payload["patient_id"] == "赵六"
    assert "doctor" not in payload
