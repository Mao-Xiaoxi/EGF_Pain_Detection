import { STORAGE_KEYS } from '@/constants/app'

export function getAccessToken() {
  return localStorage.getItem(STORAGE_KEYS.ACCESS_TOKEN) || ''
}

export function getRefreshToken() {
  return localStorage.getItem(STORAGE_KEYS.REFRESH_TOKEN) || ''
}

export function getStoredRole() {
  return localStorage.getItem(STORAGE_KEYS.ROLE) || ''
}

export function getStoredUsername() {
  return localStorage.getItem(STORAGE_KEYS.USERNAME) || ''
}

export function setSession({ accessToken, refreshToken, role, username }) {
  if (accessToken) localStorage.setItem(STORAGE_KEYS.ACCESS_TOKEN, accessToken)
  if (refreshToken) localStorage.setItem(STORAGE_KEYS.REFRESH_TOKEN, refreshToken)
  if (role) localStorage.setItem(STORAGE_KEYS.ROLE, role)
  if (username) localStorage.setItem(STORAGE_KEYS.USERNAME, username)
}

export function clearSession() {
  Object.values(STORAGE_KEYS).forEach((key) => localStorage.removeItem(key))
}

