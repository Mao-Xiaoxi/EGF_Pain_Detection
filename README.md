# EGF System


## 项目简介

使用Vue3前端和Flask后端，以深度神经网络为核心，搭建的多模态疼痛识别系统，包括client端和ms端。



## 技术栈
- 前端：Vue3
- 后端：Flask、Postgres
- AI_service：PyTorch、Flask
- 项目管理：Git、Docker Compose

## 快速开始

### 1. 环境准备
确保系统已安装：
- Docker Desktop (Windows/Mac) 或 Docker Engine (Linux)

### 2. 配置环境
1. 复制 `.env.example` 为 `.env` 并根据需要修改
```bash
# 复制环境配置文件
cp .env.example .env
```
  - 注意POSTGRES_USER、POSTGRES_PASSWORD、POSTGRES_DB、POSTGRES_PORT要和docker-compose一致！
2. 在ai_service/app/core/xxx_model/pt中添加模型文件。请向负责人索取pth文件。

### 3. 启动开发环境
```bash
# 构建镜像
docker-compose build
# 启动所有服务（后台运行）
docker-compose up -d
# 或者前台运行（查看实时日志）
docker-compose up
```

### 4. 访问服务
访问http://localhost:5173


## 项目结构

```bash
ECG_Pain_Detection/
├── .github/                      # GitHub 配置文件（CI/CD、PR模板等）
├── backend/                       # Flask 后端服务
│   ├── app/                       # 应用主目录
│   │   ├── api/                    # API 路由层（版本控制）
│   │   ├── core/                    # YOLO 检测核心逻辑
│   │   ├── models/                  # 数据库模型
│   │   ├── services/                # 业务服务层
│   │   └── utils/                   # 工具函数
│   ├── config/                     # 环境配置（开发/生产）
│   ├── tests/                      # 单元测试
│   ├── requirements/                # 依赖管理（分环境）
│   ├── run.py                      # 应用启动入口
│   └── wsgi.py                     # WSGI 生产入口
├── frontend/                      # Vue3 前端应用
│   ├── public/                     # 静态资源
│   ├── src/                        # 源码目录
│   │   ├── assets/                  # 图片、样式等资源
│   │   ├── components/               # 公共组件
│   │   ├── views/                    # 页面视图
│   │   ├── router/                   # 路由配置
│   │   ├── store/                    # 状态管理（Pinia）
│   │   ├── services/                 # API 服务层
│   │   └── utils/                    # 前端工具函数
│   ├── tests/                       # 前端测试（单元/e2e）
│   ├── package.json
│   └── vite.config.js               # Vite 构建配置
├── data/                           # 数据集（原始/预处理）
├── docs/                           # 项目文档
├── scripts/                        # 辅助脚本（训练、预处理等）
├── tests/                          # 集成/性能测试
├── docker-compose.yml              # 容器编排
├── .gitignore
├── .pre-commit-config.yaml         # Git 提交钩子
├── pyproject.toml                  # Python 项目配置
└── README.md                       # 项目说明
```


## 开发规范

- 遵循PEP 8 Python编码规范

- 使用ESLint + Prettier规范Vue3代码

- Git提交信息遵循Conventional Commits规范



## 各模块基本说明

- **.github/**: 存放 GitHub 工作流配置文件，如 CI/CD 自动测试、部署，以及 Issue/PR 模板。
- **backend/**: 基于 Flask 的 RESTful API 后端，负责接收前端请求、调用 YOLO 模型进行疼痛识别、返回结果及数据持久化。
  - `app/api/`: 定义接口路由，按版本组织，如 `/api/v1/pain`。
  - `app/core/`: 封装 YOLO 模型加载、推理、图像预处理/后处理等核心逻辑。
  - `app/models/`: 定义数据库模型（如检测记录），使用 SQLAlchemy ORM。
  - `app/services/`: 实现业务逻辑，如调用检测核心、保存结果、文件处理等。
  - `app/utils/`: 通用工具函数，如日志、文件操作等。
  - `config/`: 基于环境变量的配置管理，不同环境（开发、测试、生产）加载不同配置。
  - `tests/`: 使用 pytest 编写的单元测试，确保核心功能正确。
  - `requirements/`: 分环境管理 Python 依赖，避免生产环境安装开发依赖。
- **frontend/**: 使用 Vue3 + Vite 构建的前端界面，提供用户上传图片/视频、展示检测结果的可视化交互。
  - `src/components/`: 可复用的 Vue 组件，如上传组件、结果展示组件。
  - `src/views/`: 页面级组件，如主页、上传页、结果页。
  - `src/router/`: Vue Router 配置，管理页面路由。
  - `src/store/`: Pinia 状态管理，存储用户信息、检测记录等全局状态。
  - `src/services/`: 封装 axios 请求，与后端 API 交互。
  - `tests/`: 包含单元测试（Vitest）和端到端测试（Cypress）。
- **models/**: 存放训练好的 YOLO 模型权重文件（.pt），可能通过 Git LFS 管理或提供下载脚本。
- **data/**: 存放用于训练、验证的数据集，分为原始数据和处理后数据，通常不纳入版本控制。
- **docs/**: 项目相关文档，包括 API 文档、架构设计、部署指南等。
- **scripts/**: 辅助脚本，如数据预处理、模型训练、评估脚本，便于自动化操作。
- **tests/**: 存放集成测试和性能测试脚本，验证前后端协同工作及系统性能。
- **docker-compose.yml**: 定义多容器应用（前端、后端、数据库），实现一键部署。
- **.pre-commit-config.yaml**: 配置 Git 提交前自动运行代码格式化（Black、Prettier）、Lint 检查等，保证代码质量。
- **pyproject.toml**: Python 项目配置文件，用于 Black、isort、mypy 等工具的统一配置。

## 开发指南
- 启动环境
  ```bash
  # 在根目录构建镜像
  docker-compose build
  # 镜像构建完成后
  docker-compose up (-d) # 前台(后台)运行容器
  # 关闭容器并删除卷
  docker-compose down -v
  ```
- docker compose开发环境已实现热重载
  - **后端**: 修改 `backend/` 目录下的文件会自动重启Flask服务
  - **前端**: 修改 `frontend/` 目录下的文件会触发Vite热重载
  - **ai_service**:修改`ai_service/`目录下文件会自动重启Flask服务