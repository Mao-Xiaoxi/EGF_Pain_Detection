<template>
  <div class="client-dashboard">
    <!-- 顶部导航 -->
    <div class="navbar">
      <span class="navbar-title">疼痛监测中心</span>
      <span class="user-id" @click="showUserInfo">{{ userStore.patientId || '未登录' }}</span>
    </div>

    <!-- 核心疼痛指数 -->
    <div class="pain-card">
      <span class="pain-title">当前疼痛指数</span>
      <div class="pain-content">
        <span class="pain-value">{{ painLevel.toFixed(1) }} / 10</span>
        <!-- 原生progress进度条 -->
        <div class="pain-progress">
          <progress 
            :value="painLevel * 10" 
            max="100" 
            class="progress-bar"
          ></progress>
        </div>
        <span class="pain-level">疼痛等级:{{ getPainLevelText() }}</span>
      </div>
    </div>
    
    <!-- 新增：姿态检测结果展示（v-show改为判断是否有数据，初始也能显示容器） -->
    <div class="module-card">
      <span class="card-title">姿态检测结果</span>
      <div class="pose-result">
        <p>检测状态：{{ poseResult?.code === 200 ? '成功' : '未检测' }}</p>
        <p>关键点数量：{{ poseResult?.data?.keypoints?.length || 0 }}</p>
        <p>疼痛关联度：{{ poseResult?.data?.pain_score || 0 }} / 10</p>
      </div>
    </div>
    
    <!-- 监测模块标题 -->
    <div class="module-title">实时监测数据</div>
    
    <!-- 实时视频监测（H5版） -->
    <div class="module-card">
      <span class="card-title">实时视频监测</span>
      <div v-show="hasCameraAuth" class="camera-container">
        <video
          id="liveVideo"
          class="camera-player"
          autoplay
          playsinline
          muted
          controls
        ></video>
        <span class="camera-tips">已开启前置摄像头监测</span>
      </div>
      <div v-show="!hasCameraAuth" class="camera-no-auth">
        <span class="no-auth-text">请授权摄像头权限以启用实时监测</span>
        <button @click="requestCameraAuth" class="auth-btn">去授权</button>
      </div>
    </div>

    <!-- 肌电信号 (EMG) -->
    <div class="module-card">
      <span class="card-title">肌电信号 (EMG)</span>
      <div class="waveform">
        <div 
          class="waveform-item"
          v-for="(value, index) in emgData"
          :key="index"
          :style="{ height: `${value / 100 * 150 + 10}px` }"
        ></div>
      </div>
      <span class="waveform-tips">采样率：1Hz</span>
    </div>

    <!-- 心电信号 (ECG) - 修复标签嵌套错误 -->
    <div class="module-card">
      <span class="card-title">心电信号 (ECG)</span>
      <div class="waveform">
        <div 
          class="waveform-item ecg"
          v-for="(value, index) in ecgData"
          :key="index"
          :style="{ height: `${value / 100 * 150 + 10}px` }"
        ></div>
      </div>
      <span class="waveform-tips">采样率：1Hz</span>
    </div>

    <!-- 底部操作按钮组 -->
    <div class="btn-group">
      <button @click="refreshData">刷新数据</button>
      <button @click="logout" class="logout-btn">退出登录</button>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount, nextTick } from 'vue'
import { useUserStore } from '@/stores/user'
import { useRouter } from 'vue-router'
import { io } from 'socket.io-client'

// ========== 基础状态定义 ==========
const userStore = useUserStore()
const router = useRouter()
const painLevel = ref(0)
const emgData = ref(Array.from({ length: 20 }, () => Math.random() * 100))
const ecgData = ref(Array.from({ length: 20 }, () => Math.random() * 100))
const hasCameraAuth = ref(false)
let mediaStream = null
let simulationTimer = null
const poseResult = ref({})
let frameTimer = null
let socket = null

// ========== 工具函数封装 ==========
const getNativeVideoElement = async () => {
  await nextTick()
  const el = document.getElementById('liveVideo')
  return el instanceof HTMLVideoElement ? el : null
}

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
  setTimeout(() => {
    if (document.body.contains(toast)) document.body.removeChild(toast)
  }, options.duration || 2000)
}

const showModal = (options) => {
  return new Promise((resolve) => {
    const result = confirm(`${options.title}\n${options.content}`)
    resolve({ confirm: result, cancel: !result })
  })
}

