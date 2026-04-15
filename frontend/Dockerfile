# 前端Vue服务Dockerfile
FROM node:22-alpine

# 设置工作目录
WORKDIR /app

# 复制package文件
COPY package*.json ./

# 安装依赖
RUN npm install

# 复制前端源码
COPY . .

# 暴露端口
EXPOSE 5173

# 开发环境启动命令（支持热重载）
CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0"]