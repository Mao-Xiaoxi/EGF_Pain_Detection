<template>
  <div class="home-container">
    <img class="logo" src="/logo.png" alt="疼痛检测系统 Logo" />
    <span class="title">疼痛检测系统</span>

    <div v-if="isPendingAccount" class="pending-notice">
      <div class="pending-card">
        <i class="fa fa-clock-o pending-icon"></i>
        <h3>账号权限分配中</h3>
        <p>您的账号目前处于待分配状态，请联系管理员为您开通权限。</p>
        <button class="btn logout-btn" @click="handleLogout">退出登录</button>
      </div>
    </div>

    <div v-else class="btn-group">
      <button class="btn primary" @click="loginAsClient">登录为患者端</button>
      <button class="btn default" @click="loginAsServer">登录为医护端</button>
    </div>
  </div>

  <ToastStack :messages="toastMessages" />
</template>

<script setup>
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { login } from '@/api/auth'
import ToastStack from '@/components/common/ToastStack.vue'
import { APP_ROLES } from '@/constants/app'
import { useToast } from '@/composables/useToast'
import { clearAuthSession, getCurrentRole, getDefaultRouteByRole, isAuthenticated, persistLoginSession } from '@/utils/auth'
import { useUserStore } from '@/stores/user'

const router = useRouter()
const userStore = useUserStore()
const { toastMessages, showToast } = useToast(2000)

const isPendingAccount = computed(() => isAuthenticated() && getCurrentRole() === APP_ROLES.PENDING)

const handleLogout = () => {
  clearAuthSession()
  userStore.logout()
  window.location.reload()
}

const promptCredentials = (usernameTitle, usernameDefault, passwordTitle, passwordDefault) => {
  const username = window.prompt(usernameTitle, usernameDefault)
  if (!username) return null

  const password = window.prompt(passwordTitle, passwordDefault)
  if (!password) return null

  return { username, password }
}

const performLogin = async (credentials) => {
  const result = await login(credentials)

  persistLoginSession(result, credentials.username)
  userStore.setUser({
    token: result.access_token,
    role: result.role,
    patientId: credentials.username,
    username: credentials.username
  })

  if (result.role === APP_ROLES.PENDING) {
    showToast({ title: result.msg || '账号待审核' })
    router.push('/')
    return
  }

  showToast({ title: '登录成功' })
  router.push(getDefaultRouteByRole(result.role))
}

const loginAsClient = async () => {
  const credentials = promptCredentials('请输入患者ID', 'patient001', '请输入密码', '123456')
  if (!credentials) return

  try {
    await performLogin(credentials)
  } catch (error) {
    showToast({ title: error?.msg || '登录失败' })
  }
}

const loginAsServer = async () => {
  const credentials = promptCredentials('医护账号', 'admin', '密码', '123456')
  if (!credentials) return

  try {
    await performLogin(credentials)
  } catch (error) {
    showToast({ title: error?.msg || '登录失败' })
  }
}
</script>

<style scoped>
.home-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100vh;
  padding: 0 20px;
  background-color: #f5f5f5;
}

.logo {
  width: 150px;
  height: 150px;
  margin-bottom: 40px;
  object-fit: contain;
}

.title {
  margin-bottom: 80px;
  font-size: 40px;
  font-weight: bold;
  color: #333;
}

.btn-group {
  width: 80%;
  max-width: 400px;
}

.btn {
  width: 100%;
  height: 60px;
  margin-bottom: 30px;
  border: none;
  border-radius: 8px;
  font-size: 18px;
  cursor: pointer;
  transition: background-color 0.2s ease;
}

.btn.primary {
  background-color: #007aff;
  color: #fff;
}

.btn.primary:hover {
  background-color: #0066cc;
}

.btn.default {
  background-color: #fff;
  color: #333;
  border: 1px solid #e5e5e5;
}

.btn.default:hover {
  background-color: #f5f5f5;
}

.pending-notice {
  width: 80%;
  max-width: 400px;
  margin-top: 20px;
}

.pending-card {
  padding: 40px 30px;
  text-align: center;
  background: #fff;
  border: 1px solid #e5e7eb;
  border-radius: 16px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
}

.pending-icon {
  margin-bottom: 20px;
  font-size: 48px;
  color: #f59e0b;
}

.pending-card h3 {
  margin-bottom: 12px;
  color: #1f2937;
  font-size: 20px;
}

.pending-card p {
  margin-bottom: 30px;
  color: #6b7280;
  font-size: 14px;
  line-height: 1.6;
}

.logout-btn {
  background: #f3f4f6;
  color: #374151;
  border: 1px solid #d1d5db;
}

.logout-btn:hover {
  background: #e5e7eb;
}
</style>
