<template>
  <div class="server-layout">
    <!-- 左侧导航栏 -->
    <aside class="sidebar">
      <div class="logo">
        <div class="logo-icon">+</div>
        <span class="logo-text">EGF CLIENT</span>
      </div>
      
      <nav class="nav-menu">
        <div 
          v-for="item in menuItems" 
          :key="item.id" 
          class="nav-item" 
          :class="{ active: currentTab === item.id }"
          @click="currentTab = item.id"
        >
          <i :class="['fa', item.icon]"></i>
          <span>{{ item.name }}</span>
        </div>
      </nav>

      <div class="sidebar-footer" @click="logout">
        <i class="fa fa-sign-out"></i>
        <span>退出系统</span>
      </div>
    </aside>

    <!-- 右侧主内容区 -->
    <main class="main-content">
      <!-- 顶部功能头 -->
      <header class="top-header">
        <div class="search-bar">
          <i class="fa fa-search"></i>
          <input type="text" placeholder="搜索监测记录或报告..." />
        </div>
        <div class="user-info">
          <i class="fa fa-bell-o notification"></i>
          <div class="avatar">MD</div>
          <span class="username">医生 ID: {{ userStore.patientId || '未登录' }}</span>
        </div>
      </header>

      <div class="page-container">
        
        <!-- 1. 工作台页面 -->
        <section v-if="currentTab === 'dashboard'" class="dashboard-view">
          <section class="welcome-section">
            <h2>工作台 👋</h2>
            <p>欢迎回来，您可以快速管理病例或启动新的疼痛检测任务。</p>
            
            <div class="quick-actions">
              <div class="action-card" @click="currentTab = 'patients'">
                <i class="fa fa-user-plus"></i>
                <span>新增病例</span>
              </div>
              <div class="action-card primary" @click="currentTab = 'detection'">
                <i class="fa fa-play-circle"></i>
                <span>发起检测</span>
              </div>
            </div>

            <div class="stat-cards">
              <div class="stat-card">
                <span class="stat-label">管理患者数</span>
                <span class="stat-value">{{ patientList.length }}</span>
              </div>
              <div class="stat-card">
                <span class="stat-label">今日已检测</span>
                <span class="stat-value">12</span>
              </div>
            </div>
          </section>
        </section>

        <!-- 2. 病例管理页面 (参考 Server 端逻辑) -->
        <section v-else-if="currentTab === 'patients'" class="patients-view">
          <div class="page-header">
            <h2 class="page-title">病人管理</h2>
            <button class="add-case-btn" @click="currentTab = 'dashboard'">
              <i class="fa fa-plus"></i> 新建病例
            </button>
          </div>

          <div class="table-card">
            <table class="case-table">
              <thead>
                <tr>
                  <th>患者姓名</th>
                  <th>监测状态</th>
                  <th>最后更新</th>
                  <th style="text-align: right;">操作</th>
                </tr>
              </thead>
              <tbody>
                <template v-for="p in patientList" :key="p.id">
                  <tr class="case-row" :class="{ 'is-active': isShowHistory[p.id] }">
                    <td class="patient-name-cell">{{ p.name }}</td>
                    <td>
                      <span :class="['status-tag', p.online ? 'online' : 'offline']">
                        {{ p.online ? '正在监测' : '已离线' }}
                      </span>
                    </td>
                    <td class="text-time">{{ p.updateTime }}</td>
                    <td class="action-cell">
                      <div class="op-wrapper">
                        <button class="btn-text-danger" @click="handleDeleteUser(p.name)">删除</button>
                        <div class="divider"></div>
                        <div class="detail-trigger" @click="togglePainHistory(p.id)">
                          <span class="view-detail">历史趋势</span>
                          <i class="fa fa-chevron-right expand-icon" :class="{ 'rotated': isShowHistory[p.id] }"></i>
                        </div>
                      </div>
                    </td>
                  </tr>
                  <!-- 趋势图展示 -->
                  <tr v-if="isShowHistory[p.id]" class="detail-row">
                    <td colspan="4">
                      <div class="detail-container">
                        <div class="pain-chart-wrapper">
                          <div v-for="(val, i) in p.painHistory" :key="i" 
                               class="mini-bar" 
                               :style="{ height: (val*10) + '%', backgroundColor: getPainLevelColor(val) }">
                          </div>
                        </div>
                      </div>
                    </td>
                  </tr>
                </template>
              </tbody>
            </table>
          </div>
        </section>

        <!-- 3. 发起检测页面 -->
        <section v-else-if="currentTab === 'detection'" class="detection-view">
          <!-- 实时疼痛监测头部设计 -->
          <section class="welcome-section">
            <h2>实时疼痛监测 👋</h2>
            <p>当前监测状态：<span :class="poseResult?.code === 200 ? 'text-green' : 'text-gray'">{{ poseResult?.code === 200 ? '正在分析' : '待机中' }}</span></p>
            
            <div class="stat-cards">
              <!-- 疼痛指数预测卡片 -->
              <div class="stat-card">
                <span class="stat-label">当前疼痛指数预测</span>
                <div class="pain-value-row">
                  <span class="stat-value" :style="{ color: getPainColor() }">{{ painLevel.toFixed(1) }}</span>
                  <span class="pain-unit">/ 10.0</span>
                  <span :class="['pain-badge', getPainLevelClass()]">{{ getPainLevelText() }}</span>
                </div>
                <!-- 进度条 -->
                <div class="progress-track">
                  <div class="progress-fill" :style="{ width: `${painLevel * 10}%`, background: getPainColor() }"></div>
                </div>
              </div>

              <!-- 特征识别统计卡片 -->
              <div class="stat-card">
                <span class="stat-label">捕捉特征点</span>
                <span class="stat-value">{{ poseResult?.data?.keypoints?.length || 0 }} <small>pts</small></span>
              </div>
            </div>
          </section>

          <!-- 数据上传与分析区 -->
          <div class="monitoring-grid">
            <!-- 视频分析 -->
            <div class="data-table-container module-card">
              <div class="card-header-flex">
                <h3 class="card-title"><i class="fa fa-video-camera"></i> 视频分析窗口</h3>
                <button class="primary-btn-sm" @click="$refs.videoFileInput.click()">
                  <i class="fa fa-upload"></i> 上传视频
                </button>
                <input type="file" ref="videoFileInput" hidden accept="video/*" @change="handleVideoUpload">
              </div>
              <div class="video-container">
                <div v-if="!videoUrl" class="empty-state-placeholder">
                  <i class="fa fa-file-video-o"></i>
                  <p>请上传患者监控视频以进行姿态检测</p>
                </div>
                <video v-else ref="videoPlayer" :src="videoUrl" controls class="main-video-player"></video>
              </div>
            </div>

            <!-- 信号监测区 -->
            <div class="waveform-section">
              <!-- GSR -->
              <div class="data-table-container module-card">
                <div class="card-header-flex">
                  <h3 class="card-title"><i class="fa fa-bolt"></i> 皮肤电信号 (GSR)</h3>
                  <button class="text-btn" @click="$refs.gsrFileInput.click()">上传 GSR</button>
                  <input type="file" ref="gsrFileInput" hidden accept=".csv,.xlsx,.xls" @change="handleGsrUpload">
                </div>
                <div class="chart-wrapper">
                  <div v-if="!hasGsrData" class="empty-state-placeholder sm">
                    <i class="fa fa-line-chart"></i>
                  </div>
                  <canvas id="gsrChart" :class="{ 'hidden': !hasGsrData }"></canvas>
                </div>
              </div>

              <!-- ECG -->
              <div class="data-table-container module-card">
                <div class="card-header-flex">
                  <h3 class="card-title"><i class="fa fa-heartbeat"></i> 心电信号 (ECG)</h3>
                  <button class="text-btn" @click="$refs.ecgFileInput.click()">上传 ECG</button>
                  <input type="file" ref="ecgFileInput" hidden accept=".csv,.xlsx,.xls" @change="handleEcgUpload">
                </div>
                <div class="chart-wrapper">
                  <div v-if="!hasEcgData" class="empty-state-placeholder sm">
                    <i class="fa fa-area-chart"></i>
                  </div>
                  <canvas id="ecgChart" :class="{ 'hidden': !hasEcgData }"></canvas>
                </div>
              </div>
            </div>
          </div>
        </section>
        
      </div>
    </main>
  </div>
