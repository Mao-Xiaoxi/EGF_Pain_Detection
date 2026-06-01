import axios from 'axios'
import { clearAuthSession } from '@/utils/auth'
import { getAccessToken } from '@/utils/storage'

const request = axios.create({
  baseURL: '/api',
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json'
  }
})

request.interceptors.request.use(
  (config) => {
    const token = getAccessToken()
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => Promise.reject(error)
)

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
    if (error.response && error.response.status === 401) {
      alert('登录已过期，请重新登录')
      clearAuthSession()
      window.location.href = '/login'
    } else {
      alert(`请求失败：${error.message}`)
    }
    return Promise.reject(error)
  }
)

export default request

