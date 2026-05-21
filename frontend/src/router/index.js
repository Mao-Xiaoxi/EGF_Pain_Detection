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
  const isLogin = localStorage.getItem('access_token')
  const role = localStorage.getItem('role')

  // 需要登录才能进的页面
  if (to.meta.requiresAuth) {
    if (!isLogin) {
      alert('登录已过期或未登录，请先登录')
      next('/')
    }
    // pending 角色统一跳转首页，让用户看到"账号权限分配中"的提示
    else if (role === 'pending') {
      next('/')
    }
    // 如果去管理端 /server
    else if (to.path === '/server') {
      if (role === 'admin') {
        next()
      } else {
        alert('权限不足！普通账号无法访问管理后台')
        next('/dashboard')
      }
    }
    // 如果去用户端 /dashboard
    else if (to.path === '/dashboard') {
      if (role === 'client') {
        next()
      } else {
        alert('管理员无法访问普通用户端界面')
        next('/server')
      }
    }
    // 其他情况
    else {
      next()
    }
  } else {
    next()
  }
})

export default router