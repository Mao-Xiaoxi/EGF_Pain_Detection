"""AI 上传参数校验单元测试。"""

import importlib.util
from pathlib import Path

_validators_path = Path(__file__).resolve().parents[1] / "app/utils/validators.py"
_spec = importlib.util.spec_from_file_location("validators", _validators_path)
validators = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(validators)

validate_fusion_method = validators.validate_fusion_method
validate_upload_files = validators.validate_upload_files


def test_validate_fusion_ok():
    assert validate_fusion_method("average") is None


def test_validate_fusion_missing():
    assert validate_fusion_method(None) == "缺少 fusion_method"


def test_validate_fusion_invalid():
    assert "无效的 fusion_method" in validate_fusion_method("bad")


def test_validate_upload_ok():
    assert validate_upload_files("v.mp4", "e.csv", "g.csv") is None


def test_validate_upload_bad_video():
    assert validate_upload_files("v.txt", "e.csv", "g.csv") is not None


def test_validate_upload_bad_ecg():
    assert validate_upload_files("v.mp4", "e.mp4", "g.csv") is not None
