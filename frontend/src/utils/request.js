// frontend/src/utils/request.js
import axios from 'axios'

// 创建Axios实例
const request = axios.create({
  baseURL: '/api',  // 配合Vite代理，指向Flask的/api前缀
  timeout: 10000,   // 请求超时时间
  headers: {
    'Content-Type': 'application/json'  // 默认JSON格式传参
  }
})

// 请求拦截器（后续可加token鉴权）
request.interceptors.request.use(
  (config) => {
    // 示例：登录后添加token到请求头（暂注释，后续可用）
    // const token = localStorage.getItem('flask_token')
    // if (token) config.headers.Authorization = `Bearer ${token}`
    return config
  },
  (error) => Promise.reject(error)
)

// 响应拦截器（统一处理Flask返回的JSON格式）
request.interceptors.response.use(
  (response) => {
    const res = response.data
    // 约定：Flask返回code=200为成功，否则抛错
    if (res.code !== 200) {
      alert(`接口错误：${res.msg || '请求失败'}`)
      return Promise.reject(res)
    }
    return res
  },
  (error) => {
    alert(`网络错误：${error.message || '无法连接后端'}`)
    return Promise.reject(error)
  }
)

export default request