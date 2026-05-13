import { createRouter, createWebHistory } from 'vue-router'

// 页面
import Login from '@/views/LoginView.vue'
import Home from '@/views/Home.vue'
import ClientView from '@/views/ClientView.vue'
import ServerView from '@/views/ServerView.vue'

const routes = [
  {
    path: '/',
    name: 'Home',
    component: Home,
    redirect: '/login' 
  },
  {
    path:'/login',
    name:'Login',
    component:Login
  },
  {
    path: '/dashboard',
    name: 'ClientView',
    component: ClientView,
    meta: { requiresAuth: true }
  },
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
  const isLogin = localStorage.getItem('access_token') // 登录标记

  // 需要登录才能进的页面
  if (to.meta.requiresAuth) {
    if (isLogin) {
      next() // 已登录 → 放行
    } else {
      alert('登录已过期或未登录，请先登录')
      next('/') // 未登录 → 跳登录
    }
  } else {
    next() // 不需要登录的页面直接进
  }
})

export default router