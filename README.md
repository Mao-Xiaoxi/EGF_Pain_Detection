# EGF 多模态疼痛评估系统

基于 **心电（ECG）**、**皮电（GSR）** 与 **面部视频** 的深度学习疼痛识别平台，提供医生工作台与院方管理后台。项目使用 **Vue 3 + Flask + PyTorch**，通过 **Docker Compose** 进行开发与部署。

## 技术栈

| 层级 | 技术 |
|------|------|
| 前端 | Vue 3、Vite、Pinia、Vue Router |
| 后端 | Flask、SQLAlchemy、PostgreSQL、Flask-JWT-Extended、Flask-SocketIO |
| AI 服务 | Flask、PyTorch |
| 运维 | Docker、Docker Compose |

## 快速开始

### 1. 环境要求

- [Docker Desktop](https://www.docker.com/products/docker-desktop/)（Windows / macOS）或 Docker Engine（Linux）

### 2. 配置环境变量

```bash
cp .env.example .env
# 按需修改数据库账号、JWT 密钥等
```

`POSTGRES_*` 必须与 `docker-compose.yml` 中 `db` 服务一致。

### 3. 放置模型权重

将 `.pth` 文件放入：

```text
ai_service/app/core/EGF_model/pt/
├── ecg_model_best.pth
├── gsr_model_best.pth
└── facial_video_encoder.pth
```

权重文件不纳入 Git，请向项目负责人获取。

### 4. 启动服务

```bash
docker compose build
docker compose up -d    # 后台运行
# docker compose up     # 前台查看日志
```

### 5. 访问

| 服务 | 地址 |
|------|------|
| 前端 | http://localhost:5173 |
| 后端 API | http://localhost:9999 |
| AI 服务 | http://localhost:5001 |

默认管理员（可在 `.env` 中修改）：`admin` / `123456`

## 项目结构

```text
ECG_Pain_Detection/
├── backend/                 # 业务 API、用户与检测记录
│   ├── app/
│   │   ├── api/             # 路由：auth / admin / client
│   │   ├── core/            # JWT 鉴权
│   │   ├── services/        # 可复用业务逻辑
│   │   ├── models/          # SQLAlchemy 模型
│   │   ├── db/              # 数据库扩展
│   │   └── extensions.py    # JWT、SocketIO 单例
│   ├── config/
│   └── run.py
├── frontend/                # Vue 3 单页应用
│   └── src/
│       ├── views/           # Login / Client / Server
│       ├── api/             # axios 封装
│       └── router/
├── ai_service/              # 多模态推理服务
│   └── app/core/EGF_model/  # 模型与工具
├── docs/                    # 文档（见 docs/README.md）
├── docker-compose.yml
├── .env.example
└── README.md
```

## 开发说明

### 热重载

- `backend/`、`ai_service/`：修改 Python 代码后 Flask 自动重启
- `frontend/`：Vite HMR

### 运行测试

```bash
# AI 服务参数、文件读取等单元测试
cd ai_service && PYTHONPATH=. python -m pytest tests/ -q

# 后端测试；本地无 PostgreSQL 时，依赖数据库的集成测试会自动跳过
cd backend && PYTHONPATH=. python -m pytest tests/ -q

# 前端路由守卫、Token 工具和页面过渡测试
cd frontend && npm run test
```

完整回归建议使用 Docker/PostgreSQL 环境：

```bash
./scripts/run-tests.sh
```

### 依赖更新后重建

```bash
docker compose up -d --build --remove-orphans
```

### 停止并清理数据卷

```bash
docker compose down -v
```

## 文档

| 文档 | 内容 |
|------|------|
| [docs/README.md](docs/README.md) | 文档索引 |
| [docs/architecture.md](docs/architecture.md) | 架构与扩展指引 |
| [docs/api.md](docs/api.md) | REST API 说明 |
| [docs/需求文档.md](docs/需求文档.md) | 需求与数据模型 |
| [docs/项目管理.md](docs/项目管理.md) | 功能进度 |

## 扩展新模块（简要）

1. **后端 API**：新增 `app/api/*_routes.py` → `create_app()` 注册 Blueprint → 复杂逻辑放入 `app/services/`
2. **请求校验**：后端通用校验放入 `backend/app/utils/validators.py`，AI 上传/路径校验放入 `ai_service/app/utils/validators.py`
3. **AI 模型**：在 `ai_service/app/core/` 下新建模型目录 → 在 `ai_routes.py` 增加路由
4. **前端页面**：新增 `views/*.vue` → `router/index.js` → `src/api/*.js`
5. 更新 `docs/api.md` 与 `docs/architecture.md`

## 编码规范

- Python：PEP 8
- 路由层只做参数读取、权限校验和响应封装；复用逻辑放入 `services/` 或 `utils/`
- 新增接口必须同步更新 [docs/api.md](docs/api.md)，新增边界行为必须补充测试
- Vue：组件按 views / components / api 分层
- Git 提交：建议遵循 Conventional Commits