</template>

<script setup>
import { ref, reactive, nextTick, onMounted, onBeforeUnmount } from 'vue'
import { useUserStore } from '@/stores/user'
import { useRouter } from 'vue-router'
import * as XLSX from 'xlsx'
import Chart from 'chart.js/auto'

const userStore = useUserStore()
const router = useRouter()

// 基础状态
const currentTab = ref('dashboard')
const menuItems = [
  { id: 'dashboard', name: '工作台', icon: 'fa-th-large' },
  { id: 'patients', name: '病人管理', icon: 'fa-user-md' },
  { id: 'detection', name: '发起检测', icon: 'fa-heartbeat' }
]

// 疼痛分析相关状态
const painLevel = ref(0.0)
const poseResult = ref({ code: 0, data: { keypoints: [] } })
const videoUrl = ref(null)
const hasGsrData = ref(false)
const hasEcgData = ref(false)

let socket = null
let frameTimer = null
let ecgChartInstance = null
let gsrChartInstance = null
// 引用模板元素
const videoFileInput = ref(null)
const ecgFileInput = ref(null)
const gsrFileInput = ref(null)


// 模拟病例列表
const patientList = ref([
  { id: '001', name: '张三', online: true, updateTime: '刚刚', painHistory: [2, 3, 5] },
  { id: '002', name: '李四', online: false, updateTime: '1小时前', painHistory: [1, 2, 2] }
])
const isShowHistory = reactive({})

