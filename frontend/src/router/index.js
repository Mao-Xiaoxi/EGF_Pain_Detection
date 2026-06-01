import { createRouter, createWebHistory } from 'vue-router'
import { registerRouteGuards } from '@/router/guards'

import Login from '@/views/LoginView.vue'
import Home from '@/views/Home.vue'
import ClientLayout from '@/views/client/ClientLayout.vue'
import ClientDashboard from '@/views/client/ClientDashboard.vue'
import ClientPatients from '@/views/client/ClientPatients.vue'
import ClientDetection from '@/views/client/ClientDetection.vue'
import ServerLayout from '@/views/server/ServerLayout.vue'
import ServerDashboard from '@/views/server/ServerDashboard.vue'
import ServerPatients from '@/views/server/ServerPatients.vue'
import ServerUsers from '@/views/server/ServerUsers.vue'

const routes = [
  {
    path: '/',
    name: 'Home',
    component: Home,
    redirect: '/login'
  },
  {
    path: '/login',
    name: 'Login',
    component: Login
  },
  {
    path: '/client',
    name: 'Client',
    component: ClientLayout,
    meta: { requiresAuth: true, role: 'client' },
    children: [
      { path: '', redirect: 'dashboard' },
      { path: 'dashboard', name: 'ClientDashboard', component: ClientDashboard, meta: { title: '工作台', keepAlive: true } },
      { path: 'patients', name: 'ClientPatients', component: ClientPatients, meta: { title: '病人管理', keepAlive: true } },
      { path: 'detection', name: 'ClientDetection', component: ClientDetection, meta: { title: '发起检测', keepAlive: true } }
    ]
  },
  {
    path: '/server',
    name: 'Server',
    component: ServerLayout,
    meta: { requiresAuth: true, role: 'admin' },
    children: [
      { path: '', redirect: 'dashboard' },
      { path: 'dashboard', name: 'ServerDashboard', component: ServerDashboard, meta: { title: '工作台', keepAlive: true } },
      { path: 'patients', name: 'ServerPatients', component: ServerPatients, meta: { title: '病人管理', keepAlive: true } },
      { path: 'users', name: 'ServerUsers', component: ServerUsers, meta: { title: '用户管理', keepAlive: true } }
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

registerRouteGuards(router)

export default router

