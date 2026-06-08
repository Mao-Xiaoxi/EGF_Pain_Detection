# 项目文档索引

本目录存放 EGF 多模态疼痛评估系统的说明文档，便于查阅现有功能与后续扩展。

| 文档 | 说明 |
|------|------|
| [需求文档.md](./需求文档.md) | 角色划分、数据模型与功能范围 |
| [api.md](./api.md) | 后端 / AI / 医生端 / 管理员端 REST API 契约 |
| [architecture.md](./architecture.md) | 系统架构、模块职责与扩展指引 |
| [项目管理.md](./项目管理.md) | 功能清单与迭代进度 |
| [test-plan.md](./test-plan.md) | 测试计划与鲁棒性检查表 |
| [test-results.md](./test-results.md) | 测试执行结果与评估报告 |

## 服务端口（Docker 开发环境）

| 服务 | 容器内端口 | 宿主机映射 |
|------|-----------|-----------|
| frontend | 5173 | http://localhost:5173 |
| backend | 5000 | http://localhost:9999 |
| ai_service | 5001 | http://localhost:5001 |
| PostgreSQL | 5432 | `${POSTGRES_PORT}`（默认 5432） |

## 新增模块建议流程

1. 在对应服务下新增 Blueprint / Vue 视图，并在 `create_app` 或 `router` 中注册。
2. 业务逻辑优先放在 `backend/app/services/` 或 `ai_service/app/core/<ModelName>/`，路由层只做参数校验与响应封装。
3. 参数清洗和枚举校验优先复用 `backend/app/utils/validators.py` 或 `ai_service/app/utils/validators.py`。
4. 在 [api.md](./api.md) 中补充接口说明，在 [architecture.md](./architecture.md) 中补充模块关系，并同步更新测试计划/结果。