// 疼痛显示逻辑助手
const getPainColor = () => {
  if (painLevel.value >= 7) return '#ef4444' // 高
  if (painLevel.value >= 3) return '#f59e0b' // 中
  return '#10b981' // 低
}
const getPainLevelText = () => {
  if (painLevel.value >= 7) return '重度疼痛'
  if (painLevel.value >= 3) return '中度疼痛'
  return '轻微/无感'
}
const getPainLevelClass = () => {
  if (painLevel.value >= 7) return 'danger'
  if (painLevel.value >= 3) return 'warning'
  return 'success'
}


let charts = { ecg: null, gsr: null }

const initChart = (id, label, data, color) => {
  const ctx = document.getElementById(id).getContext('2d')
  if (charts[id]) charts[id].destroy()
  charts[id] = new Chart(ctx, {
    type: 'line',
    data: {
      labels: data.map((_, i) => i),
      datasets: [{ label, data, borderColor: color, fill: false, tension: 0.2, pointRadius: 0 }]
    },
    options: { responsive: true, maintainAspectRatio: false }
  })
}

// 视频上传
const handleVideoUpload = (e) => {
  const file = e.target.files[0];
  if (!file) return;
  if (videoUrl.value) URL.revokeObjectURL(videoUrl.value);
  videoUrl.value = URL.createObjectURL(file);
  showToast({ title: '视频已载入' });
};

