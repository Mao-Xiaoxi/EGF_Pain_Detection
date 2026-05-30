# 系统架构说明

## 总体架构

```mermaid
flowchart LR
  subgraph client_layer [用户层]
    Browser[浏览器 Vue3]
  end

  subgraph app_layer [应用层]
    Backend[backend Flask]
    AI[ai_service Flask]
  end

  subgraph data_layer [数据层]
    PG[(PostgreSQL)]
    Weights[模型权重 .pth]
  end

  Browser -->|REST /api| Backend
  Browser -->|Vite 代理 /ai| AI
  Backend -->|infer-upload| AI
  Backend --> PG
  AI --> Weights
```

系统采用 **前后端分离 + 独立 AI 推理服务** 的三容器应用架构（另含 PostgreSQL），通过 Docker Compose 编排，开发环境支持代码热重载。

## 目录与职责

### `frontend/` — 表现层

- **views/**：`LoginView`（登录注册）、`ClientView`（医生工作台）、`ServerView`（管理员后台）
- **api/**：按领域拆分的 axios 封装（`auth.js`、`admin.js`、`client.js`）
- **stores/**：Pinia 用户状态
- **router/**：基于 `role` 的路由守卫（`admin` → `/server`，`client` → `/dashboard`）

扩展新页面：新增 `views/*.vue` → 在 `router/index.js` 注册 → 在 `api/` 增加请求封装。

### `backend/` — 业务与数据层

| 路径 | 职责 |
|------|------|
| `app/api/` | HTTP 路由，参数校验与 JSON 响应 |
| `app/services/` | 可复用业务逻辑（如检测记录聚合） |
| `app/models/` | SQLAlchemy 模型（`User`、`DetectionRecord`） |
| `app/core/auth_jwt.py` | JWT 鉴权装饰器（统一入口） |
| `app/extensions.py` | Flask 扩展单例（JWT、SocketIO） |
| `config/config.py` | 环境变量配置 |

**角色模型**

- `admin`：院方管理端，全局用户与病例管理
- `client`：医生端，管理本人名下病人与检测
- `pending`：新注册用户，待管理员分配角色

扩展新 API：新建 `*_routes.py` Blueprint → 在 `app/__init__.py` 注册 → 复杂逻辑放入 `services/`。

### `ai_service/` — 推理层

- `app/core/EGF_model/`：多模态疼痛识别（ECG + GSR + 面部视频）
  - `models/`：网络结构与 `PainPredictor` 封装
  - `utils/`：CSV / 视频读取、人脸裁剪
  - `pt/`：模型权重（需自行放置，已 gitignore）

扩展新模型：在 `app/core/` 下新建目录（如 `NewModel/`），实现 `predictor` 并在 `ai_routes.py` 注册路由。

## 关键调用链（疼痛检测）

1. 医生在 `ClientView` 上传 video / ecg / gsr 文件
2. `POST /api/client/detection/infer-upload`（backend，需登录）
3. backend 转发至 `http://ai_service:5001/ai/infer-upload`
4. ai_service 返回 `pain_level`、`prob`、`details`
5. backend 写入 `DetectionRecord` 并返回前端

## Python 包约定

各服务根目录通过 `PYTHONPATH=/app` 将 `app/`、`config/` 作为顶级包。`__init__.py` 用于标识 Python 包；应用入口为各服务的 `run.py` → `create_app()`。

## 配置与环境变量

复制项目根目录 `.env.example` 为 `.env`，确保数据库相关变量与 `docker-compose.yml` 一致。详见根目录 [README.md](../README.md)。

## 鲁棒性设计要点

| 层级 | 机制 |
|------|------|
| 后端 | 全局异常处理、DB session 自动回收、AI 调用超时/断连封装、`GET /api/health` 依赖探活 |
| AI 服务 | 上传格式校验、`/ai/health?quick=1` 轻量探活、统一 500 错误响应 |
| 前端 | 路由静默重定向（无 alert 死循环）、双 axios 实例（普通/长超时上传）、请求防重入、统一 Token |
| 编排 | `ai_service` → `backend` → `frontend` 按 healthcheck 顺序启动 |

**健康检查**

- Backend: `GET http://localhost:9999/api/health`
- AI: `GET http://localhost:5001/ai/health?quick=1`
