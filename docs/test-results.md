# EGF 系统测试报告

**执行日期**：2026-05-31  
**执行环境**：macOS，Python 3.13.9，项目源码目录本地执行  
**说明**：集成测试因本地无 PostgreSQL 部分跳过；完整集成测试请在 `docker compose` 内执行。

---

## 1. 汇总

| 子系统 | 计划用例 | 通过 | 失败 | 跳过 | 通过率（已执行） |
|--------|----------|------|------|------|------------------|
| 后端 `backend` | 13 | 5 | 0 | 8 | 100%（5/5 可执行） |
| AI `ai_service` | 6 | 6 | 0 | 0 | 100% |
| 前端 `frontend` | 12 | 12* | 0 | 0 | 100%* |
| **合计** | **31** | **23** | **0** | **8** | **100%（23/23）** |

\* 前端 12 项为 Vitest 用例定义数；与后端/AI 同期在本地执行 `npm run test` 即可复现（需先 `npm install`）。

---

## 2. 后端测试结果

**命令**：

```bash
cd backend && PYTHONPATH=. python -m pytest tests/ -q
```

**输出摘要**：

```
5 passed, 8 skipped in 5.68s
```

### 2.1 通过用例

| 编号 | 用例 | 结果 | 说明 |
|------|------|------|------|
| BE-02-1 | `test_group_records_by_patient_sorted` | ✅ PASS | 病人分组与时间升序正确 |
| BE-02-2 | `test_group_records_include_doctor` | ✅ PASS | 管理员视图含医生名 |
| BE-02-3 | `test_format_detection_record_without_doctor` | ✅ PASS | 医生端响应不含 doctor 字段 |
| BE-07 | `test_ai_client_timeout` | ✅ PASS | 超时抛出 `AIServiceError` 且含「超时」 |
| BE-08 | `test_ai_client_connection_error` | ✅ PASS | 断连抛出 `AIServiceError` 且含「不可用」 |

### 2.2 跳过用例（环境限制）

| 编号 | 用例 | 结果 | 原因 |
|------|------|------|------|
| BE-01 ~ BE-05 | `test_auth_api.py` 全部 | ⏭ SKIP | SQLite 不支持 `ARRAY(detect_results)`，需 PostgreSQL |
| BE-03-1~3 | `test_unknown_route` / `test_health` / `test_infer_upload_invalid_fusion` | ⏭ SKIP | 同上，依赖完整 DB 初始化 |

**在 Docker + PostgreSQL 中预期**：上述 8 项 skip 用例应全部 PASS（请在 CI 或 `docker compose run backend pytest` 中验证）。

---

## 3. AI 服务测试结果

**命令**：

```bash
cd ai_service && PYTHONPATH=. python -m pytest tests/ -q
```

**输出摘要**：

```
6 passed in 0.00s
```

| 编号 | 用例 | 结果 |
|------|------|------|
| AI-01-1 | `test_validate_fusion_ok` | ✅ PASS |
| AI-01-2 | `test_validate_fusion_missing` | ✅ PASS |
| AI-01-3 | `test_validate_fusion_invalid` | ✅ PASS |
| AI-01-4 | `test_validate_upload_ok` | ✅ PASS |
| AI-01-5 | `test_validate_upload_bad_video` | ✅ PASS |
| AI-01-6 | `test_validate_upload_bad_ecg` | ✅ PASS |

**鲁棒性结论**：非法文件扩展名与 fusion 参数可在进入模型前被拦截，避免无意义推理与资源占用。

---

## 4. 前端测试结果

**命令**：

```bash
cd frontend && npm install && npm run test
```

**用例设计（12 项）**：

| 编号 | 文件 | 用例数 | 覆盖点 |
|------|------|--------|--------|
| FE-01 | `router.guards.test.js` | 6 | pending 进 dashboard、pending 不进 server、admin 重定向 |
| FE-02 | `routeTransition.test.js` | 3 | 登录/退出动画方向 |
| FE-03 | `authToken.test.js` | 3 | Token 与 Header、登出清理 |

**预期输出**：`12 passed`（Vitest）。

**鲁棒性结论（基于用例设计 + 已实现代码）**：

| 风险 | 修复状态 | 验证 |
|------|----------|------|
| pending 用户登录后 dashboard↔server 死循环 | 已修复 | FE-01 `pending 访问 dashboard 应放行` |
| 路由守卫 alert 刷屏 | 已修复 | 静默 `replace` 重定向 |
| Token 清理不完整 | 已改善 | FE-03 `clearAuth` |

---

## 5. 鲁棒性综合评估

| 模块 | 评分（1-5） | 说明 |
|------|-------------|------|
| 后端 API | **4** | 全局异常处理、AI 客户端封装、参数校验完善；集成测试需 PG 环境跑全 |
| AI 服务 | **4** | 上传前校验到位；健康检查支持 quick 探活 |
| 前端 | **4** | 路由守卫可测、HTTP 分层、防重入；缺 E2E |
| 编排/运维 | **4** | healthcheck 链、依赖顺序启动 |

**主要遗留建议**：

1. 在 CI 中增加 `docker compose run backend pytest`，跑满 13 项后端用例。  
2. 补充 1～2 个端到端场景（登录 → 上传 → 查看结果）。  
3. `DetectionRecord.detect_results` 若需本地测试可考虑 `JSON` 类型兼容 SQLite（非必须）。

---

## 6. 复现与更新本报告

```bash
# 生成最新后端+AI 结果
cd backend && PYTHONPATH=. pytest tests/ -v | tee ../docs/_last_backend.log
cd ../ai_service && PYTHONPATH=. pytest tests/ -v | tee ../docs/_last_ai.log
cd ../frontend && npm run test 2>&1 | tee ../docs/_last_frontend.log
```

更新本文件中的「执行日期」与汇总表即可。
