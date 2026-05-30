"""
兼容层：历史代码从本模块导入装饰器。

新代码请统一使用 ``app.core.auth_jwt``。
"""

from ..core.auth_jwt import (  # noqa: F401
    active_required,
    admin_required,
    client_required,
    role_required,
)
