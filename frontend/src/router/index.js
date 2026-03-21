import { createRouter, createWebHistory } from 'vue-router'
import Home from '@/views/Home.vue' // 登录首页
import ClientView from '@/views/ClientView.vue' // 患者端
import ServerView from '@/views/ServerView.vue' // 医护端（需自行创建）

const routes = [
  { path: '/', name: 'Home', component: Home }, // 默认跳登录页
  { path: '/dashboard', name: 'ClientView', component: ClientView }, // 患者端面板
  { path: '/server', name: 'ServerView', component: ServerView } // 医护端（占位）
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router