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
// 引入Pinia用户状态管理（需确保@/stores/user.ts已创建）
import { useUserStore } from '@/stores/user'
// 引入Vue Router（修复路由跳转）
import { useRouter } from 'vue-router'
import { io } from 'socket.io-client'

// ========== 基础状态定义 ==========
const userStore = useUserStore()
const router = useRouter() // 初始化路由实例
// 疼痛指数（0-10）
const painLevel = ref(0)
// 肌电信号模拟数据（20个随机值）
const emgData = ref(Array.from({ length: 20 }, () => Math.random() * 100))
// 心电信号模拟数据（20个随机值）
const ecgData = ref(Array.from({ length: 20 }, () => Math.random() * 100))
// 摄像头权限状态
const hasCameraAuth = ref(false)
// 摄像头媒体流（用于后续释放）
let mediaStream = null
// 数据模拟定时器
let simulationTimer = null
// 姿态检测结果（修复：初始化为空对象，避免渲染报错）
const poseResult = ref({})
// 视频帧发送定时器
let frameTimer = null
// Socket.IO实例（删除冗余的wsSocket变量）
let socket = null

// ========== 工具函数封装 ==========
/**
 * 获取原生video DOM元素（适配Vue3异步渲染）
 */
const getNativeVideoElement = async () => {
  await nextTick()
  const el = document.getElementById('liveVideo')
  return el instanceof HTMLVideoElement ? el : null
}

/**
 * 自定义Toast提示（替代UniApp的uni.showToast）
 * @param {Object} options - 配置项 { title: 提示文本, duration: 显示时长(ms) }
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
 * 自定义Modal弹窗（替代UniApp的uni.showModal）
 * @param {Object} options - 配置项 { title: 标题, content: 内容 }
 * @returns {Promise<{ confirm: boolean, cancel: boolean }>}
 */
const showModal = (options) => {
  return new Promise((resolve) => {
    const result = confirm(`${options.title}\n${options.content}`)
    resolve({ confirm: result, cancel: !result })
  })
}

/**
 * 路由跳转（修复：使用Vue Router跳转，而非window.location）
 * @param {Object} options - 配置项 { url: 跳转地址 }
 */
const redirectTo = (options) => {
  const targetUrl = options.url.replace('/pages', '')
  router.push(targetUrl) // 使用Vue Router跳转，避免页面刷新
}

// ========== Socket.IO连接逻辑 ==========
/**
 * 连接Socket.IO（修复：统一使用这个函数，删除冗余的connectWebSocket）
 */
const connectSocketIO = () => {
  // 如果已有连接，先断开
  if (socket) {
    socket.disconnect()
  }

  // 后端地址（根据你的实际地址修改，例如 'http://192.168.1.104:5000'）
  const backendUrl = 'http://localhost:5000'
  socket = io(backendUrl, {
    transports: ['websocket'],        // 强制使用 WebSocket 传输（性能更好）
    reconnection: true,               // 自动重连
    reconnectionAttempts: 5,          // 重连尝试次数
    reconnectionDelay: 2000           // 重连间隔
  })

  socket.on('connect', () => {
    console.log('✅ Socket.IO 已连接', socket.id)
    showToast({ title: '已连接到姿态检测服务' })
    // 连接成功后开始发送视频帧
    startSendingFrames()
  })

  // 接收后端返回的消息（对应后端的 emit('message', data)）
  socket.on('message', (data) => {
    console.log('📥 收到姿态检测结果:', data)
    poseResult.value = data

    // 如果有疼痛评分，更新疼痛指数
    if (data.data?.pain_score !== undefined) {
      painLevel.value = data.data.pain_score
    }
  })

  socket.on('disconnect', (reason) => {
    console.log('🔌 Socket.IO 断开连接，原因:', reason)
    stopSendingFrames()
    if (reason !== 'io client disconnect') {
      // 非主动断开，自动重连（已配置 reconnection）
      console.log('🔄 等待自动重连...')
    }
  })

  socket.on('connect_error', (error) => {
    console.error('❌ Socket.IO 连接错误:', error)
    showToast({ title: '无法连接到姿态检测服务' })
  })
}