// 信号解析与绘图
const createLineChart = (canvasId, label, data, color) => {
  const ctx = document.getElementById(canvasId).getContext('2d');
  return new Chart(ctx, {
    type: 'line',
    data: {
      labels: Array.from({ length: data.length }, (_, i) => i),
      datasets: [{
        label, data, borderColor: color, borderWidth: 1.5, pointRadius: 0, fill: false, tension: 0.1
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      scales: { x: { display: false }, y: { beginAtZero: false } },
      plugins: { legend: { display: false } }
    }
  });
}

const handleGsrUpload = async (e) => {
  const file = e.target.files[0];
  if (!file) return;
  try {
    const data = await file.arrayBuffer();
    const workbook = XLSX.read(data);
    const worksheet = workbook.Sheets[workbook.SheetNames[0]];
    const jsonData = XLSX.utils.sheet_to_json(worksheet);
    const values = jsonData.map(row => row.gsr || row.Gsr || row.GSR || Object.values(row)[0]).filter(v => !isNaN(parseFloat(v)));
    if (values.length > 0) {
      hasGsrData.value = true;
      await nextTick();
      if (gsrChartInstance) gsrChartInstance.destroy();
      gsrChartInstance = createLineChart('gsrChart', 'GSR', values, '#0052D9');
      showToast({ title: 'GSR 数据同步成功' });
    }
  } catch (err) { showToast({ title: '格式错误' }); }
}


const handleEcgUpload = async (e) => {
  const file = e.target.files[0];
  if (!file) return;
  try {
    const data = await file.arrayBuffer();
    const workbook = XLSX.read(data);
    const worksheet = workbook.Sheets[workbook.SheetNames[0]];
    const jsonData = XLSX.utils.sheet_to_json(worksheet);
    const values = jsonData.map(row => row.ecg || row.Ecg || row.ECG || Object.values(row)[0]).filter(v => !isNaN(parseFloat(v)));
    if (values.length > 0) {
      hasEcgData.value = true;
      await nextTick();
      if (ecgChartInstance) ecgChartInstance.destroy();
      ecgChartInstance = createLineChart('ecgChart', 'ECG', values, '#ef4444');
      showToast({ title: 'ECG 数据同步成功' });
    }
  } catch (err) { showToast({ title: '格式错误' }); }
}

// 数据重置
const refreshData = () => {
  if (videoUrl.value) URL.revokeObjectURL(videoUrl.value);
  videoUrl.value = null;
  hasEcgData.value = false;
  hasGsrData.value = false;
  painLevel.value = 0;
  if (ecgChartInstance) ecgChartInstance.destroy();
  if (gsrChartInstance) gsrChartInstance.destroy();
  showToast({ title: '监测数据已清空' });
}

const showUserInfo = () => {
  alert(`当前登录患者ID: ${userStore.patientId}`);
}

const showToast = (options) => {
  console.log("Toast:", options.title);
}


onBeforeUnmount(() => {
  if (videoUrl.value) URL.revokeObjectURL(videoUrl.value);
  if (ecgChartInstance) ecgChartInstance.destroy();
  if (gsrChartInstance) gsrChartInstance.destroy();
})

const logout = () => { if(confirm('退出系统？')) router.push('/') }
const togglePainHistory = (id) => isShowHistory[id] = !isShowHistory[id]
</script>

<style scoped>
/* 继承 Server 端的布局风格 */
.server-layout { display: flex; height: 100vh; background: #f8fafc; font-family: 'Inter', sans-serif; }
.sidebar { width: 240px; background: #fff; border-right: 1px solid #e2e8f0; display: flex; flex-direction: column; padding: 1.5rem 0; }
.logo { padding: 0 1.5rem 2rem; display: flex; align-items: center; gap: 10px; color: #0052D9; font-weight: bold; }
.logo-icon { background: #0052D9; color: white; width: 30px; height: 30px; border-radius: 6px; display: flex; align-items: center; justify-content: center; }

.nav-item { padding: 0.8rem 1.5rem; display: flex; align-items: center; gap: 12px; cursor: pointer; color: #64748b; }
.nav-item.active { background: #eff6ff; color: #0052D9; border-right: 3px solid #0052D9; font-weight: 600; }

.nav-menu {
  flex: 1;                /* 自动撑开，占据所有剩余空间 */
  display: flex;
  flex-direction: column;
}
.sidebar-footer {
  padding: 1rem 1.5rem;
  border-top: 1px solid #f1f5f9;
  color: #94a3b8;
  cursor: pointer;
}

.main-content { flex: 1; display: flex; flex-direction: column; overflow: hidden; }
.top-header { height: 64px; background: #fff; border-bottom: 1px solid #e2e8f0; display: flex; align-items: center; justify-content: space-between; padding: 0 2rem; }
.page-container { padding: 2rem; overflow-y: auto; }
.search-bar {
  background: #f1f5f9;
  padding: 0.5rem 1rem;
  border-radius: 20px;
  display: flex;
  align-items: center;
  width: 300px;
}
.search-bar input {
  background: transparent;
  border: none;
  margin-left: 8px;
  outline: none;
  font-size: 0.9rem;
}
.user-info {
  display: flex;
  align-items: center;
  gap: 15px;
}
.avatar {
  width: 36px; height: 36px;
  background: #0052D9;
  color: white;
  border-radius: 50%;
  display: flex; align-items: center; justify-content: center;
  font-size: 0.75rem;
}

/* 工作台快捷按钮 */
.quick-actions { display: flex; gap: 20px; margin: 2rem 0; }
.action-card { flex: 1; padding: 2rem; background: #fff; border-radius: 12px; border: 1px solid #e2e8f0; display: flex; flex-direction: column; align-items: center; gap: 15px; cursor: pointer; transition: 0.2s; }
.action-card i { font-size: 2rem; color: #64748b; }
.action-card:hover { transform: translateY(-5px); box-shadow: 0 4px 12px rgba(0,0,0,0.05); }
.action-card.primary { background: #0052D9; color: white; }
.action-card.primary i { color: white; }

/* 病例表格样式 */
.table-card {
  background: white;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 1px 3px rgba(0,0,0,0.05);
  border: 1px solid #e2e8f0;
}
.case-table { width: 100%; border-collapse: collapse; }
.case-table th { background: #f8fafc; padding: 16px; text-align: left; color: #64748b; border-bottom: 1px solid #e2e8f0; }
.case-table td { padding: 16px; border-bottom: 1px solid #f1f5f9; }
.status-tag { padding: 4px 10px; border-radius: 4px; font-size: 12px; }
.status-tag.online { background: #dcfce7; color: #166534; }
.status-tag.offline { background: #f1f5f9; color: #64748b; }

/* 疼痛状态样式 */
.welcome-section { margin-bottom: 2rem; }
.text-green { color: #10b981; font-weight: bold; }
.text-gray { color: #94a3b8; }
.stat-cards { display: flex; gap: 20px; margin-top: 1.5rem; }
.stat-card { background: #fff; padding: 1.5rem; border-radius: 12px; border: 1px solid #e2e8f0; flex: 1; }
.stat-label { color: #64748b; font-size: 0.9rem; }
.pain-value-row { display: flex; align-items: baseline; gap: 8px; margin: 10px 0; }
.stat-value { font-size: 2rem; font-weight: 800; }
.pain-unit { color: #94a3b8; }
.pain-badge { padding: 4px 8px; border-radius: 6px; font-size: 12px; font-weight: bold; }
.pain-badge.success { background: #dcfce7; color: #166534; }
.pain-badge.warning { background: #fef3c7; color: #92400e; }
.pain-badge.danger { background: #fee2e2; color: #991b1b; }

/* 进度条 */
.progress-track { height: 8px; background: #f1f5f9; border-radius: 4px; overflow: hidden; margin-top: 10px; }
.progress-fill { height: 100%; transition: 0.5s ease; }

/* 检测网格与卡片 */
.monitoring-grid { display: grid; grid-template-columns: 1.6fr 1fr; gap: 24px; }
.module-card { background: white; border-radius: 12px; border: 1px solid #e2e8f0; padding: 1.5rem; }
.card-header-flex { display: flex; justify-content: space-between; align-items: center; margin-bottom: 1rem; }
.video-container { background: #0f172a; border-radius: 8px; aspect-ratio: 16/9; display: flex; align-items: center; justify-content: center; overflow: hidden; }
.empty-state-placeholder {
  height: 100%; display: flex; flex-direction: column; justify-content: center;
  align-items: center; color: #94a3b8; gap: 12px;
}
.empty-state-placeholder.sm { height: 120px; }
.main-video-player { width: 100%; height: 100%; }
.chart-wrapper { height: 150px; position: relative; }
.waveform-section { display: flex; flex-direction: column; gap: 20px; }
.hidden { display: none; }
canvas { width: 100% !important; height: 100% !important; }

/* 按钮样式 */
.add-case-btn { background: #fff; border: 1px solid #e2e8f0; padding: 10px 20px; border-radius: 20px; cursor: pointer; font-weight: 500; transition: 0.2s; }
.add-case-btn:hover { background: #f8fafc; border-color: #cbd5e0; } 

.primary-btn-sm {
  background: #0052D9; color: white; border: none; padding: 6px 12px;
  border-radius: 6px; cursor: pointer; font-size: 0.85rem;
}
.text-btn { background: transparent; border: none; color: #0052D9; cursor: pointer; font-weight: 500; }
.reset-btn-large {
  width: 100%; margin-top: 2rem; padding: 12px; background: white;
  border: 1px solid #e2e8f0; border-radius: 8px; color: #64748b;
  cursor: pointer; transition: 0.2s;
}
.reset-btn-large:hover { background: #fef2f2; color: #ef4444; border-color: #fee2e2; }


/* 其他通用样式 */
.stat-cards { display: flex; gap: 20px; margin-top: 1rem; }
.stat-card { background: #fff; padding: 1.5rem; border-radius: 12px; flex: 1; border: 1px solid #e2e8f0; }
.stat-value { display: block; font-size: 1.8rem; font-weight: bold; margin-top: 5px; color: #0052D9; }
.op-wrapper { display: flex; align-items: center; gap: 12px; justify-content: flex-end; }
.divider { width: 1px; height: 14px; background: #e2e8f0; }
.btn-text-danger { background: none; border: none; color: #ef4444; cursor: pointer; }
.detail-trigger { display: flex; align-items: center; gap: 5px; color: #0052D9; cursor: pointer; }
.pain-chart-wrapper { height: 60px; display: flex; align-items: flex-end; gap: 3px; }
.mini-bar { flex: 1; border-radius: 2px 2px 0 0; }
</style>