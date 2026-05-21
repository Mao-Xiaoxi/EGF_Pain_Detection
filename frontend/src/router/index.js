import { createRouter, createWebHistory } from 'vue-router'

// 基础页面
import Login from '@/views/LoginView.vue'
import Home from '@/views/Home.vue'

// 客户端布局和子页面
import ClientLayout from '@/views/client/ClientLayout.vue'
import ClientDashboard from '@/views/client/ClientDashboard.vue'
import ClientPatients from '@/views/client/ClientPatients.vue'
import ClientDetection from '@/views/client/ClientDetection.vue'

// 管理端布局和子页面
import ServerLayout from '@/views/server/ServerLayout.vue'
import ServerDashboard from '@/views/server/ServerDashboard.vue'
import ServerPatients from '@/views/server/ServerPatients.vue'
import ServerUsers from '@/views/server/ServerUsers.vue'

// 路由定义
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

  // ==================== 客户端路由（client端）====================
  {
    path: '/client',
    name: 'Client',
    component: ClientLayout,
    meta: { requiresAuth: true, role: 'client' },
    children: [
      {
        path: '',
        redirect: 'dashboard'
      },
      {
        path: 'dashboard',
        name: 'ClientDashboard',
        component: ClientDashboard,
        meta: { title: '工作台', keepAlive: true }
      },
      {
        path: 'patients',
        name: 'ClientPatients',
        component: ClientPatients,
        meta: { title: '病人管理', keepAlive: true }
      },
      {
        path: 'detection',
        name: 'ClientDetection',
        component: ClientDetection,
        meta: { title: '发起检测', keepAlive: true }
      }
    ]
  },

  // ==================== 管理端路由（ms端）====================
  {
    path: '/server',
    name: 'Server',
    component: ServerLayout,
    meta: { requiresAuth: true, role: 'admin' },
    children: [
      {
        path: '',
        redirect: 'dashboard'
      },
      {
        path: 'dashboard',
        name: 'ServerDashboard',
        component: ServerDashboard,
        meta: { title: '工作台', keepAlive: true }
      },
      {
        path: 'patients',
        name: 'ServerPatients',
        component: ServerPatients,
        meta: { title: '病人管理', keepAlive: true }
      },
      {
        path: 'users',
        name: 'ServerUsers',
        component: ServerUsers,
        meta: { title: '用户管理', keepAlive: true }
      }
    ]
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
      next('/login')
      return
    }

    // pending 角色统一跳转首页，让用户看到"账号权限分配中"的提示
    if (role === 'pending') {
      alert('账号待分配权限，请等待管理员审核')
      next('/')
      return
    }

    // 检查角色权限
    const requiredRole = to.meta.role
    if (requiredRole) {
      if (role !== requiredRole) {
        // 权限不足时跳转到对应角色的首页
        if (role === 'admin') {
          alert('管理员无法访问普通用户端界面')
          next('/server/dashboard')
        } else {
          alert('权限不足！普通账号无法访问管理后台')
          next('/client/dashboard')
        }
        return
      }
    }

    next()
  } else {
    next()
  }
})

export default router