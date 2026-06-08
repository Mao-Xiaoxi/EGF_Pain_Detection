"""后端请求参数校验工具。

路由层只负责把 HTTP 请求转换为 Python 数据；字段清洗和枚举校验集中在这里，
便于单元测试覆盖，也避免不同接口给出不一致的错误信息。
"""

from typing import Any, Optional

from ..models.user_model import User

ALLOWED_FUSION_METHODS = frozenset({"average", "weighted", "vote"})
ACTIVE_ROLES = frozenset({User.ROLE_ADMIN, User.ROLE_CLIENT})
ASSIGNABLE_ROLES = frozenset({User.ROLE_ADMIN, User.ROLE_CLIENT, User.ROLE_PENDING})
PATIENT_ID_MAX_LENGTH = 80
USERNAME_MAX_LENGTH = 80


def normalize_text(value: Any) -> str:
    """将输入转为去首尾空白的字符串；非字符串值视为无效并返回空串。"""
    if not isinstance(value, str):
        return ""
    return value.strip()


def require_text(
    payload: dict,
    field: str,
    *,
    max_length: Optional[int] = None,
) -> tuple[Optional[str], Optional[str]]:
    """读取必填文本字段，返回 ``(value, error_message)``。"""
    value = normalize_text(payload.get(field))
    if not value:
        return None, f"缺少或为空: {field}"
    if max_length is not None and len(value) > max_length:
        return None, f"{field} 长度不能超过 {max_length} 个字符"
    return value, None


def validate_role(role: Any, *, allow_pending: bool = True) -> Optional[str]:
    """校验角色枚举，返回错误信息；合法时返回 ``None``。"""
    allowed_roles = ASSIGNABLE_ROLES if allow_pending else ACTIVE_ROLES
    if normalize_text(role) not in allowed_roles:
        choices = "/".join(sorted(allowed_roles))
        return f"无效角色，仅支持：{choices}"
    return None


def validate_fusion_method(method: Any) -> Optional[str]:
    """校验 AI 融合方法。"""
    if normalize_text(method) not in ALLOWED_FUSION_METHODS:
        choices = ", ".join(sorted(ALLOWED_FUSION_METHODS))
        return f"无效的 fusion_method，可选: {choices}"
    return None
