// frontend/src/api/index.js
import request from '@/utils/request'

// 健康检查接口
export function getHealth() {
  return request({
    url: '/health',
    method: 'get'
  })
}

// 姿态检测接口（如果需要REST API）
export function detectPose(imageData) {
  return request({
    url: '/detect/pose',
    method: 'post',
    data: {
      image: imageData
    }
  })
}

// WebSocket工具函数
export function setupWebSocket() {
  const socket = new WebSocket('ws://localhost:5000')
  
  socket.onopen = () => {
    console.log('WebSocket连接已建立')
  }
  
  socket.onmessage = (event) => {
    console.log('收到WebSocket消息:', event.data)
    return JSON.parse(event.data)
  }
  
  socket.onerror = (error) => {
    console.error('WebSocket错误:', error)
  }
  
  socket.onclose = () => {
    console.log('WebSocket连接已关闭')
  }
  
  return socket
}
