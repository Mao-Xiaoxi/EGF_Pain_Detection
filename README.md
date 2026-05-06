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


## 开发指南
- 启动环境
  ```bash
  # 在根目录构建镜像
  docker-compose build
  # 镜像构建完成后运行
  docker-compose up (-d) # 前台(后台)运行容器
  # 关闭容器并删除卷
  docker-compose down -v
  ```
- docker compose开发环境已实现热重载
  - **后端**: 修改 `backend/` 目录下的文件会自动重启Flask服务
  - **前端**: 修改 `frontend/` 目录下的文件会触发Vite热重载
  - **ai_service**:修改`ai_service/`目录下文件会自动重启Flask服务