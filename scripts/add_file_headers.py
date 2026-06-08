#!/usr/bin/env python3
"""一次性脚本：为源码文件添加文件头简介（已存在则跳过）。"""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# 相对路径 -> 文件头（不含首尾换行，脚本会自动添加）
HEADERS: dict[str, str] = {
    # backend
    "backend/run.py": '"""Flask 后端启动入口：初始化应用并通过 SocketIO 监听 5000 端口。"""',
    "backend/config/config.py": '"""后端配置：数据库、JWT、AI 服务地址等环境变量。"""',
    "backend/config/__init__.py": '"""backend.config 包标识。"""',
    "backend/app/__init__.py": '"""Flask 应用工厂：注册蓝图、扩展、默认管理员与数据库。"""',
    "backend/app/extensions.py": '"""Flask 扩展单例（JWT、SocketIO），供全应用共享。"""',
    "backend/app/core/auth_jwt.py": '"""JWT 鉴权装饰器：admin/client/token 等权限控制。"""',
    "backend/app/core/error_handlers.py": '"""全局异常与 JWT 错误处理，统一 JSON 响应格式。"""',
    "backend/app/core/__init__.py": '"""backend.app.core 包标识。"""',
    "backend/app/db/base.py": '"""SQLAlchemy 数据库扩展实例 db。"""',
    "backend/app/db/__init__.py": '"""backend.app.db 包标识。"""',
    "backend/app/models/user_model.py": '"""数据模型：用户 User 与检测记录 DetectionRecord。"""',
    "backend/app/models/__init__.py": '"""模型层导出 User、DetectionRecord。"""',
    "backend/app/api/auth_routes.py": '"""认证 API：登录、注册、刷新令牌、登出与角色分配。"""',
    "backend/app/api/admin_routes.py": '"""管理员 API：用户管理、全局病人与检测记录。"""',
    "backend/app/api/client_routes.py": '"""医生端 API：病人列表、检测历史、上传推理。"""',
    "backend/app/api/health_routes.py": '"""健康检查 API：数据库与 AI 服务连通性探活。"""',
    "backend/app/services/detection_service.py": '"""检测记录业务逻辑：按病人分组与响应格式化。"""',
    "backend/app/services/ai_client.py": '"""AI 推理服务 HTTP 客户端，处理超时与断连。"""',
    "backend/app/services/__init__.py": '"""backend.app.services 业务服务层包标识。"""',
    "backend/app/utils/auth.py": '"""认证工具：密码哈希、Token 生成、用户注册与黑名单。"""',
    "backend/app/utils/permission.py": '"""权限装饰器兼容层，转发至 auth_jwt 模块。"""',
    "backend/tests/conftest.py": '"""pytest  fixtures：应用上下文与测试客户端。"""',
    "backend/tests/__init__.py": '"""backend 测试包标识。"""',
    "backend/tests/test_auth_api.py": '"""认证与 pending 用户 API 集成测试。"""',
    "backend/tests/test_detection_service.py": '"""检测记录聚合逻辑单元测试（无数据库）。"""',
    "backend/tests/test_robustness.py": '"""鲁棒性测试：404、健康检查、AI 异常与参数校验。"""',
    # ai_service
    "ai_service/run.py": '"""AI 服务启动入口，监听 5001 端口。"""',
    "ai_service/config/config.py": '"""AI 服务配置：密钥、上传目录与大小限制。"""',
    "ai_service/config/__init__.py": '"""ai_service.config 包标识。"""',
    "ai_service/app/__init__.py": '"""AI 服务 Flask 应用工厂。"""',
    "ai_service/app/api/ai_routes.py": '"""AI 推理 API：健康检查、模型列表、路径/上传推理。"""',
    "ai_service/app/api/__init__.py": '"""ai_service.app.api 包标识。"""',
    "ai_service/app/core/error_handlers.py": '"""AI 服务全局异常处理。"""',
    "ai_service/app/utils/validators.py": '"""上传文件与 fusion_method 参数校验。"""',
    "ai_service/app/utils/__init__.py": '"""ai_service.app.utils 包标识。"""',
    "ai_service/app/core/EGF_model/models/predictor.py": '"""疼痛预测封装：整合 ECG/GSR/视频多模态推理。"""',
    "ai_service/app/core/EGF_model/models/fusion_predict.py": '"""多模态融合预测器 FusionPainPredictor 实现。"""',
    "ai_service/app/core/EGF_model/models/model.py": '"""神经网络结构：PainAttnNet、FacialVideoEncoder 等。"""',
    "ai_service/app/core/EGF_model/models/config_parser.py": '"""模型配置文件解析。"""',
    "ai_service/app/core/EGF_model/models/__init__.py": '"""EGF 模型子模块包标识。"""',
    "ai_service/app/core/EGF_model/utils/csv_reader.py": '"""ECG/GSR CSV 信号读取与预处理。"""',
    "ai_service/app/core/EGF_model/utils/video_reader.py": '"""面部视频帧读取与预处理。"""',
    "ai_service/app/core/EGF_model/utils/facecrop.py": '"""视频中人脸检测与裁剪。"""',
    "ai_service/app/core/EGF_model/utils/__init__.py": '"""EGF 模型工具包标识。"""',
    "ai_service/tests/test_validators.py": '"""AI 上传参数校验单元测试。"""',
    # frontend
    "frontend/vite.config.js": "/** Vite 构建配置：Vue 插件、路径别名与开发代理。 */",
    "frontend/vitest.config.js": "/** Vitest 单元测试配置。 */",
    "frontend/src/main.js": "/** Vue 应用入口：挂载路由、Pinia 与全局样式。 */",
    "frontend/src/App.vue": "<!-- 根组件：路由视图与全站页面切换动画。 -->",
    "frontend/src/router/index.js": "/** Vue Router 配置与登录鉴权导航守卫。 */",
    "frontend/src/router/guards.js": "/** 路由权限判断逻辑（可单元测试，防 pending 死循环）。 */",
    "frontend/src/composables/useRouteTransition.js": "/** 根据路由方向解析页面切换动画名称。 */",
    "frontend/src/utils/http.js": "/** Axios 封装：普通 API 与长超时上传 API。 */",
    "frontend/src/utils/authToken.js": "/** 登录 Token 读写、Authorization 头与登出清理。 */",
    "frontend/src/utils/request.js": "/** @deprecated 请使用 utils/http.js */",
    "frontend/src/api/auth.js": "/** 认证相关 API：登录、注册、刷新、登出。 */",
    "frontend/src/api/admin.js": "/** 管理员 API：用户与病人数据管理。 */",
    "frontend/src/api/client.js": "/** 医生端 API：病人列表与检测推理上传。 */",
    "frontend/src/stores/user.ts": "/** Pinia 用户状态：Token、角色与本地持久化。 */",
    "frontend/src/components/TabPanelTransition.vue": "<!-- 工作台内 Tab 面板切换过渡动画组件。 -->",
    "frontend/src/views/LoginView.vue": "<!-- 登录/注册页：账号认证与角色跳转。 -->",
    "frontend/src/views/ClientView.vue": "<!-- 医生工作台：病人管理、疼痛检测与历史记录。 -->",
    "frontend/src/views/ServerView.vue": "<!-- 管理员后台：全局概览、病人与用户管理。 -->",
    "frontend/src/views/Home.vue": "<!-- 旧版入口页（路由已重定向至登录）。 -->",
    "frontend/tests/router.guards.test.js": "/** 路由权限守卫单元测试。 */",
    "frontend/tests/routeTransition.test.js": "/** 页面切换动画解析单元测试。 */",
    "frontend/tests/authToken.test.js": "/** Token 工具函数单元测试。 */",
    "frontend/src/style.css": "/* 全局基础样式：CSS 变量、排版与通用组件外观。 */",
    "frontend/src/styles/theme.css": "/* 主题变量与 Element Plus 覆盖：字体、色板与圆角等设计令牌。 */",
    "frontend/src/styles/transitions.css": "/* 路由与 Tab 面板切换动画：fade、slide 等过渡类名定义。 */",
}


def has_header(text: str) -> bool:
    stripped = text.lstrip()
    return stripped.startswith(('"""', "'''", "/**", "<!--", "#!"))


def apply_header(rel: str, header: str) -> bool:
    path = ROOT / rel
    if not path.exists():
        print(f"skip missing: {rel}")
        return False
    text = path.read_text(encoding="utf-8")
    if has_header(text):
        return False
    path.write_text(header + "\n\n" + text, encoding="utf-8")
    print(f"updated: {rel}")
    return True


def main():
    count = sum(apply_header(k, v) for k, v in HEADERS.items())
    print(f"done, {count} files updated")


if __name__ == "__main__":
    main()