/**
 * 断开 Socket.IO 连接（修复：统一清理Socket.IO）
 */
const disconnectSocketIO = () => {
  if (socket) {
    socket.disconnect()
    socket = null
    console.log('🔌 Socket.IO 已手动断开')
  }
}

/**
 * 开始发送视频帧
 */
const startSendingFrames = () => {
  if (frameTimer) return
  // 每 200ms 发送一帧（5fps，降低带宽和计算压力）
  frameTimer = setInterval(() => {
    captureAndSendFrame()
  }, 200)
}

/**
 * 停止发送视频帧
 */
const stopSendingFrames = () => {
  if (frameTimer) {
    clearInterval(frameTimer)
    frameTimer = null
  }
}

const captureAndSendFrame = async () => {
  // 确保 Socket 已连接且处于活动状态
  if (!socket || !socket.connected) return

  const videoEl = await getNativeVideoElement()
  // 视频至少要有一帧数据（readyState >= 2）
  if (!videoEl || videoEl.readyState < 2) return

  try {
    // 限制帧尺寸，避免过大导致传输卡顿
    const targetWidth = 640
    const targetHeight = 480
    const canvas = document.createElement('canvas')
    canvas.width = targetWidth
    canvas.height = targetHeight
    const ctx = canvas.getContext('2d')
    ctx.drawImage(videoEl, 0, 0, targetWidth, targetHeight)

    // 修复：将Canvas转为Base64字符串（替代Blob，避免二进制协议解析错误）
    const base64Data = canvas.toDataURL('image/jpeg', 0.8)
    if (socket.connected) {
      socket.emit('frame_data', base64Data) // 改用frame_data事件名，避免和默认message冲突
      console.log('📤 发送视频帧（Base64）:', base64Data.length, '字符')
    }
  } catch (error) {
    console.error('捕获视频帧失败:', error)
  }
}

// ========== 摄像头相关逻辑 ==========
/**
 * 自动检查并请求摄像头权限
 */
const checkCameraAuth = async () => {
  // 检测浏览器兼容性
  if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
    showToast({ title: '浏览器不支持：无法访问摄像头，请升级Chrome/Edge后重试', duration: 3000 })
    hasCameraAuth.value = false
    return
  }

  try {
    // 请求前置摄像头流（关闭音频）
    const stream = await navigator.mediaDevices.getUserMedia({
      video: { facingMode: 'user', width: 640, height: 480 },
      audio: false
    })
    mediaStream = stream

    // 获取video元素并绑定流
    const videoEl = await getNativeVideoElement()
    if (!videoEl) {
      console.error('❌ 无法获取原生video元素')
      hasCameraAuth.value = false
      return
    }

    videoEl.srcObject = stream
    // 尝试自动播放（处理浏览器自动播放策略）
    try {
      await videoEl.play()
      console.log('✅ 摄像头画面自动播放成功')
      hasCameraAuth.value = true
      // 修复：调用正确的Socket.IO连接函数（原调用的connectWebSocket不存在）
      connectSocketIO()
    } catch (playErr) {
      console.warn('⚠️ 自动播放失败，需用户交互触发', playErr)
      showToast({ title: '请点击视频画面开始播放' })
      hasCameraAuth.value = true
      // 绑定一次性点击播放事件
      videoEl.addEventListener('click', () => {
        videoEl.play().catch(e => console.warn('手动播放失败:', e))
        // 修复：调用正确的Socket.IO连接函数
        connectSocketIO()
      }, { once: true })
    }
  } catch (err) {
    hasCameraAuth.value = false
    // 分类处理错误
    if (err.name === 'NotAllowedError') {
      showToast({ title: '请授权摄像头权限' })
    } else if (err.name === 'NotFoundError') {
      showToast({ title: '未检测到摄像头设备' })
    } else {
      console.error('❌ 摄像头请求失败：', err)
      showToast({ title: '摄像头初始化失败' })
    }
  }
}

/**
 * 手动请求摄像头权限（按钮触发）
 */
