import { APP_ROLES } from '@/constants/app'
import { clearSession, getAccessToken, getStoredRole, getStoredUsername, setSession } from '@/utils/storage'

export function isAuthenticated() {
  return Boolean(getAccessToken())
}

export function getCurrentRole() {
  return getStoredRole()
}

export function isPendingRole(role = getCurrentRole()) {
  return role === APP_ROLES.PENDING
}

export function persistLoginSession(payload, usernameFallback = '') {
  setSession({
    accessToken: payload.access_token,
    refreshToken: payload.refresh_token,
    role: payload.role,
    username: usernameFallback || payload.username || getStoredUsername()
  })
}

export function clearAuthSession() {
  clearSession()
}

export function getDefaultRouteByRole(role = getCurrentRole()) {
  if (role === APP_ROLES.ADMIN) return '/server/dashboard'
  if (role === APP_ROLES.CLIENT) return '/client/dashboard'
  return '/'
}

