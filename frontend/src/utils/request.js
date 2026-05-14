// frontend/src/utils/request.js
import axios from 'axios'

// 创建Axios实例
const request = axios.create({
  baseURL: '/api',  // 使用环境变量，开发环境指向backend服务 
  timeout: 10000,   // 请求超时时间
  headers: {
    'Content-Type': 'application/json'  // 默认JSON格式传参
  }
})

// 请求拦截器（后续可加token鉴权）
request.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token')
    if (token) {
      config.headers['Authorization'] = 'Bearer ' + token
    }
    return config
  },
  (error) => Promise.reject(error)
)

// 响应拦截器（兼容Flask旧格式和FastAPI新格式）
request.interceptors.response.use(
  (response) => {
    const res = response.data
    if (res && typeof res === 'object' && 'code' in res) {
      if (res.code !== 200) {
        alert(`接口错误：${res.msg || '请求失败'}`)
        return Promise.reject(res)
      }
      return res
    }
    return res
  },
  (error) => {
    // 处理 401 错误（Token 失效）
    if (error.response && error.response.status === 401) {
      alert('登录已过期，请重新登录')
      localStorage.removeItem('access_token')
      window.location.href = '/login' // 强制跳回登录页
    } else {
      alert(`请求失败：${error.message}`)
    }
    return Promise.reject(error)
  }
)

export default request