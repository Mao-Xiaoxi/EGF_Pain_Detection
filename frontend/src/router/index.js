/** Vue Router 配置与登录鉴权导航守卫。 */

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

import { resolveAuthRedirect } from './guards'

router.beforeEach((to, from, next) => {
  if (!to.meta.requiresAuth) {
    return next()
  }

  const token = localStorage.getItem('access_token')
  const role = localStorage.getItem('role') || ''
  const decision = resolveAuthRedirect(to.path, token, role)

  if (decision === true) return next()
  return next(decision)
})

export default router
