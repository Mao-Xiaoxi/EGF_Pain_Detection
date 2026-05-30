/** 统一读取/清理登录态，避免各页面实现不一致 */

export function getAccessToken() {
  return localStorage.getItem('access_token') || ''
}

export function getAuthHeaders(extra = {}) {
  const token = getAccessToken()
  return {
    ...extra,
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
  }
}

export function clearAuth() {
  localStorage.removeItem('access_token')
  localStorage.removeItem('role')
  localStorage.removeItem('username')
}

export function redirectToLogin() {
  if (!window.location.pathname.startsWith('/login')) {
    window.location.replace('/login')
  }
}
