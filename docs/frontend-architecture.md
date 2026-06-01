# 前端架构说明

## 目标

本说明用于描述当前 `frontend/` 在重构后的文件结构、模块职责和开发约定，帮助后续继续扩展时保持结构清晰、复用充分、功能稳定。

## 前端分层

### 1. 页面层 `src/views/`

页面层只负责组织页面结构、协调数据请求、组合公共组件，不再承担过多通用逻辑。

- `Home.vue`
  - 提供角色入口登录
  - 展示 `pending` 账号状态
- `LoginView.vue`
  - 负责主登录/注册界面
- `views/client/`
  - `ClientLayout.vue`：客户端整体布局壳
  - `ClientDashboard.vue`：客户端工作台
  - `ClientPatients.vue`：客户端病人管理
  - `ClientDetection.vue`：客户端检测发起、文件上传、结果展示
- `views/server/`
  - `ServerLayout.vue`：管理端整体布局壳
  - `ServerDashboard.vue`：管理端工作台
  - `ServerPatients.vue`：管理端病人管理
  - `ServerUsers.vue`：管理端用户管理

### 2. 组件层 `src/components/`

组件层承载可复用 UI 结构。

- `components/common/`
  - `BaseModal.vue`：通用弹窗容器
  - `SearchToolbar.vue`：通用搜索栏
  - `ToastStack.vue`：通用消息提示
- `components/layout/`
  - `AppShell.vue`：客户端/管理端共用的侧边栏 + 顶部栏布局壳
- `components/patients/`
  - `PatientRecordsTable.vue`：客户端/管理端共用的病人记录表格与趋势图表

### 3. 接口层 `src/api/`

接口层统一封装与后端 API 的交互，页面不直接拼接大多数请求细节。

- `auth.js`：登录、注册、刷新令牌
- `client.js`：客户端病人查询、删除、检测上传
- `admin.js`：用户管理、病人管理、管理端统计相关接口
- `index.js`：当前保留的通用/历史接口工具

## 4. 基础能力层

### 路由与守卫

- `router/index.js`
  - 定义页面路由
- `router/guards.js`
  - 统一处理登录校验、角色校验、`pending` 角色拦截

### 状态管理

- `stores/user.ts`
  - 维护用户 token、角色、用户名
  - 提供初始化与退出登录能力

### 会话与存储

- `utils/storage.js`
  - 统一封装 `localStorage` 读写
- `utils/auth.js`
  - 统一封装认证状态、默认跳转、会话持久化与清理逻辑

### 请求封装

- `utils/request.js`
  - 统一 Axios 实例
  - 自动附加 token
  - 统一处理接口错误和 401 失效跳转

### 组合式能力

- `composables/useToast.js`
  - 统一消息提示状态管理
- `composables/usePolling.js`
  - 统一轮询逻辑

### 常量定义

- `constants/app.js`
  - 定义角色常量
  - 定义本地存储 key
  - 定义客户端/管理端菜单配置

## 当前目录结构

```text
frontend/src/
├── api/
├── components/
│   ├── common/
│   ├── layout/
│   └── patients/
├── composables/
├── constants/
├── router/
├── stores/
├── utils/
├── views/
│   ├── client/
│   └── server/
├── App.vue
├── main.js
└── style.css
```

## 重构后的约定

- 页面中优先调用 `src/api/` 中的接口函数，不直接散落 `axios` 请求。
- 页面中优先复用 `ToastStack`、`BaseModal`、`SearchToolbar`、`AppShell` 等公共组件。
- 会话信息统一通过 `stores/user.ts`、`utils/auth.js`、`utils/storage.js` 维护。
- 角色、菜单、本地存储 key 等共享配置统一放在 `constants/app.js`。
- 新增客户端和管理端页面时，优先接入已有布局壳 `AppShell.vue`。
- 新增病人类列表或趋势图需求时，优先扩展 `PatientRecordsTable.vue`，避免复制页面实现。

## 这次重构带来的收益

- 客户端和管理端布局统一，减少重复代码。
- 病人管理页共用同一套表格与图表逻辑，更容易维护。
- 登录状态、鉴权、轮询、Toast 等横切逻辑集中管理。
- 页面职责更清晰，后续增加新功能时更容易扩展。

## 构建验证

当前前端结构已经通过以下命令验证：

```bash
cd frontend
npm run build
```

## 后续建议

- 可继续将 `src/api/index.js` 中历史遗留逻辑进一步清理或迁移。
- 如果后续页面继续增长，可以在 `views/client/`、`views/server/` 下新增页面级子组件目录。
- 若要继续减小耦合，可为检测页中的图表解析与文件读取逻辑再拆出独立 composable。
