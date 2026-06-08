"""后端参数校验工具单元测试。"""

from app.models.user_model import User
from app.utils.validators import (
    PATIENT_ID_MAX_LENGTH,
    normalize_text,
    require_text,
    validate_fusion_method,
    validate_role,
)


def test_normalize_text_strips_strings_only():
    assert normalize_text("  doctor01  ") == "doctor01"
    assert normalize_text(123) == ""


def test_require_text_rejects_missing_empty_and_too_long():
    assert require_text({}, "username")[1] == "缺少或为空: username"
    assert require_text({"username": "   "}, "username")[1] == "缺少或为空: username"

    too_long = "x" * (PATIENT_ID_MAX_LENGTH + 1)
    _, err = require_text(
        {"patient_name": too_long},
        "patient_name",
        max_length=PATIENT_ID_MAX_LENGTH,
    )
    assert "长度不能超过" in err


def test_require_text_returns_trimmed_value():
    value, err = require_text({"username": "  patient001 "}, "username")
    assert err is None
    assert value == "patient001"


def test_validate_role_supports_pending_only_when_requested():
    assert validate_role(User.ROLE_PENDING) is None
    assert validate_role(User.ROLE_PENDING, allow_pending=False) is not None
    assert validate_role("bad") is not None


def test_validate_fusion_method_contract():
    assert validate_fusion_method("average") is None
    assert "fusion_method" in validate_fusion_method("median")
