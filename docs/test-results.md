# EGF 系统测试报告

**执行日期**：2026-05-30  
**执行环境**：macOS，`./scripts/run-tests.sh`（AI 本地 + 后端 Docker + 前端 Vitest）  
**说明**：完整 31 项用例需在 Docker 内跑后端集成测试；本地仅 SQLite 时后端 8 项会跳过。

---

## 1. 汇总

| 子系统 | 计划用例 | 通过 | 失败 | 跳过 | 通过率 |
|--------|----------|------|------|------|--------|
| 后端 `backend` | 13 | 13 | 0 | 0 | 100% |
| AI `ai_service` | 6 | 6 | 0 | 0 | 100% |
| 前端 `frontend` | 12 | 12 | 0 | 0 | 100% |
| **合计** | **31** | **31** | **0** | **0** | **100%** |

**最近一次输出摘要**：

```
AI:     6 passed in 0.00s
Backend: 13 passed, 0 warnings in ~1.1s  (Docker + PostgreSQL)
Frontend: 12 passed (Vitest)
```

---

## 2. 后端测试结果

**推荐命令**（与 CI / 生产环境一致）：

```bash
./scripts/run-tests.sh
# 或仅后端：
docker compose run --rm --no-deps backend sh -c \
  "pip install -q pytest pytest-cov -r requirements-dev.txt && PYTHONPATH=. pytest tests/ -v"
```

**本地 SQLite（无 PostgreSQL）**：

```bash
cd backend && PYTHONPATH=. python -m pytest tests/ -q
# 预期：5 passed, 8 skipped
```

### 2.1 全部通过用例（Docker）

| 模块 | 用例 | 结果 |
|------|------|------|
| `test_auth_api.py` | 登录参数、未知用户、注册登录流、pending 不死循环、无 Token 访问 | ✅ ×5 |
| `test_detection_service.py` | 病人分组、含医生名、医生端格式化 | ✅ ×3 |
| `test_robustness.py` | 404、健康检查、非法 fusion、AI 超时/断连 | ✅ ×5 |

### 2.2 已修复问题

| 问题 | 处理 |
|------|------|
| JWT `InsecureKeyLengthWarning`（密钥 &lt; 32 字节） | `config.py` 对短密钥 SHA256 派生；测试 `conftest` 固定长密钥 |
| pending 用户 dashboard↔server 死循环 | 前端路由守卫（见 FE-01） |

---

## 3. AI 服务测试结果

**命令**：

```bash
cd ai_service && PYTHONPATH=. python -m pytest tests/ -q
```

| 编号 | 用例 | 结果 |
|------|------|------|
| AI-01-1 ~ AI-01-6 | fusion / 上传文件校验 | ✅ 全部 PASS |

---

## 4. 前端测试结果

**命令**：

```bash
cd frontend && npm run test
```

| 文件 | 用例数 | 覆盖点 |
|------|--------|--------|
| `router.guards.test.js` | 6 | pending 进 dashboard、不进 server、admin 重定向 |
| `routeTransition.test.js` | 3 | 登录/退出动画方向 |
| `authToken.test.js` | 3 | Token 与 Header、登出清理 |

**结果**：`12 passed`（Vitest）。

---

## 5. 鲁棒性综合评估

| 模块 | 评分（1-5） | 说明 |
|------|-------------|------|
| 后端 API | **4** | 全局异常处理、AI 客户端封装、JWT 密钥规范化 |
| AI 服务 | **4** | 上传前校验、quick 健康探活 |
| 前端 | **4** | 可测路由守卫、HTTP 分层、页面过渡动画 |
| 编排/运维 | **4** | healthcheck 链、依赖顺序启动 |

**后续建议**：

1. CI 中固定执行 `./scripts/run-tests.sh`。  
2. 补充 1～2 个 E2E（登录 → 上传 → 查看结果）。

---

## 6. 复现与更新本报告

```bash
./scripts/run-tests.sh
```

更新本文件中的「执行日期」与汇总表即可。
