/** 认证相关 API：登录、注册、刷新、登出。 */

import api from '@/utils/http'

/** 用户登录 */
export function login(data) {
  return api({
    url: '/auth/login',
    method: 'post',
    data,
  })
}

/** 用户注册 */
export function register(data) {
  return api({
    url: '/auth/register',
    method: 'post',
    data,
  })
}

/** 刷新访问令牌（请求头需携带 refresh_token） */
export function refreshToken() {
  return api({
    url: '/auth/refresh',
    method: 'post',
  })
}

/** 登出 */
export function logout() {
  return api({
    url: '/auth/logout',
    method: 'post',
  })
}

/** 查询当前用户权限 */
export function checkPermission() {
  return api({
    url: '/auth/check-permission',
    method: 'get',
  })
}
