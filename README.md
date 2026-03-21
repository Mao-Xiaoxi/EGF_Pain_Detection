# 多模态疼痛识别系统



## 项目简介

这是一个多模态疼痛识别系统，使用Vue3前端和Python Flask后端。



## 技术栈

- 前端：Vue3

- 后端：Python Flask

- 深度学习：
  - YOLO

- 项目管理：GitHub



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
├── models/                         # YOLO 模型文件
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

### 前端文件结构

```bash
frontend/
├── public/                     # 公共静态资源（不会被 webpack 处理）
│   ├── favicon.ico
│   └── index.html              # 主 HTML 文件
├── src/
│   ├── api/                     # API 接口层（统一管理所有后端请求）
│   │   ├── modules/             # 按业务模块拆分的 API
│   │   │   ├── user.js
│   │   │   └── product.js
│   │   └── request.js           # 封装的 axios 实例及拦截器
│   ├── assets/                   # 静态资源（会被 webpack 处理）
│   │   ├── images/
│   │   ├── styles/               # 全局样式（variables, mixins）
│   │   │   └── main.scss
│   │   └── fonts/
│   ├── components/                # 公共组件（通用、可复用）
│   │   ├── common/                # 基础通用组件（Button, Input 等）
│   │   └── business/              # 业务相关复用组件
│   ├── composables/                # Vue3 组合式函数（共享逻辑）
│   │   ├── useAuth.js
│   │   ├── usePagination.js
│   │   └── useTheme.js
│   ├── layouts/                    # 布局组件（如默认布局、无侧边栏布局）
│   │   ├── DefaultLayout.vue
│   │   └── BlankLayout.vue
│   ├── plugins/                     # 插件（如第三方库注册）
│   │   ├── vant.js
│   │   └── index.js
│   ├── router/                      # 路由配置
│   │   ├── modules/                 # 按模块拆分的路由
│   │   │   ├── user.js
│   │   │   └── product.js
│   │   └── index.js                 # 路由主入口
│   ├── store/                        # 状态管理（Pinia 或 Vuex）
│   │   ├── modules/                  # 按模块拆分的 store
│   │   │   ├── user.js
│   │   │   └── cart.js
│   │   └── index.js                  # store 主入口
│   ├── styles/                        # 全局样式（另一种组织方式，也可以合并到 assets/styles）
│   │   ├── variables.scss
│   │   └── global.scss
│   ├── utils/                          # 工具函数
│   │   ├── format.js
│   │   ├── validate.js
│   │   └── index.js
│   ├── views/                           # 页面视图组件（按模块划分）
│   │   ├── user/
│   │   │   ├── UserList.vue
│   │   │   └── UserDetail.vue
│   │   └── product/
│   │       ├── ProductList.vue
│   │       └── ProductDetail.vue
│   ├── App.vue                           # 根组件
│   └── main.js                            # 应用入口
├── tests/                                  # 测试目录
│   ├── unit/                               # 单元测试
│   │   ├── components/
│   │   └── composables/
│   ├── e2e/                                # 端到端测试
│   └── setup.js                            # 测试配置
├── .env.development                         # 环境变量（开发）
├── .env.production                           # 环境变量（生产）
├── .eslintrc.js                              # ESLint 配置
├── .prettierrc.js                             # Prettier 配置
├── index.html                                 # 如果使用 Vite，有时放在根目录
├── package.json
├── README.md
├── vite.config.js                             # Vite 配置文件（或 vue.config.js）
└── ...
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


## 基础文件组件学习说明

- __init__.py 文件：python包的入口，让目录成为一个可以导入的入口，对外暴露一个统一的接口，执行包的初始化。

