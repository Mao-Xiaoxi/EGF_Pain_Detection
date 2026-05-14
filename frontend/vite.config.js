import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import path from 'path'

// https://vite.dev/config/
export default defineConfig({
  plugins: [vue()],
  // 路径别名（方便导入文件）
  resolve: {
    alias: {
      '@': path.resolve(__dirname, 'src')
    }
  },
  // 代理配置：将前端请求转发到Flask后端（避免跨域）
  server: {
    host:'0.0.0.0',
    proxy: {
      '/api': {  // 前端请求以/api开头的，转发到后端
        target: 'http://backend:5000',  // 容器内使用服务名
        changeOrigin: true,  // 开启跨域
        rewrite: (path) => path  // 不修改请求路径
      },
      '/ai': {
        target: 'http://backend:5001', // 这里确保 backend 是 Docker 中的 AI 服务容器名或后端容器名
        changeOrigin: true,
        rewrite: (path) => path
      },
      '/socket.io': {
        target: 'http://backend:5000',
        changeOrigin: true,
        ws: true
      }
    }
  }
})
