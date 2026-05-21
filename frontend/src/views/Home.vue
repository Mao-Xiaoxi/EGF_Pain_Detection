<template>
  <div class="login-container">
     <img class="logo" src="/logo.png" alt="疼痛检测系统logo" />
     <span class="title">疼痛检测系统</span>

     <!-- pending 状态提示 -->
     <div v-if="isLoggedIn && userRole === 'pending'" class="pending-notice">
       <div class="pending-card">
         <i class="fa fa-clock-o pending-icon"></i>
         <h3>账号权限分配中</h3>
         <p>您的账号目前处于待分配状态，请联系管理员为您开通权限。</p>
         <button class="btn logout-btn" @click="handleLogout">退出登录</button>
       </div>
     </div>

     <!-- 正常登录按钮 -->
     <div v-else class="btn-group">
       <button class="btn primary" @click="loginAsClient">登录为患者端</button>
       <button class="btn default" @click="loginAsServer">登录为医护端</button>
     </div>
  </div>
</template>

<script setup>
// 导入Vue Router（用于页面跳转）
import { useRouter } from 'vue-router'
// 导入Pinia用户状态管理
import { useUserStore } from '@/stores/user'
import { onMounted } from 'vue'

// 初始化路由和Store
const router = useRouter()
const userStore = useUserStore()

// 检测登录状态和角色
const isLoggedIn = !!localStorage.getItem('access_token')
const userRole = localStorage.getItem('role')

// 退出登录
const handleLogout = () => {
  localStorage.clear()
  userStore.logout()
  window.location.reload()
}

/**
 * 自定义Toast提示（替代UniApp的uni.showToast）
 */
const showToast = (options) => {
  const toast = document.createElement('div')
  toast.style.cssText = `
    position: fixed;
    top: 50%;
    left: 50%;
    transform: translate(-50%, -50%);
    padding: 10px 20px;
    background: rgba(0,0,0,0.7);
    color: #fff;
    border-radius: 4px;
    font-size: 14px;
    z-index: 9999;
    pointer-events: none;
  `
  toast.textContent = options.title || '提示'
  document.body.appendChild(toast)
  setTimeout(() => document.body.removeChild(toast), options.duration || 2000)
}

/**
 * 登录为患者端
 */
const loginAsClient = async () => {
  const username = prompt('请输入患者ID', 'patient001')
  const password = prompt('请输入密码', '123456')

  try {
    const res = await fetch("/api/auth/login", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ username, password })
    })

    if (!res.ok) {
      showToast({ title: "后端服务报错了！" })
      return
    }

    const result = await res.json()
    if (result.code === 200) {
      localStorage.setItem('access_token', result.access_token)
      localStorage.setItem('refresh_token', result.refresh_token)
      localStorage.setItem('role', result.role)
      localStorage.setItem('username', username)

      userStore.setUser({
        token: result.access_token,
        role: result.role,
        patientId: username,
        username: username
      })
      router.push('/dashboard')
      showToast({ title: "登录成功" })
    } else {
      showToast({ title: result.msg || "登录失败" })
    }
  } catch (err) {
    showToast({ title: "后端未启动/报错" })
  }
}

/**
 * 登录为医护端
 */
const loginAsServer = async () => {
  const username = prompt('医护账号','admin')
  const password = prompt('密码','123456')

  try {
    const res = await fetch("/api/auth/login", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ username, password })
    })

    if (!res.ok) {
      showToast({ title: "后端服务报错了！" })
      return
    }

    const result = await res.json()
    if (result.code === 200) {
      localStorage.setItem('access_token', result.access_token)
      localStorage.setItem('refresh_token', result.refresh_token)
      localStorage.setItem('role', result.role)
      localStorage.setItem('username', username)

      userStore.setUser({
        token: result.access_token,
        role: result.role,
        patientId: username,
        username: username
      })
      router.push('/server')
      showToast({ title: "登录成功" })
    } else {
      showToast({ title: result.msg || "登录失败" })
    }
  } catch (err) {
    showToast({ title: "后端未启动/报错" })
  }
}
</script>

<style scoped>
/* 适配H5：rpx→px，移除UniApp特有样式，优化交互 */
.login-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100vh;
  background-color: #f5f5f5;
  box-sizing: border-box;
  padding: 0 20px;
  margin: 0;
}

.logo {
  width: 150px;
  height: 150px;
  margin-bottom: 40px;
  object-fit: contain; /* 替代UniApp的mode="aspectFit" */
}

.title {
  font-size: 40px;
  font-weight: bold;
  margin-bottom: 80px;
  color: #333;
}

.btn-group {
  width: 80%;
  max-width: 400px; /* 限制按钮组最大宽度，适配大屏 */
}

.btn {
  width: 100%;
  height: 60px;
  line-height: 60px;
  border: none;
  border-radius: 8px;
  font-size: 18px;
  cursor: pointer;
  margin-bottom: 30px;
  pointer-events: auto;
  z-index: 10;
  transition: background-color 0.2s ease;
}

/* 主按钮（患者端）样式 */
.btn.primary {
  background-color: #007AFF;
  color: #fff;
}
.btn.primary:hover {
  background-color: #0066cc;
}

/* 默认按钮（医护端）样式 */
.btn.default {
  background-color: #fff;
  color: #333;
  border: 1px solid #e5e5e5;
}
.btn.default:hover {
  background-color: #f5f5f5;
}

/* pending 状态提示样式 */
.pending-notice {
  width: 80%;
  max-width: 400px;
  margin-top: 20px;
}

.pending-card {
  background: #fff;
  border-radius: 16px;
  padding: 40px 30px;
  text-align: center;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
  border: 1px solid #e5e7eb;
}

.pending-icon {
  font-size: 48px;
  color: #f59e0b;
  margin-bottom: 20px;
}

.pending-card h3 {
  color: #1f2937;
  font-size: 20px;
  margin-bottom: 12px;
}

.pending-card p {
  color: #6b7280;
  font-size: 14px;
  line-height: 1.6;
  margin-bottom: 30px;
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