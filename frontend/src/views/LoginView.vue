<!-- 登录/注册页：账号认证与角色跳转。 -->

<template>
  <div class="login-container" @mousemove="handleMouseMove">
    <div class="cursor-light" :style="lightStyle"></div>
    
    <div class="bg-decoration item-1" :style="item1Style"></div>
    <div class="bg-decoration item-2" :style="item2Style"></div>
    <div class="bg-decoration item-3" :style="item3Style"></div>

    <div class="login-card-wrapper">
      <div class="particle-flow"></div>
      
      <div class="login-card" :class="{ 'card-visible': cardReady }">
        <div class="logo-area">
          <div class="plus-icon-pulse-wrapper">
            <div class="pulse-ring"></div>
            <div class="plus-icon">+</div>
          </div>
          <h2>EGF智慧系统</h2>
        </div>
        
        <transition name="auth-form" mode="out-in">
          <p :key="isLogin ? 'login' : 'register'" class="subtitle">
            {{ isLogin ? '请登录您的账号' : '新用户注册中心' }}
          </p>
        </transition>
        
        <div class="form-content">
          <div class="form-group">
            <input v-model="form.username" type="text" required />
            <label>账号</label>
            <div class="bar"></div>
          </div>

          <div class="form-group">
            <input v-model="form.password" type="password" required @keyup.enter="handleSubmit" />
            <label>密码</label>
            <div class="bar"></div>
          </div>

          <transition name="auth-form">
            <div v-if="!isLogin" class="form-group confirm-field">
              <input v-model="form.confirmPassword" type="password" required />
              <label>确认密码</label>
              <div class="bar"></div>
            </div>
          </transition>
        </div>

        <button :disabled="loading" class="submit-btn shinny-btn" @click="handleSubmit">
          <span v-if="!loading">{{ isLogin ? '立即登录' : '注册账号' }}</span>
          <div v-else class="loader"></div>
        </button>

        <div class="switch-mode">
          <span @click="toggleAuthMode">
            {{ isLogin ? '还没有账号？点击申请注册' : '已有账号？返回登录界面' }}
          </span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { reactive, ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'

const userStore = useUserStore()
const router = useRouter()
const isLogin = ref(true)
const loading = ref(false)
const cardReady = ref(false)

onMounted(() => {
  requestAnimationFrame(() => {
    cardReady.value = true
  })
})

const toggleAuthMode = () => {
  isLogin.value = !isLogin.value
}
const mouseX = ref(0)
const mouseY = ref(0)

const form = reactive({
  username: '',
  password: '',
  confirmPassword: ''
})

// 监听鼠标移动
const handleMouseMove = (e) => {
  mouseX.value = e.clientX
  mouseY.value = e.clientY
}

// 光源位置计算
const lightStyle = computed(() => ({
  left: `${mouseX.value}px`,
  top: `${mouseY.value}px`
}))

// 视差样式计算逻辑
const calculateStyle = (baseTop, baseLeft, factor) => {
  return computed(() => {
    const ratioX = (mouseX.value / (window.innerWidth || 1) - 0.5)
    const ratioY = (mouseY.value / (window.innerHeight || 1) - 0.5)
    return {
      top: baseTop,
      left: baseLeft,
      transform: `translate(${ratioX * factor}px, ${ratioY * factor}px)`
    }
  })
}

const item1Style = calculateStyle('10%', '10%', 80)
const item2Style = calculateStyle('65%', '75%', -60) 
const item3Style = calculateStyle('25%', '85%', 40)

// 提交逻辑
const handleSubmit = async () => {
  if (!form.username || !form.password) return alert("请完整填写信息")
  if (!isLogin.value && form.password !== form.confirmPassword) return alert("两次密码不一致")

  // 注册校验两次密码是否一致
  loading.value = true
  // 根据状态决定请求哪个接口
  const apiUrl = isLogin.value ? "/api/auth/login" : "/api/auth/register"
  
  try {
    const res = await fetch(apiUrl, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ username: form.username, password: form.password })
    })
    let result = {}
    try {
      result = await res.json()
    } catch {
      alert('服务器返回格式异常')
      return
    }
    if (res.ok && result.code === 200) {
      if (isLogin.value) { 
        localStorage.setItem('access_token', result.access_token)
        localStorage.setItem('role', result.role)
        localStorage.setItem('username', form.username)

        if (typeof userStore.setUser === 'function') {
            userStore.setUser({
              token: result.access_token,
              role: result.role,
              patientId: form.username || '2024001',
              username: form.username  || '2026002'
            })
          }
        

        if (result.role === 'admin') {
          await router.replace('/server')
        } else if (result.role === 'pending') {
          await router.replace('/dashboard')
        } else {
          await router.replace('/dashboard')
        }
      } else { // 注册成功
        alert("注册成功"), isLogin.value = true
      }
    } else {
      alert(result.message || "登录失败，请检查账号密码是否正确！")
    }
  } catch (err) {
    alert("后端服务连接异常")
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.login-container {
  height: 100vh;
  width: 100vw;
  display: flex;
  justify-content: center;
  align-items: center;
  background-color: #f0f4f8;
  position: relative;
  overflow: hidden;
  z-index: 0;
}

/* 背景装饰球 */
.bg-decoration {
  position: absolute;
  border-radius: 50%;
  filter: blur(80px);
  z-index: 1; 
  pointer-events: none;
  transition: transform 0.2s ease-out;
}
.item-1 { width: 500px; height: 500px; background: rgba(102, 126, 234, 0.3); }
.item-2 { width: 400px; height: 400px; background: rgba(118, 75, 162, 0.2); }
.item-3 { width: 300px; height: 300px; background: rgba(79, 209, 197, 0.25); }

/* 动态光源 */
.cursor-light {
  position: fixed;
  width: 1000px;
  height: 1000px;
  background: radial-gradient(circle, rgba(102, 126, 234, 0.12) 0%, transparent 70%);
  border-radius: 50%;
  transform: translate(-50%, -50%);
  pointer-events: none;
  z-index: 2;
  mix-blend-mode: multiply; /* 经过球体时会产生颜色加深效果 */
}

/* 登录卡片 */
.login-card-wrapper { position: relative; z-index: 10; }
.login-card {
  background: rgba(255, 255, 255, 0.85);
  backdrop-filter: blur(20px);
  padding: 3rem 2.5rem;
  border-radius: 28px;
  width: 380px;
  border: 1px solid rgba(255, 255, 255, 0.7);
  box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.1);
  opacity: 0;
  transform: translateY(24px) scale(0.96);
  transition:
    opacity 0.65s cubic-bezier(0.22, 1, 0.36, 1),
    transform 0.65s cubic-bezier(0.22, 1, 0.36, 1);
}

