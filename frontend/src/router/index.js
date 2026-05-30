import { createRouter, createWebHistory } from 'vue-router'

import Login from '@/views/LoginView.vue'
import Home from '@/views/Home.vue'
import ClientView from '@/views/ClientView.vue'
import ServerView from '@/views/ServerView.vue'

const routes = [
  {
    path: '/',
    name: 'Home',
    component: Home,
    redirect: '/login',
  },
  {
    path: '/login',
    name: 'Login',
    component: Login,
    meta: { transition: 'page-fade-up' },
  },
  {
    path: '/dashboard',
    name: 'ClientView',
    component: ClientView,
    meta: { requiresAuth: true },
  },
  {
    path: '/server',
    name: 'ServerView',
    component: ServerView,
    meta: { requiresAuth: true, requiresAdmin: true },
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

/**
 * 医生端：client、pending（待分配）
 * 管理端：仅 admin
 */
function canAccessDashboard(role) {
  return role === 'client' || role === 'pending'
}

function canAccessServer(role) {
  return role === 'admin'
}

router.beforeEach((to, from, next) => {
  const token = localStorage.getItem('access_token')
  const role = localStorage.getItem('role') || ''

  if (!to.meta.requiresAuth) {
    return next()
  }

  if (!token) {
    return next({ path: '/login', replace: true })
  }

  if (to.path === '/server') {
    if (canAccessServer(role)) return next()
    if (canAccessDashboard(role)) {
      return next({ path: '/dashboard', replace: true })
    }
    return next({ path: '/login', replace: true })
  }

  if (to.path === '/dashboard') {
    if (canAccessServer(role)) {
      return next({ path: '/server', replace: true })
    }
    if (canAccessDashboard(role)) return next()
    return next({ path: '/login', replace: true })
  }

  return next()
})

export default router
