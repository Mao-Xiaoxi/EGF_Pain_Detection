<template>
  <div class="login-container">
    <div class="login-card">
      <h2 class="login-title">疼痛监测系统</h2>
      <p class="login-subtitle">医护端登录</p>

      <!-- 账号输入 -->
      <div class="input-group">
        <input
          v-model="username"
          type="text"
          placeholder="请输入用户名"
          class="input-item"
        />
      </div>

      <!-- 密码输入 -->
      <div class="input-group">
        <input
          v-model="password"
          type="password"
          placeholder="请输入密码"
          class="input-item"
        />
      </div>

      <!-- 登录按钮 -->
      <button class="login-btn" @click="login" :disabled="loading">
        {{ loading ? "登录中..." : "登录" }}
      </button>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import request from '@/utils/request'

const router = useRouter()
const username = ref('')
const password = ref('')
const loading = ref(false)

// 登录逻辑（对接后端 FastAPI 登录接口）
const login = async () => {
  if (!username.value || !password.value) {
    alert('请输入账号和密码')
    return
  }

  loading.value = true
  try {
    const res = await request({
      url: '/users/login',
      method: 'post',
      data: {
        username: username.value,
        password: password.value
      }
    })

    // 登录成功，保存token并跳转
    localStorage.setItem('token', res.access_token)
    router.push('/server')
  } catch (err) {
    alert('登录失败：账号或密码错误')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
/* 完全仿照你的医护端页面风格 */
.login-container {
  min-height: 100vh;
  background-color: #f5f7fa;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 0 20px;
}

.login-card {
  width: 100%;
  max-width: 400px;
  background-color: #fff;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
  padding: 40px 30px;
}

.login-title {
  font-size: 22px;
  color: #1a1a1a;
  text-align: center;
  margin-bottom: 8px;
}

.login-subtitle {
  font-size: 14px;
  color: #666;
  text-align: center;
  margin-bottom: 30px;
}

.input-group {
  margin-bottom: 20px;
}

.input-item {
  width: 100%;
  height: 44px;
  border: 1px solid #eee;
  border-radius: 8px;
  padding: 0 15px;
  font-size: 14px;
  box-sizing: border-box;
  outline: none;
  transition: border 0.2s;
}

.input-item:focus {
  border-color: #007aff;
}

.login-btn {
  width: 100%;
  height: 44px;
  background-color: #007aff;
  color: #fff;
  border: none;
  border-radius: 8px;
  font-size: 15px;
  cursor: pointer;
  transition: background 0.2s;
}

.login-btn:hover {
  background-color: #0066cc;
}

.login-btn:disabled {
  background-color: #99ccff;
  cursor: not-allowed;
}
</style>