const redirectTo = (options) => {
  const targetUrl = options.url.replace('/pages', '')
  router.push(targetUrl)
}
// ========== Socket.IO连接逻辑 ==========
const connectSocketIO = () => {
  if (socket) {
    try { socket.disconnect() } catch (e) {}
    socket = null
  }

  const backendUrl = import.meta.env.VITE_API_BASE_URL || 'http://localhost:5000'

  socket = io(backendUrl, {
  transports: ['websocket'],  // 只走 websocket 最稳定
  reconnection: true,
  reconnectionAttempts: 5,
  reconnectionDelay: 500,
  forceNew: true,
  cors: { origin: "*" }       // 允许跨域
})

  socket.on('connect', () => {
    console.log('✅ Socket.IO 已连接', socket.id)
    showToast({ title: '已连接到姿态检测服务' })
    startSendingFrames()
  })

  socket.on('connected', (data) => {
    console.log('📶 服务器握手信息：', data)
  })

  socket.on('message', (data) => {
    console.log('📥 收到姿态检测结果:', data)
    poseResult.value = data
    if (data.data?.pain_score !== undefined) {
      painLevel.value = data.data.pain_score
    }
  })

  socket.on('disconnect', (reason) => {
    console.log('🔌 断开：', reason)
    stopSendingFrames()
  })

  socket.on('connect_error', (error) => {
    console.error('❌ 连接错误：', error)
    showToast({ title: '连接失败，请重启后端' })
  })
}

const disconnectSocketIO = () => {
  if (socket) {
    socket.disconnect()
    socket = null
  }
}

const startSendingFrames = () => {
  if (frameTimer) return
  frameTimer = setInterval(() => {
    captureAndSendFrame()
  }, 200)
}

const stopSendingFrames = () => {
  if (frameTimer) {
    clearInterval(frameTimer)
    frameTimer = null
  }
}

const captureAndSendFrame = async () => {
  if (!socket || !socket.connected) return
  const videoEl = await getNativeVideoElement()
  if (!videoEl || videoEl.readyState < 2) return

  try {
    const targetWidth = 640
    const targetHeight = 480
    const canvas = document.createElement('canvas')
    canvas.width = targetWidth
    canvas.height = targetHeight
    const ctx = canvas.getContext('2d')
    ctx.drawImage(videoEl, 0, 0, targetWidth, targetHeight)
    const base64Data = canvas.toDataURL('image/jpeg', 0.7)
    socket.emit('frame_data', base64Data)
  } catch (error) {
    console.error('捕获视频帧失败:', error)
  }
}

// ========== 摄像头相关逻辑 ==========
const checkCameraAuth = async () => {
  if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
    showToast({ title: '浏览器不支持摄像头', duration: 3000 })
    hasCameraAuth.value = false
    return
  }

  try {
    const stream = await navigator.mediaDevices.getUserMedia({
      video: { facingMode: 'user', width: 640, height: 480 },
      audio: false
    })
    mediaStream = stream
    const videoEl = await getNativeVideoElement()
    if (!videoEl) {
      console.error('❌ 无法获取 video 元素')
      hasCameraAuth.value = false
      return
    }

    videoEl.srcObject = stream
    try {
      await videoEl.play()
      console.log('✅ 摄像头自动播放成功')
      hasCameraAuth.value = true
      connectSocketIO()
    } catch (playErr) {
      console.warn('⚠️ 需点击播放')
      showToast({ title: '请点击视频画面开始' })
      hasCameraAuth.value = true
      videoEl.addEventListener('click', async () => {
        await videoEl.play()
        connectSocketIO()
      }, { once: true })
    }
  } catch (err) {
    hasCameraAuth.value = false
    if (err.name === 'NotAllowedError') {
      showToast({ title: '请授权摄像头权限' })
    } else if (err.name === 'NotFoundError') {
      showToast({ title: '未检测到摄像头' })
    } else {
      console.error('❌ 摄像头失败:', err)
      showToast({ title: '摄像头初始化失败' })
    }
  }
}

