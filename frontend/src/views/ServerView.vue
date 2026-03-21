<template>
  <div class="server-dashboard">
    <!-- 顶部导航 -->
    <div class="header">
      <span class="title">在线患者列表</span>
      <button class="refresh-btn" @click="refreshList">刷新</button>
    </div>

    <!-- 筛选按钮组：按疼痛等级筛选 -->
    <div class="filter-group">
      <button 
        class="filter-btn" 
        :class="{ active: activeFilter === 'all' }"
        @click="changeFilter('all')"
      >
        全部患者
      </button>
      <button 
        class="filter-btn" 
        :class="{ active: activeFilter === 'mild' }"
        @click="changeFilter('mild')"
      >
        轻度疼痛(0-3)
      </button>
      <button 
        class="filter-btn" 
        :class="{ active: activeFilter === 'moderate' }"
        @click="changeFilter('moderate')"
      >
        中度疼痛(3-7)
      </button>
      <button 
        class="filter-btn" 
        :class="{ active: activeFilter === 'severe' }"
        @click="changeFilter('severe')"
      >
        重度疼痛(≥7)
      </button>
    </div>

    <!-- 加载状态 -->
    <div class="loading" v-if="isLoading">
      <span>加载患者数据中...</span>
    </div>

    <!-- 空数据状态 -->
    <div class="empty" v-else-if="filteredPatientList?.length === 0">
      <span class="empty-text">暂无符合条件的患者</span>
    </div>

    <!-- 筛选后的患者列表 -->
    <div class="patient-list" v-else>
      <div 
        class="patient-card" 
        v-for="p in filteredPatientList" 
        :key="p.id"
      >
        <!-- 患者基础信息 -->
        <div class="patient-header" @click="togglePainHistory(p.id)">
          <div class="name-status">
            <span 
              class="patient-name" 
              :class="{ severe: p.lastPainLevel >= 7 }"
            >
              {{ p.name }}
            </span>
            <div class="status-tag" :class="p.online ? 'online' : 'offline'">
              {{ p.online ? '在线' : '离线' }}
            </div>
          </div>
          <div class="pain-current">
            <span class="pain-label">当前疼痛指数：</span>
            <span class="pain-value" :class="getPainLevelClass(p.lastPainLevel)">
              {{ p.lastPainLevel }}
            </span>
          </div>
          <!-- 替换uni-icons为Font Awesome箭头图标 -->
          <i 
            class="fa fa-chevron-down" 
            style="font-size: 18px; color: #999; transition: transform 0.2s;"
            :style="{ transform: isShowHistory[p.id] ? 'rotate(180deg)' : 'rotate(0)' }"
          ></i>
        </div>

        <!-- 疼痛等级变化（展开时显示） -->
        <div class="pain-history" v-if="isShowHistory[p.id]">
          <span class="history-title">疼痛等级变化（近10分钟）</span>
          
          <!-- 疼痛趋势图表（连接式柱状图+趋势线） -->
          <div class="pain-chart">
            <!-- 基准线 -->
            <div class="chart-base-line"></div>
            
            <!-- 渲染连接式柱状条（无间隙） -->
            <div 
              class="chart-bar" 
              v-for="(value, index) in p.painHistory" 
              :key="`bar-${index}`"
              :style="{ 
                left: `${index * 10}%`, 
                width: `10%`,
                height: `${value / 10 * 100}%`,
                bottom: '0',
                backgroundColor: getPainLevelColor(value),
                opacity: 0.7
              }"
              :title="`${index + 1}分钟前：${value}`"
            >
              <span class="bar-value">{{ value.toFixed(1) }}</span>
            </div>
            
            <!-- 趋势线（连接柱状图顶部中点） -->
            <svg class="trend-line" width="100%" height="100%" style="position: absolute; top: 0; left: 0; z-index: 3;">
              <polyline 
                :points="getTrendLinePoints(p.painHistory)"
                fill="none" 
                stroke="#007AFF" 
                stroke-width="2"
                stroke-linecap="round"
                stroke-linejoin="round"
              />
            </svg>
          </div>

          <!-- 历史数据详情 -->
          <div class="history-data">
            <span class="data-item" v-for="(value, index) in p.painHistory" :key="index">
              {{ index + 1 }}分钟前：{{ value }}
            </span>
          </div>
        </div>
      </div>
    </div>

    <!-- 退出按钮 -->
    <div class="btn-group">
      <button @click="logout" class="logout-btn">退出登录</button>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user' 

