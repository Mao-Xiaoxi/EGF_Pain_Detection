# Docker Compose 开发环境使用指南

## 快速开始

### 1. 环境准备
确保系统已安装：
- Docker Desktop (Windows/Mac) 或 Docker Engine (Linux)
- Docker Compose

### 2. 启动开发环境
```bash
# 复制环境配置文件
cp .env.example .env

# 启动所有服务（后台运行）
docker-compose up -d

# 或者前台运行（查看实时日志）
docker-compose up
```

### 3. 访问服务
- **前端**: http://localhost:5173
- **后端API**: http://localhost:5000

## 开发工作流

### 代码热重载
- **后端**: 修改 `backend/` 目录下的文件会自动重启Flask服务
- **前端**: 修改 `frontend/` 目录下的文件会触发Vite热重载

### 查看日志
```bash
# 查看所有服务日志
docker-compose logs -f

# 查看特定服务日志
docker-compose logs -f backend
docker-compose logs -f frontend
```

### 进入容器调试
```bash
# 进入后端容器
docker-compose exec backend bash

# 进入前端容器
docker-compose exec frontend sh
```

### 重新构建镜像
```bash
# 完全重新构建
docker-compose build --no-cache

# 只重建特定服务
docker-compose build backend
docker-compose build frontend
```

## 常用命令

```bash
# 停止服务
docker-compose down

# 停止并删除容器
docker-compose down -v

# 重启服务
docker-compose restart

# 查看服务状态
docker-compose ps

# 查看服务资源使用
docker-compose top
```

## 故障排除

### 端口冲突
如果端口被占用，可以修改 `docker-compose.yml` 中的端口映射：
```yaml
ports:
  - "5001:5000"  # 后端改为5001端口
  - "5174:5173"  # 前端改为5174端口
```

### 文件权限问题
如果遇到文件权限问题，可以：
```bash
# 在容器内修改文件权限
docker-compose exec backend chmod -R 755 /app
```

### 依赖安装问题
如果前端依赖安装失败：
```bash
# 进入前端容器重新安装
docker-compose exec frontend npm install
```

## 开发建议

### 后端开发
- 修改 `backend/` 目录下的Python文件会自动重启
- 数据库变更需要重启服务：`docker-compose restart backend`

### 前端开发
- Vite的热重载非常快，修改Vue组件会立即生效
- 如果需要安装新依赖，建议重建镜像：`docker-compose build frontend`

### 调试技巧
- 使用 `docker-compose logs -f` 实时查看错误信息
- 后端可以使用Flask的调试模式进行断点调试
- 前端可以使用浏览器开发者工具进行调试

## 环境配置

### 自定义环境变量
编辑 `.env` 文件：
```env
# 修改API地址（如果前端端口改变）
VITE_API_BASE_URL=http://localhost:5001/api

# 修改数据库配置
DATABASE_URL=sqlite:///dev.db
```

### 添加新服务
在 `docker-compose.yml` 中添加新服务，例如数据库：
```yaml
services:
  db:
    image: postgres:13
    environment:
      POSTGRES_DB: ecg_dev
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: password
    volumes:
      - postgres_data:/var/lib/postgresql/data
    networks:
      - ecg-network
```

## 性能优化

### 构建缓存
- 修改 `package.json` 或 `requirements.txt` 时会触发重新构建
- 建议将不常变动的文件放在Dockerfile的前面

### 资源限制
可以在 `docker-compose.yml` 中设置资源限制：
```yaml
services:
  backend:
    deploy:
      resources:
        limits:
          memory: 1G
          cpus: '0.5'
```