const requestCameraAuth = async () => {
  const loading = document.createElement('div')
  loading.style.cssText = `
    position: fixed; top: 0; left: 0; width: 100%; height: 100%;
    background: rgba(0,0,0,0.5); color: #fff;
    display: flex; justify-content: center; align-items: center;
    z-index: 9998;
  `
  loading.textContent = '请求摄像头权限...'
  document.body.appendChild(loading)

  try {
    const stream = await navigator.mediaDevices.getUserMedia({
      video: { facingMode: 'user', width: 640, height: 480 },
      audio: false
    })
    mediaStream = stream
    const videoEl = await getNativeVideoElement()
    if (!videoEl) {
      showToast({ title: '视频元素加载失败' })
      hasCameraAuth.value = false
      return
    }
    videoEl.srcObject = stream
    await videoEl.play()
    hasCameraAuth.value = true
    showToast({ title: '摄像头授权成功' })
    connectSocketIO()
  } catch (err) {
    hasCameraAuth.value = false
    if (err.name === 'NotAllowedError') {
      alert('请开启浏览器摄像头权限')
    } else if (err.name === 'NotFoundError') {
      showToast({ title: '未检测到摄像头设备' })
    } else {
      console.error('❌ 授权失败:', err)
      showToast({ title: '摄像头授权失败' })
    }
  } finally {
    document.body.removeChild(loading)
  }
}

// ========== 数据模拟逻辑 ==========
const startDataSimulation = () => {
  simulationTimer = setInterval(() => {
    if (!poseResult.value?.data?.pain_score) {
      painLevel.value = Math.max(0, Math.min(10, painLevel.value + (Math.random() - 0.5) * 0.8))
    }
    emgData.value = emgData.value.map(v => Math.max(0, Math.min(100, v + (Math.random() - 0.5) * 10)))
    ecgData.value = ecgData.value.map(v => Math.max(0, Math.min(100, v + (Math.random() - 0.5) * 10)))
  }, 1000)
}

const getPainLevelText = () => {
  if (painLevel.value < 3) return '轻度'
  if (painLevel.value < 7) return '中度'
  return '重度'
}

const refreshData = () => {
  emgData.value = Array.from({ length: 20 }, () => Math.random() * 100)
  ecgData.value = Array.from({ length: 20 }, () => Math.random() * 100)
  showToast({ title: '数据已刷新' })
}

// ========== 登录/退出逻辑 ==========
const logout = async () => {
  const res = await showModal({ title: '确认退出', content: '退出后将断开监测连接' })
  if (res.confirm) {
    stopSendingFrames()
    disconnectSocketIO()
    if (mediaStream) mediaStream.getTracks().forEach(track => track.stop())
    if (userStore.logout) userStore.logout()
    redirectTo({ url: '/' })
  }
}

const showUserInfo = () => {
  showToast({ title: `患者ID：${userStore.patientId || '未登录'}` })
}

// ========== 生命周期钩子 ==========
onMounted(async () => {
  const token = localStorage.getItem('token')

  if (token===null) {
    showToast({ title: '哈吉米先登录喵' })
    redirectTo({ url: '/' })
    return
  }

  await nextTick()
  setTimeout(() => {
    checkCameraAuth()
  }, 100)

  startDataSimulation()
})

onBeforeUnmount(() => {
  clearInterval(simulationTimer)
  stopSendingFrames()
  disconnectSocketIO()
  if (mediaStream) {
    mediaStream.getTracks().forEach(track => track.stop())
    mediaStream = null
  }
})
</script>

<style scoped>
/* 全局容器样式 */
.client-dashboard {
  min-height: 100vh;
  background-color: #f5f5f5;
  padding: 10px;
  box-sizing: border-box;
}

/* 顶部导航栏 */
.navbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px;
  background: #fff;
  border-radius: 10px;
  margin-bottom: 20px;
  box-shadow: 0 2px 4px rgba(0,0,0,0.05);
}
.navbar-title {
  font-size: 32px;
  font-weight: 600;
  color: #333;
}
.user-id {
  font-size: 26px;
  color: #666;
  cursor: pointer;
  transition: color 0.2s;
}
.user-id:hover {
  color: #007AFF;
}

