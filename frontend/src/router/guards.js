/** 路由权限判断（可单元测试） */

export function canAccessDashboard(role) {
  return role === 'client' || role === 'pending'
}

export function canAccessServer(role) {
  return role === 'admin'
}

/**
 * 解析鉴权后的导航目标（与 vue-router next() 参数一致）
 * @returns {true|string|{path:string, replace:boolean}}
 */
export function resolveAuthRedirect(toPath, token, role) {
  if (!toPath.startsWith('/dashboard') && !toPath.startsWith('/server')) {
    return true
  }

  if (!token) {
    return { path: '/login', replace: true }
  }

  if (toPath === '/server' || toPath.startsWith('/server')) {
    if (canAccessServer(role)) return true
    if (canAccessDashboard(role)) return { path: '/dashboard', replace: true }
    return { path: '/login', replace: true }
  }

  if (toPath === '/dashboard' || toPath.startsWith('/dashboard')) {
    if (canAccessServer(role)) return { path: '/server', replace: true }
    if (canAccessDashboard(role)) return true
    return { path: '/login', replace: true }
  }

  return true
}