.login-card.card-visible {
  opacity: 1;
  transform: translateY(0) scale(1);
}

.confirm-field {
  overflow: hidden;
}

.logo-area { display: flex; flex-direction: column; align-items: center; margin-bottom: 1rem; }
.plus-icon-pulse-wrapper { position: relative; width: 45px; height: 45px; margin-bottom: 10px; }
.plus-icon { position: absolute; inset: 0; background: #667eea; color: white; border-radius: 12px; display: flex; justify-content: center; align-items: center; font-size: 26px; z-index: 2; }
.pulse-ring { position: absolute; inset: -4px; border: 2px solid #667eea; border-radius: 16px; animation: pulse 2s infinite; }
.subtitle { text-align: center; color: #718096; font-size: 0.9rem; margin-bottom: 2.5rem; }
@keyframes pulse { 0% { transform: scale(0.95); opacity: 0.8; } 100% { transform: scale(1.5); opacity: 0; } }

.form-group { position: relative; margin-bottom: 1.8rem; }
input { width: 100%; padding: 8px 0; font-size: 1rem; border: none; border-bottom: 1px solid #cbd5e0; background: transparent; outline: none; }
label { position: absolute; left: 0; top: 8px; color: #a0aec0; transition: 0.3s; pointer-events: none; }
.bar { position: absolute; bottom: 0; left: 0; height: 2px; width: 0; background: #667eea; transition: 0.3s; }
input:focus ~ label, input:valid ~ label { top: -18px; font-size: 0.8rem; color: #667eea; }
input:focus ~ .bar { width: 100%; }

.submit-btn {
  width: 100%; height: 48px; background: linear-gradient(135deg, #667eea, #764ba2); color: white;
  border: none; border-radius: 12px; font-weight: 600; cursor: pointer; transition: 0.3s; overflow: hidden; position: relative;
}
.submit-btn:hover { transform: translateY(-2px); box-shadow: 0 8px 15px rgba(102, 126, 234, 0.3); }
.submit-btn::before {
  content: ""; position: absolute; inset: 0;
  background: linear-gradient(90deg, transparent, rgba(255,255,255,0.3), transparent);
  transform: translateX(-100%); transition: 0.6s;
}
.submit-btn:hover::before { transform: translateX(100%); }

.switch-mode { margin-top: 1.2rem; text-align: center; font-size: 0.85rem; color: #718096; }
.switch-mode span { color: #667eea; cursor: pointer; font-weight: 500; }
.loader { border: 2px solid rgba(255,255,255,0.3); border-top: 2px solid white; border-radius: 50%; width: 18px; height: 18px; animation: spin 1s linear infinite; margin: auto; }
@keyframes spin { 100% { transform: rotate(360deg); } }

/* 粒子流光效果 */
.particle-flow {
  position: absolute; inset: -8px;
  background: conic-gradient(from 0deg, transparent, #667eea, transparent 30%);
  border-radius: 32px; filter: blur(10px); opacity: 0.15;
  animation: rotateFlow 6s linear infinite;
}
@keyframes rotateFlow { 100% { transform: rotate(360deg); } }

.switch-mode span {
  transition: color 0.25s ease, opacity 0.25s ease;
}

.switch-mode span:hover {
  opacity: 0.85;
}
</style>