/* 疼痛指数卡片 */
.pain-card {
  background: #fff;
  padding: 20px;
  border-radius: 10px;
  margin-bottom: 20px;
  box-shadow: 0 2px 4px rgba(0,0,0,0.05);
}
.pain-title {
  font-size: 30px;
  color: #333;
  margin-bottom: 15px;
  display: block;
  font-weight: 500;
}
.pain-content {
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.pain-value {
  font-size: 40px;
  font-weight: 700;
  color: #FF6B6B;
}
.pain-progress {
  width: 100%;
  margin: 10px 0;
}
.progress-bar {
  width: 100%;
  height: 8px;
  accent-color: #FF6B6B; /* 进度条颜色适配现代浏览器 */
}
.pain-level {
  font-size: 28px;
  color: #666;
}

/* 模块标题 */
.module-title {
  font-size: 30px;
  font-weight: 600;
  color: #333;
  margin: 20px 0 10px;
}

/* 通用模块卡片 */
.module-card {
  background: #fff;
  padding: 20px;
  border-radius: 10px;
  margin-bottom: 20px;
  box-shadow: 0 2px 4px rgba(0,0,0,0.05);
}
.card-title {
  font-size: 28px;
  color: #333;
  margin-bottom: 15px;
  display: block;
  font-weight: 500;
}

/* 摄像头容器样式 - 固定4:3长宽比 */
.camera-container {
  width: 100%;
  padding-top: 75%; /* 4:3 比例 = 3/4*100% = 75% */
  position: relative;
  border-radius: 8px;
  overflow: hidden;
  background-color: #000;
}
.camera-player {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  object-fit: cover; /* 裁剪多余部分，填满容器（推荐，无黑边） */
}
.camera-tips {
  position: absolute;
  bottom: 10px;
  left: 10px;
  font-size: 12px;
  color: #fff;
  background: rgba(0,0,0,0.5);
  padding: 5px 10px;
  border-radius: 4px;
}

/* 摄像头无权限提示 */
.camera-no-auth {
  width: 100%;
  padding-top: 75%; /* 和视频容器一致的4:3比例 */
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  background: #f9f9f9;
  border-radius: 8px;
  gap: 20px;
  position: relative; /* 让内部元素居中 */
}
.camera-no-auth .no-auth-text,
.camera-no-auth .auth-btn {
  position: absolute;
}
.camera-no-auth .no-auth-text {
  top: 40%;
  font-size: 14px;
  color: #666;
}
.camera-no-auth .auth-btn {
  top: 50%;
  padding: 10px 20px;
  background: #007AFF;
  color: #fff;
  border-radius: 4px;
  font-size: 14px;
  border: none;
  cursor: pointer;
  transition: background 0.2s;
}
.no-auth-text {
  font-size: 14px;
  color: #666;
}
.auth-btn {
  padding: 10px 20px;
  background: #007AFF;
  color: #fff;
  border-radius: 4px;
  font-size: 14px;
  border: none;
  cursor: pointer;
  transition: background 0.2s;
}
.auth-btn:hover {
  background: #0066cc;
}

/* 波形图样式 */
.waveform {
  display: flex;
  justify-content: space-between;
  align-items: flex-end;
  height: 160px;
  background: #f9f9f9;
  padding: 0 10px;
  border-radius: 8px;
  margin-bottom: 10px;
}
.waveform-item {
  width: 4px;
  background: #007AFF;
  border-radius: 2px;
  transition: height 0.3s ease;
}
.waveform-item.ecg {
  background: #FF2D55;
}
.waveform-tips {
  font-size: 24px;
  color: #999;
}

/* 底部按钮组 */
.btn-group {
  display: flex;
  gap: 20px;
  padding: 20px;
}
.btn-group button {
  flex: 1;
  height: 80px;
  border-radius: 40px;
  font-size: 28px;
  border: none;
  background: #007AFF;
  color: #fff;
  cursor: pointer;
  transition: background 0.2s;
}
.btn-group button:hover {
  background: #0066cc;
}
.logout-btn {
  background: #f5f5f5 !important;
  color: #666 !important;
}
.logout-btn:hover {
  background: #e5e5e5 !important;
}

/* 姿态检测结果展示样式 */
.pose-result {
  padding: 15px;
  background: #f9f9f9;
  border-radius: 8px;
  margin-top: 10px;
}
.pose-result p {
  margin: 8px 0;
  font-size: 14px;
  color: #333;
}
.pose-result p:first-child {
  color: #67c23a;
  font-weight: bold;
}
.pose-result p:nth-child(2) {
  color: #409eff;
}
.pose-result p:last-child {
  color: #ff6b6b;
  font-weight: bold;
}
</style>