const requestCameraAuth = async () => {
  // 显示加载提示
  const loading = document.createElement('div')
  loading.style.cssText = `
    position: fixed;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    background: rgba(0,0,0,0.5);
    color: #fff;
    display: flex;
    justify-content: center;
    align-items: center;
    font-size: 16px;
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
      console.error('❌ 无法获取原生video元素')
      showToast({ title: '视频元素加载失败' })
      hasCameraAuth.value = false
      return
    }

    videoEl.srcObject = stream
    await videoEl.play()
    hasCameraAuth.value = true
    showToast({ title: '摄像头授权成功' })
    // 修复：调用正确的Socket.IO连接函数
    connectSocketIO()
  } catch (err) {
    hasCameraAuth.value = false
    if (err.name === 'NotAllowedError') {
      alert('权限被拒绝\n请点击浏览器地址栏左侧的「锁」图标 → 开启摄像头权限后重试')
    } else if (err.name === 'NotFoundError') {
      showToast({ title: '未检测到摄像头设备' })
    } else {
      console.error('❌ 手动请求摄像头失败：', err)
      showToast({ title: '摄像头授权失败' })
    }
  } finally {
    // 移除加载提示
    document.body.removeChild(loading)
  }
}

// ========== 数据模拟逻辑 ==========
/**
 * 启动疼痛指数和波形数据模拟
 */
const startDataSimulation = () => {
  simulationTimer = setInterval(() => {
    // 有后端疼痛评分时，不再模拟疼痛指数（避免覆盖）
    if (!poseResult.value?.data?.pain_score) {
      painLevel.value = Math.max(0, Math.min(10, painLevel.value + (Math.random() - 0.5) * 0.8))
    }
    // 肌电信号波动
    emgData.value = emgData.value.map(v => Math.max(0, Math.min(100, v + (Math.random() - 0.5) * 10)))
    // 心电信号波动
    ecgData.value = ecgData.value.map(v => Math.max(0, Math.min(100, v + (Math.random() - 0.5) * 10)))
  }, 1000)
}

/**
 * 获取疼痛等级文字描述
 * @returns {string} 轻度/中度/重度
 */
const getPainLevelText = () => {
  if (painLevel.value < 3) return '轻度'
  if (painLevel.value < 7) return '中度'
  return '重度'
}

/**
 * 手动刷新波形数据
 */
const refreshData = () => {
  emgData.value = Array.from({ length: 20 }, () => Math.random() * 100)
  ecgData.value = Array.from({ length: 20 }, () => Math.random() * 100)
  showToast({ title: '数据已刷新' })
}

// ========== 登录/退出逻辑 ==========
const logout = async () => {
  const res = await showModal({
    title: '确认退出',
    content: '退出后将断开监测连接'
  })
  if (res.confirm) {
    // 修复：清理所有资源（调用正确的断开函数）
    stopSendingFrames()
    disconnectSocketIO()
    // 释放摄像头资源
    if (mediaStream) mediaStream.getTracks().forEach(track => track.stop())
    // 清空用户状态
    if (userStore.logout) userStore.logout()
    // 跳转到登录页
    redirectTo({ url: '/' })
  }
}

/**
 * 显示患者ID提示
 */
const showUserInfo = () => {
  showToast({ title: `患者ID：${userStore.patientId || '未登录'}` })
}

// ========== 生命周期钩子 ==========
/**
 * 页面挂载时初始化
 */
onMounted(async () => {
  // 登录校验：未登录则跳转到登录页
  if (!userStore.patientId) {
    showToast({ title: '请先登录' })
    redirectTo({ url: '/' }) // 修复：跳转到首页，避免不存在的/index/index路径
    return
  }
  
  // 延迟执行，确保DOM完全渲染
  await nextTick()
  setTimeout(() => {
    checkCameraAuth()
  }, 100)
  
  // 启动数据模拟
  startDataSimulation()
})

/**
 * 页面卸载时释放资源
 */
onBeforeUnmount(() => {
  // 清除定时器
  clearInterval(simulationTimer)
  // 修复：清理所有资源（调用正确的断开函数）
  stopSendingFrames()
  disconnectSocketIO()
  // 释放摄像头流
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