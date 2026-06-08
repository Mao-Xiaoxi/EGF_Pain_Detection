# EGF 系统测试计划

**文档版本**：1.0  
**测试类型**：单元测试、接口集成测试（需 PostgreSQL）、前端逻辑测试  
**关联脚本**：`scripts/run-tests.sh`

---

## 1. 测试目标

| 维度 | 目标 |
|------|------|
| 功能正确性 | 认证、病人聚合、AI 参数校验等核心逻辑符合需求 |
| 鲁棒性 | 异常输入、AI 不可用、路由权限边界、无 Token 访问等可预期失败 |
| 可回归性 | 通过自动化测试防止路由死循环、pending 用户无法登录等问题复现 |

---

## 2. 测试范围

### 2.1 后端（`backend/tests/`）

| 编号 | 模块 | 文件 | 类型 | 说明 |
|------|------|------|------|------|
| BE-01 | 认证 API | `test_auth_api.py` | 集成 | 登录参数校验、注册登录流、pending 用户访问 `/api/client/patients` |
| BE-02 | 检测服务 | `test_detection_service.py` | 单元 | 病人记录分组排序、医生字段、格式化输出 |
| BE-03 | 鲁棒性 | `test_robustness.py` | 混合 | 404、健康检查 Mock、非法 fusion_method、AI 超时/断连、AI 非 JSON/缺字段 |
| BE-04 | 参数校验 | `test_validators.py` | 单元 | 文本清洗、角色枚举、病人标识长度、融合方法 |

### 2.2 AI 服务（`ai_service/tests/`）

| 编号 | 模块 | 文件 | 类型 | 说明 |
|------|------|------|------|------|
| AI-01 | 上传与路径校验 | `test_validators.py` | 单元 | fusion_method、视频/CSV 扩展名、安全临时文件名、路径对象校验 |
| AI-02 | 信号读取 | `test_signal_readers.py` | 单元 | ECG/GSR 列读取、非数值过滤、缺列/空列错误 |

### 2.3 前端（`frontend/tests/`）

| 编号 | 模块 | 文件 | 类型 | 说明 |
|------|------|------|------|------|
| FE-01 | 路由守卫 | `router.guards.test.js` | 单元 | pending/client/admin 权限与重定向（防死循环） |
| FE-02 | 路由动画 | `routeTransition.test.js` | 单元 | 页面切换动画名解析 |
| FE-03 | Token 工具 | `authToken.test.js` | 单元 | Token 读写与清理 |

---

## 3. 测试环境与执行方式

### 3.1 本地快速测试（无需 Docker 数据库）

```bash
# 后端单元 + 可跳过集成项
cd backend && pip install -r requirements.txt -r requirements-dev.txt
PYTHONPATH=. pytest tests/ -v

# AI 校验
cd ai_service && PYTHONPATH=. pytest tests/ -v

# 前端
cd frontend && npm install && npm run test
```

> 说明：`DetectionRecord.detect_results` 使用 PostgreSQL `ARRAY` 类型，本地 SQLite 无法建表，**BE-01 / BE-03 中带 `client` 的集成用例会自动 skip**。

### 3.2 完整集成测试（推荐）

```bash
chmod +x scripts/run-tests.sh
./scripts/run-tests.sh
```

或在已启动的 Compose 环境中：

```bash
docker compose run --rm backend sh -c \
  "pip install -q pytest -r requirements-dev.txt && PYTHONPATH=. pytest tests/ -v"
```

---

## 4. 通过准则

| 级别 | 准则 |
|------|------|
| 单元测试 | 100% 通过 |
| 集成测试 | 在 PostgreSQL 环境下 100% 通过 |
| 鲁棒性专项 | pending 用户不得触发 dashboard↔server 重定向死循环 |
| 阻塞缺陷 | 0（导致服务不可用或浏览器卡死的缺陷） |

---

## 5. 鲁棒性评估检查表（人工/自动）

| 检查项 | 验证方式 | 用例编号 |
|--------|----------|----------|
| pending 用户可进医生端 | 路由守卫 + API | FE-01, BE-04 |
| 无 Token 访问受保护 API 返回 401 | API | BE-05 |
| 非法 fusion_method 返回 400 | API + AI | BE-06, AI-01 |
| AI 服务超时/断连/异常响应有明确错误 | 单元 Mock | BE-07, BE-08 |
| 上传文件名不参与临时路径拼接 | 单元 | AI-01 |
| ECG/GSR 缺列或空列有明确错误 | 单元 | AI-02 |
| 未知路由返回 404 JSON | API | BE-09 |
| 健康检查不依赖全量推理（quick） | 运维 | 手动 `GET /ai/health?quick=1` |
| 前端列表请求防并发重入 | 代码审查 | ClientView `fetchInFlight` |

---

## 6. 不在本次范围

- E2E UI 自动化（Playwright/Cypress）
- 模型推理精度与性能压测
- 安全渗透测试
