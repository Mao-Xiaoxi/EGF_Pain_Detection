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
2. 在ai_service/app/core/EGF_model/models/中添加模型文件。请向负责人索取模型文件。
3. 配置默认管理员账号（可选，未设置时使用默认值admin/123456）：
  - DEFAULT_ADMIN_USERNAME：管理员用户名
  - DEFAULT_ADMIN_PASSWORD：管理员密码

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
├── backend/                       # Flask 后端服务（用户认证、数据管理）
│   ├── app/                       # 应用主目录
│   │   ├── api/                    # API 路由层（auth_routes等）
│   │   ├── core/                   # 核心模块（security等）
│   │   ├── db/                     # 数据库连接（PostgreSQL）
│   │   ├── models/                 # 数据库模型（User等）
│   │   ├── services/               # 业务服务层
│   │   └── utils/                  # 工具函数
│   ├── config/                    # 环境配置（开发/生产）
│   ├── tests/                     # 单元测试
│   ├── requirements/              # 依赖管理
│   ├── run.py                     # 应用启动入口
│   └── requirements.txt           # Python依赖
├── frontend/                     # Vue3 前端应用
│   ├── public/                    # 静态资源
│   ├── src/                       # 源码目录
│   │   ├── assets/                # 图片、样式等资源
│   │   ├── components/             # 公共组件
│   │   ├── views/                  # 页面视图（LoginView、ClientView、ServerView等）
│   │   ├── router/                 # 路由配置
│   │   ├── stores/                  # 状态管理（Pinia）
│   │   ├── api/                     # API 服务层
│   │   └── utils/                   # 前端工具函数
│   ├── tests/                     # 前端测试
│   ├── package.json
│   └── vite.config.js             # Vite 构建配置
├── ai_service/                    # AI推理服务（PyTorch疼痛识别模型）
│   ├── app/
│   │   ├── api/                    # AI服务API路由（ai_routes）
│   │   ├── core/
│   │   │   └── EGF_model/          # 疼痛识别模型核心
│   │   │       ├── models/          # PainAttnNet、FacialVideoEncoder等模型
│   │   │       └── utils/           # 视频读取、人脸裁剪等工具
│   │   └── utils/                   # 通用工具
│   ├── config/                    # 环境配置
│   ├── requirements.txt           # Python依赖
│   └── run.py                     # 服务启动入口
├── docs/                          # 项目文档（API文档、开发说明等）
├── scripts/                       # 辅助脚本（训练、预处理等）
├── tests/                         # 集成/性能测试
├── docker-compose.yml             # 容器编排
├── .env.example                   # 环境变量示例
├── .gitignore
├── .pre-commit-config.yaml        # Git 提交钩子
└── README.md                      # 项目说明
```


## 开发规范

- 遵循PEP 8 Python编码规范

- 使用ESLint + Prettier规范Vue3代码

- Git提交信息遵循Conventional Commits规范



## 各模块基本说明

- **.github/**: 存放 GitHub 工作流配置文件，如 CI/CD 自动测试、部署，以及 Issue/PR 模板。
- **backend/**: 基于 Flask 的 RESTful API 后端，负责用户认证、数据管理和业务逻辑。
  - `app/api/`: 定义接口路由，包括认证路由(auth_routes)、客户端路由(client_routes)、管理员路由(admin_routes)等。
  - `app/core/`: 核心模块，包含安全相关功能。
  - `app/db/`: PostgreSQL 数据库连接配置。
  - `app/models/`: 定义数据库模型（如 User 用户模型），使用 SQLAlchemy ORM。
  - `app/services/`: 实现业务逻辑。
  - `app/utils/`: 通用工具函数，如日志、文件操作等。
  - `config/`: 基于环境变量的配置管理，不同环境（开发、测试、生产）加载不同配置。
  - `tests/`: 使用 pytest 编写的单元测试，确保核心功能正确。
- **frontend/**: 使用 Vue3 + Vite 构建的前端界面，提供用户登录、数据上传、检测结果展示等交互功能。
  - `src/components/`: 可复用的 Vue 组件。
  - `src/views/`: 页面级组件，包括LoginView（登录）、Home（首页）、Client端视图（ClientDashboard、ClientDetection、ClientLayout、ClientPatients）、Server端视图（ServerDashboard、ServerLayout、ServerPatients、ServerUsers）等。
  - `src/router/`: Vue Router 配置，管理页面路由。
  - `src/stores/`: Pinia 状态管理，存储用户信息等全局状态。
  - `src/api/`: 封装 axios 请求，与后端 API 交互。
  - `tests/`: 包含单元测试。
- **ai_service/**: 基于 Flask + PyTorch 的 AI 推理服务，负责多模态疼痛识别。
  - `app/api/ai_routes.py`: AI 服务 API 路由，提供疼痛识别接口，包括健康检查(/ai/health)、获取模型列表(/ai/models)、推理接口(/ai/infer, /ai/infer-upload)等。
  - `app/core/EGF_model/models/`: 疼痛识别模型核心实现。
    - `PainAttnNet`: 用于 ECG 和 GSR 信号的注意力网络模型。
    - `FacialVideoEncoder`: 用于面部视频帧的编码器模型。
    - `MSCN`: 多尺度卷积网络模块。
    - `fusion_predict.py`: 多模态融合预测。
    - `config_parser.py`: 模型配置解析。
  - `app/core/EGF_model/utils/`: 工具函数，包括视频读取(video_reader)、人脸裁剪(facecrop)、CSV数据读取(csv_reader)等。
  - `run.py`: AI 服务启动入口（端口5001）。
- **data/**: 存放用于训练、验证的数据集，分为原始数据和处理后数据，通常不纳入版本控制。
- **docs/**: 项目相关文档，包括 API 文档、开发说明、项目管理文档等。
- **scripts/**: 辅助脚本，如数据预处理、模型训练、评估脚本，便于自动化操作。
- **tests/**: 存放集成测试和性能测试脚本，验证前后端协同工作及系统性能。
- **docker-compose.yml**: 定义多容器应用（frontend、backend、ai_service、db），实现一键部署。
- **.env.example**: 环境变量配置示例文件。
- **.pre-commit-config.yaml**: 配置 Git 提交前自动运行代码格式化、Lint 检查等，保证代码质量。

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
- 有依赖更新须重新构建环境
  ```bash
  # 重新构建镜像并移除旧镜像
  docker-compose up (-d) --build --remove-orphans
  ```