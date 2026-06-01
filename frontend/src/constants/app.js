export const APP_ROLES = {
  ADMIN: 'admin',
  CLIENT: 'client',
  PENDING: 'pending'
}

export const STORAGE_KEYS = {
  ACCESS_TOKEN: 'access_token',
  REFRESH_TOKEN: 'refresh_token',
  ROLE: 'role',
  USERNAME: 'username'
}

export const CLIENT_MENU_ITEMS = [
  { id: 'dashboard', name: '工作台', icon: 'fa-th-large', path: '/client/dashboard' },
  { id: 'patients', name: '病人管理', icon: 'fa-user-md', path: '/client/patients' },
  { id: 'detection', name: '发起检测', icon: 'fa-heartbeat', path: '/client/detection' }
]

export const SERVER_MENU_ITEMS = [
  { id: 'dashboard', name: '工作台', icon: 'fa-dashboard', path: '/server/dashboard' },
  { id: 'patients', name: '病人管理', icon: 'fa-user-md', path: '/server/patients' },
  { id: 'users', name: '用户管理', icon: 'fa-users', path: '/server/users' }
]

