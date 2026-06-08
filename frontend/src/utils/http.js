/** Axios 封装：普通 API 与长超时上传 API。 */

import axios from 'axios'
import { clearAuth, getAuthHeaders, redirectToLogin } from './authToken'

/** 常规 JSON API */
export const api = axios.create({
  baseURL: '/api',
  timeout: 15000,
  headers: { 'Content-Type': 'application/json' },
})

/** 上传 / 推理等长耗时请求 */
export const uploadApi = axios.create({
  baseURL: '/api',
  timeout: 180000,
})

function attachInterceptors(instance) {
  instance.interceptors.request.use((config) => {
    const headers = getAuthHeaders(config.headers)
    config.headers = headers
    return config
  })

  instance.interceptors.response.use(
    (response) => {
      const res = response.data
      if (res && typeof res === 'object' && 'code' in res && res.code !== 200) {
        return Promise.reject(res)
      }
      return res
    },
    (error) => {
      if (error.response?.status === 401) {
        clearAuth()
        redirectToLogin()
      }
      return Promise.reject(error)
    }
  )
}

attachInterceptors(api)
attachInterceptors(uploadApi)

export default api