// 初始化核心对象
const router = useRouter()
const userStore = useUserStore()

// 核心状态
const patientList = ref([])
const isLoading = ref(false)
const activeFilter = ref('all')
const isShowHistory = reactive({})

/**
 * 自定义Toast提示
 */
const showToast = (options) => {
  const toast = document.createElement('div')
  toast.style.cssText = `
    position: fixed;
    top: 50%;
    left: 50%;
    transform: translate(-50%, -50%);
    padding: 8px 16px;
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
 * 自定义Modal弹窗
 */
const showModal = (options) => {
  return new Promise((resolve) => {
    const result = confirm(`${options.title}\n${options.content}`)
    resolve({ confirm: result, cancel: !result })
  })
}

/**
 * 获取患者列表数据
 */
const fetchPatients = async () => {
  try {
    isLoading.value = true
    await new Promise(resolve => setTimeout(resolve, 800))
    
    // 模拟患者数据
    patientList.value = [
      { 
        id: '001', 
        name: 'patient001', 
        online: true, 
        lastPainLevel: 3,
        updateTime: '刚刚',
        painHistory: [2.5, 2.8, 3.0, 2.9, 3.1, 2.7, 3.0, 2.8, 2.9, 3.0]
      },
      { 
        id: '002', 
        name: 'patient002', 
        online: false, 
        lastPainLevel: 0,
        updateTime: '10分钟前',
        painHistory: [0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
      },
      { 
        id: '003', 
        name: 'patient003', 
        online: true, 
        lastPainLevel: 7,
        updateTime: '3分钟前',
        painHistory: [5.0, 5.5, 6.0, 6.5, 7.0, 7.2, 7.0, 6.8, 7.0, 7.0]
      },
      { 
        id: '004', 
        name: 'patient004', 
        online: true, 
        lastPainLevel: 8.5,
        updateTime: '1分钟前',
        painHistory: [6.0, 6.5, 7.0, 7.5, 8.0, 8.5, 8.3, 8.5, 8.4, 8.5]
      }
    ]

    // 初始化展开状态
    patientList.value.forEach(p => {
      isShowHistory[p.id] = false
    })
  } catch (err) {
    console.error('获取患者列表失败:', err)
    showToast({
      title: '数据加载失败',
      icon: 'none',
      duration: 2000
    })
    patientList.value = []
  } finally {
    isLoading.value = false
  }
}

// 页面挂载时加载数据
onMounted(() => {
  fetchPatients()
})

// 筛选逻辑
const filteredPatientList = computed(() => {
  if (!patientList.value) return []
  switch (activeFilter.value) {
    case 'mild':
      return patientList.value.filter(p => p.lastPainLevel >= 0 && p.lastPainLevel < 3)
    case 'moderate':
      return patientList.value.filter(p => p.lastPainLevel >= 3 && p.lastPainLevel < 7)
    case 'severe':
      return patientList.value.filter(p => p.lastPainLevel >= 7)
    default:
      return patientList.value
  }
})

// 切换筛选
const changeFilter = (type) => {
  activeFilter.value = type
}

// 展开/收起疼痛历史
const togglePainHistory = (patientId) => {
  isShowHistory[patientId] = !isShowHistory[patientId]
}

// 疼痛等级样式/颜色映射
const getPainLevelClass = (level) => {
  if (level < 3) return 'mild'
  if (level < 7) return 'moderate'
  return 'severe'
}

const getPainLevelColor = (level) => {
  if (level < 3) return '#4CAF50'
  if (level < 7) return '#FFC107'
  return '#F44336'
}

// 计算趋势线点坐标
const getTrendLinePoints = (painHistory) => {
  if (!painHistory || painHistory.length === 0) return ''
  
  const points = painHistory.map((value, index) => {
    // x坐标：每个柱状图的中心点 (index * 10% + 5%)
    // y坐标：从底部到顶部的距离 (100% - value/10*100%)
    const x = index * 10 + 5
    const y = 100 - (value / 10 * 100)
    return `${x}%,${y}%`
  })
  
  return points.join(' ')
}

// 刷新列表
const refreshList = () => {
  fetchPatients()
}

// 退出登录
const logout = async () => {
  const res = await showModal({
    title: '确认退出',
    content: '退出后将断开监测连接'
  })
  if (res.confirm) {
    userStore.logout()
    router.push('/')
  }
}
</script>

<style scoped>
/* 基础样式（不变） */
.server-dashboard {
  min-height: 100vh;
  background-color: #F5F7FA;
  padding: 0 20px;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  box-sizing: border-box;
}

.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px 0;
  border-bottom: 1px solid #EEEEEE;
  margin-bottom: 20px;
}

.title {
  font-size: 16px;
  font-weight: 600;
  color: #1A1A1A;
}

.refresh-btn {
  padding: 8px 16px;
  background-color: #007AFF;
  color: #FFFFFF;
  border: none;
  border-radius: 20px;
  font-size: 12px;
  cursor: pointer;
  transition: background 0.2s;
}

.refresh-btn:hover {
  background-color: #0066cc;
}

.filter-group {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin-bottom: 20px;
}

.filter-btn {
  padding: 10px 15px;
  background-color: #F5F5F5;
  color: #666;
  border: none;
  border-radius: 20px;
  font-size: 12px;
  cursor: pointer;
  transition: background 0.2s;
}

.filter-btn.active {
  background-color: #007AFF;
  color: #FFFFFF;
}

.loading, .empty {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 200px;
  font-size: 14px;
  color: #666666;
}

.patient-list {
  display: flex;
  flex-direction: column;
  gap: 15px;
  flex: 1;
  margin-bottom: 20px;
}

.patient-card {
  background-color: #FFFFFF;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
  overflow: hidden;
}

.patient-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 20px;
  cursor: pointer;
}

.name-status {
  display: flex;
  align-items: center;
  gap: 10px;
}

.patient-name {
  font-size: 15px;
  font-weight: 500;
  color: #1A1A1A;
}

.patient-name.severe {
  color: #F44336;
  font-weight: 600;
}

.status-tag {
  padding: 4px 12px;
  border-radius: 12px;
  font-size: 10px;
}

.status-tag.online {
  background-color: #E8F5E9;
  color: #4CAF50;
}

.status-tag.offline {
  background-color: #F5F5F5;
  color: #999999;
}

.pain-current {
  display: flex;
  align-items: center;
  gap: 5px;
}

.pain-label {
  font-size: 12px;
  color: #666666;
}

.pain-value {
  font-size: 14px;
  font-weight: 600;
}

.pain-value.mild { color: #4CAF50; }
.pain-value.moderate { color: #FFC107; }
.pain-value.severe { color: #F44336; }

.pain-history {
  padding: 0 20px 20px;
  border-top: 1px solid #F0F0F0;
}

.history-title {
  font-size: 12px;
  color: #666;
  display: block;
  margin-bottom: 15px;
}

/* 关键修改：疼痛图表样式（柱状图） */
.pain-chart {
  position: relative;
  height: 150px;
  width: 100%;
  background-color: #F9F9F9;
  border-radius: 8px;
  margin-bottom: 15px;
  overflow: hidden;
}

/* 基准线 */
.chart-base-line {
  position: absolute;
  left: 0;
  bottom: 0;
  width: 100%;
  height: 1px;
  background-color: #E0E0E0;
  z-index: 1;
}

/* 柱状条样式 */
.chart-bar {
  position: absolute;
  z-index: 2;
  border-radius: 4px 4px 0 0;
  transition: height 0.3s ease, background-color 0.3s ease;
  transform: translateX(-50%);
  display: flex;
  align-items: flex-end;
  justify-content: center;
  min-height: 4px;
}

/* 柱状条数值标签 */
.chart-bar .bar-value {
  position: absolute;
  top: -20px;
  font-size: 10px;
  color: #666;
  font-weight: 500;
  white-space: nowrap;
}

.history-data {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
}

.data-item {
  font-size: 11px;
  color: #999;
  background-color: #F5F5F5;
  padding: 5px 10px;
  border-radius: 8px;
}

/* 退出按钮样式 */
.btn-group {
  margin: 20px 0;
  display: flex;
  justify-content: center;
}

.logout-btn {
  padding: 10px 30px;
  background: #f5f5f5 !important;
  color: #666 !important;
  border: none;
  border-radius: 20px;
  font-size: 12px;
  cursor: pointer;
  transition: background 0.2s;
}

.logout-btn:hover {
  background: #e5e5e5 !important;
}
</style>
