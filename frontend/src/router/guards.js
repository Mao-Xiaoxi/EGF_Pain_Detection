import { APP_ROLES } from '@/constants/app'
import { getDefaultRouteByRole, getCurrentRole, isAuthenticated, isPendingRole } from '@/utils/auth'

export function registerRouteGuards(router) {
  router.beforeEach((to, from, next) => {
    if (!to.meta.requiresAuth) {
      next()
      return
    }

    if (!isAuthenticated()) {
      alert('登录已过期或未登录，请先登录')
      next('/login')
      return
    }

    const role = getCurrentRole()
    if (isPendingRole(role)) {
      alert('账号待分配权限，请等待管理员审核')
      next('/')
      return
    }

    const requiredRole = to.meta.role
    if (requiredRole && role !== requiredRole) {
      if (role === APP_ROLES.ADMIN) {
        alert('管理员无法访问普通用户端界面')
      } else {
        alert('权限不足，普通账号无法访问管理后台')
      }
      next(getDefaultRouteByRole(role))
      return
    }

    next()
  })
}

