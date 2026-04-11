import { createRouter, createWebHistory } from 'vue-router'

// 页面
import Login from '@/views/Login.vue' // 登录页（新增）
import Home from '@/views/Home.vue'
import ClientView from '@/views/ClientView.vue'
import ServerView from '@/views/ServerView.vue'

const routes = [
  {
    path: '/',
    name: 'Home',
    component: Home
  },
  {
    path: '/dashboard',
    name: 'ClientView',
    component: ClientView,
    meta: { requiresAuth: true }
  },
  // 医护端（需要登录）
  {
    path: '/server',
    name: 'ServerView',
    component: ServerView,
    meta: { requiresAuth: true }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// ==================== 登录权限拦截（核心）====================
router.beforeEach((to, from, next) => {
  const isLogin = localStorage.getItem('token') // 登录标记

  // 需要登录才能进的页面
  if (to.meta.requiresAuth) {
    if (isLogin) {
      next() // 已登录 → 放行
    } else {
      next('/') // 未登录 → 跳登录
    }
  } else {
    next() // 不需要登录的页面直接进
  }
})

export default router