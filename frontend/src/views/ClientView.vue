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
          v-for="item in displayMenuItems" 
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
        <div class="user-info">
          <i class="fa fa-bell-o notification"></i>
          <div class="avatar">MD</div>
          <span class="username">医生 ID: {{ userStore.username || '未登录' }}</span>
        </div>
      </header>

      <div class="page-container">

        <!-- 1. 工作台页面 -->
        <section v-if="currentTab === 'dashboard'" class="dashboard-view">

          <div v-if="userStore.role === 'pending'" class="pending-notice">
    <div class="notice-card">
      <i class="fa fa-clock-o"></i>
      <h3>账号权限分配中</h3>
      <p>您的账号目前处于待分配状态，请联系管理员为您开通“医生”权限。</p>
      <button class="update-btn"  style="color: white;" @click="() => window.location.reload()">刷新状态</button>
    </div>
  </div>


<div v-else-if="userStore.role === 'client'"  class="dashboard-view">
          <section class="welcome-section">
            <h2>工作台 👋</h2>
            <p>欢迎回来，您可以快速管理病例或启动新的疼痛检测任务。</p>
            
            <div class="quick-actions">
              <div class="action-card" @click="currentTab = 'patients'">
                <i class="fa fa-user"></i>
                <span>查看病例</span>
              </div>
              <div class="action-card primary" @click="currentTab = 'detection'">
                <i class="fa fa-play-circle"></i>
                <span>发起检测</span>
              </div>
            </div>

            <div class="stat-cards">
              <div class="stat-card">
                <span class="stat-label">管理患者数</span>
                <span class="stat-value">{{ totalPatientsCount }}</span>
              </div>
              <div class="stat-card">
                <span class="stat-label">今日已检测</span>
                <span class="stat-value">12</span>
              </div>
            </div>
          </section>
         </div>
        </section>

  

        <!-- 病人管理视图 -->
<section v-else-if="currentTab === 'patients'" class="patients-view">
  <div class="breadcrumb">病人管理 > 病例列表</div>
  <div class="page-header">
    <h2 class="page-title">病人管理</h2>
    <button class="add-case-btn" @click="currentTab = 'detection'">
      <i class="fa fa-plus"></i> 新建病例
    </button>
  </div>

  <!-- 搜索筛选卡片 -->
  <div class="search-filter-card">
    <div class="search-row">
      <div class="input-group">
        <i class="fa fa-search"></i>
        <input type="text" placeholder="搜索病例编号、姓名..." class="filter-input" v-model="searchQuery" @keyup.enter="handleSearch"/>
      </div> 
      <div class="button-group">
        <button class="search-btn" @click="handleSearch">查询</button>
        <button class="reset-btn" @click="handleReset">重置</button>
      </div>
    </div>
  </div>

  <div class="table-card">
    <table class="case-table">
      <thead>
        <tr>
          <th>患者姓名</th>
          <th>患者状态</th>
          <th>最后更新时间</th>
          <th style="text-align: right;">操作</th>
        </tr>
      </thead>
      <tbody>
        <template v-for="p in filteredPatientList" :key="p.patient_id">
          <!-- 主信息行：点击整行触发详情展示 -->
          <tr class="case-row" :class="{ 'is-active': isShowHistory[p.patient_id] }" @click="togglePainHistory(p.patient_id)">
            <td class="patient-name-cell">
              <span>{{ p.patient_id }}</span>
            </td>
            <td>
              <span class="status-tag" :class="(p.total_result && p.total_result.length > 0 ? p.total_result[p.total_result.length - 1] : 0) >= 3 ? 'offline' : 'online'">
                最新结果: {{ p.total_result && p.total_result.length > 0 ? p.total_result[p.total_result.length - 1] : 0 }} 级
              </span>
            </td>
            <td class="text-time">
              {{ p.detect_time && p.detect_time.length > 0 ? p.detect_time[p.detect_time.length - 1] : '暂无检测记录' }}
            </td>
            <td class="action-cell">
              <div class="op-wrapper">
                <!-- .stop 阻止冒泡，防止触发整行的点击展开事件 -->
                <!-- <button class="btn-text-danger" @click.stop="handleDeleteUser(p.patient_id)">删除</button> -->
                <div class="divider"></div>
                <div class="detail-trigger">
                  <span class="view-detail">{{ isShowHistory[p.patient_id] ? '收起详情' : '查看详情' }}</span>
                  <i class="fa fa-chevron-right expand-icon" :class="{ 'rotated': isShowHistory[p.patient_id] }"></i>
                </div>
              </div>
            </td>
          </tr>

          <!-- 疼痛趋势折叠层 -->
          <tr v-if="isShowHistory[p.patient_id]" class="detail-row">
            <td colspan="4">
              <div class="detail-container">
                <div class="chart-header">
                  <i class="fa fa-line-chart"></i> 疼痛水平趋势 (历史监测)
                </div>
                <div class="pain-line-chart-wrapper">
                  <canvas :id="'painChart-' + p.patient_id"></canvas>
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
            <p>当前监测状态：
              <span :class="{
                'text-green': analysisStatus === 'analyzing',
                'text-blue': analysisStatus === 'finished',
                'text-gray': analysisStatus === 'idle'
              }">
                {{ 
                  analysisStatus === 'analyzing' ? '正在分析...' : 
                  analysisStatus === 'finished' ? '分析结束' : '待机中' 
                }}
              </span>
            </p>
            
            <div class="stat-cards">
              <!-- 疼痛指数预测卡片 -->
              <div class="stat-card">
                <span class="stat-label">当前疼痛指数预测</span>
                <div class="pain-value-row">
                  <span class="stat-value" :style="{ color: getPainColor() }">
                    {{ (painLevel !== undefined && painLevel !== null) ? Number(painLevel).toFixed(1) : '0.0' }}
                  </span>
                  <span class="pain-unit">/ 4.0</span>
                  <span :class="['pain-badge', getPainLevelClass()]">{{ getPainLevelText ? getPainLevelText() : '未检测' }}</span>
                </div>
                <!-- 进度条 -->
                <div class="progress-track">
                  <div class="progress-fill" :style="{ width: `${((painLevel || 0) / 4) * 100}%`, background: getPainColor() }"></div>
                </div>
              </div>

              <!-- 特征识别统计卡片 -->
              <div class="stat-card">
  <span class="stat-label">监测对象姓名</span>
  
  <div class="name-input-wrapper">
    <input 
      type="text" 
      v-model="targetPatientName" 
      :disabled="isNameLocked"
      placeholder="输入患者姓名"
      class="patient-name-input"
    />
  </div>
  
  <div class="name-action-buttons">
    <button 
      class="btn-confirm"
      @click="confirmPatientName" 
      :disabled="isNameLocked"
    >
      <i class="fa fa-check"></i> 确认
    </button>
    <button 
      class="btn-reset"
      @click="resetPatientName"
    >
      <i class="fa fa-refresh"></i> 重置
    </button>
  </div>
</div>
            </div>
          </section>

          <div class="analysis-control-bar">
  <div class="status-tip">
    <i class="fa fa-info-circle"></i>
    <span>请确保已上传视频、GSR（皮肤电）及 ECG（心电）数据以获得最准确的分析结果。</span>
  </div>
  <button 
    class="start-analysis-btn" 
    :disabled="!canStartAnalysis || isAnalyzing"
    @click="handleStartAnalysis"
  >
    <i :class="['fa', isAnalyzing ? 'fa-spinner fa-spin' : 'fa-magic']"></i>
    {{ isAnalyzing ? '正在深度分析中...' : '计算疼痛等级' }}
  </button>
</div>

<div class="monitoring-grid">
</div>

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
import { ref, reactive, nextTick, onMounted, onBeforeUnmount, computed } from 'vue'
import { useUserStore } from '@/stores/user'
import { useRouter } from 'vue-router'
import * as XLSX from 'xlsx'
import Chart from 'chart.js/auto'
import axios from 'axios'

const userStore = useUserStore()
const router = useRouter()

// 基础状态
const currentTab = ref('dashboard')
const menuItems = [
  { id: 'dashboard', name: '工作台', icon: 'fa-th-large' },
  { id: 'patients', name: '病人管理', icon: 'fa-user-md' },
  { id: 'detection', name: '发起检测', icon: 'fa-heartbeat' }
]

const displayMenuItems = computed(() => {
  // 如果是待分配状态，只返回“工作台”这一项
  if (userStore.role === 'pending') {
    return menuItems.filter(item => item.id === 'dashboard')
  }
  // 否则返回全部（即 client 状态）
  return menuItems
})

const patientList = ref([])
const totalPatientsCount = ref(0)
const searchQuery = ref('') // 用于绑定搜索框输入
const activeSearch = ref('') // 实际生效的搜索关键词

// 疼痛分析相关状态
const painLevel = ref(0.0)
const poseResult = ref({ code: 0, data: { keypoints: [] } })
const analysisStatus = ref('idle') // 可选值：'idle' (待机)、'analyzing' (分析中)、'finished' (分析结束)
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
// const filterOptions = [
//   { key: 'all', label: '全部患者' },
//   { key: 'mild', label: '轻度 (0-3)' },
//   { key: 'moderate', label: '中度 (3-7)' },
//   { key: 'severe', label: '重度 (≥7)' }
// ]
// 筛选逻辑
// const filteredPatientList = computed(() => {
//   if (!patientList.value) return []
//   switch (activeFilter.value) {
//     case 'mild':
//       return patientList.value.filter(p => p.lastPainLevel >= 0 && p.lastPainLevel < 3)
//     case 'moderate':
//       return patientList.value.filter(p => p.lastPainLevel >= 3 && p.lastPainLevel < 7)
//     case 'severe':
//       return patientList.value.filter(p => p.lastPainLevel >= 7)
//     default:
//       return patientList.value
//   }
// })

// 病人筛选逻辑
const filteredPatientList = computed(() => {
  if (!patientList.value) return []
  
  // 根据搜索关键词过滤 (支持 ID 或 姓名)
  let result = patientList.value.filter(p => {
    const searchLower = activeSearch.value.trim().toLowerCase()
    return p.patient_id.toLowerCase().includes(searchLower)
  })

  return result
})
// --- 添加按钮处理函数 ---
const handleSearch = () => {
  activeSearch.value = searchQuery.value // 只有点击查询时才触发实际过滤
}

const handleReset = () => {
  searchQuery.value = ''
  activeSearch.value = '' // 清空后自动回到原界面
}


const currentDate = new Date().toLocaleDateString('zh-CN', { year: 'numeric', month: 'long', day: 'numeric' })

// 计算属性
const onlineCount = computed(() => patientList.value.filter(p => p.online).length)
const severeCount = computed(() => patientList.value.filter(p => p.lastPainLevel >= 7).length)



// 模拟加载数据 (保持原有逻辑)
onMounted(async () => {
  userStore.initUser();

  try {
    // 发起 GET 请求获取病人列表
    const response = await axios.get('/api/client/patients', {
      headers: {
        Authorization: 'Bearer ' + userStore.token
      }
    })
    
    if (response.data && response.data.code === 200) {
      // 存储后端返回的病人数组
      patientList.value = response.data.data
      // 存储后端返回的患者总数
      totalPatientsCount.value = response.data.total_patients
    } else {
      showToast({ title: response.data.msg || '获取数据失败' })
    }
  } catch (error) {
    console.error('Fetch patients error:', error)
    // showToast({ title: '无法连接到后端服务' })
  }
  
  // 👇 👇 👇 【临时测试代码：强制注入虚拟数据】 👇 👇 👇
  // 当你测试完毕，后端有数据后，把下面这一段删掉即可
  
  // 模拟一组包含多次检测记录的病人（包含多级疼痛，用于测试折线图和最新状态）
  const mockPatient1 = {
    patient_id: "P001",
    total_result: [1, 2, 0, 3, 4], // 历史检测结果，最后一项是 4 (重度疼痛)
    detect_time: [
      "2026-05-16 10:00:00",
      "2026-05-16 11:00:00",
      "2026-05-16 12:00:00",
      "2026-05-16 13:00:00",
      "2026-05-16 14:00:00" // 最新更新时间
    ]
  };

  // 模拟一组完全没有检测记录的空数据病人（用于测试健壮性，防止前端因零数据崩溃）
  const mockPatient2 = {
    patient_id: "P002",
    total_result: [], // 数组为空
    detect_time: []   // 时间为空
  };

  // 模拟一组只有单次检测记录的病人
  const mockPatient3 = {
    patient_id: "P003",
    total_result: [2], // 最后一项是 2 (中度疼痛)
    detect_time: ["2026-05-16 15:30:00"]
  };

  // 强行覆盖前端状态机
  patientList.value = [mockPatient1, mockPatient2, mockPatient3];
  totalPatientsCount.value = patientList.value.length; // 工作台患者总数显示 3

  // 👆 👆 👆 【临时测试代码结束】 👆 👆 👆
})


// const getPainLevelClass = (level) => level >= 7 ? 'level-high' : (level >= 3 ? 'level-mid' : 'level-low')

const isShowHistory = reactive({})

// 存储每个患者的图表实例，防止重复创建
const chartInstances = {};

const togglePainHistory = async (id) => {
  // 切换显示状态
  isShowHistory[id] = !isShowHistory[id];

  if (isShowHistory[id]) {
    // 等待 Vue 渲染出 Canvas 元素
    await nextTick();
    
    const rawPatient = patientList.value.find(p => p.patient_id === id);
    if (!rawPatient) return;
    const patient = { ...rawPatient };
    
    const ctx = document.getElementById(`painChart-${id}`).getContext('2d');

    // 如果已有实例则销毁，确保重绘
    if (chartInstances[id]) {
      chartInstances[id].destroy();
    }

    // 计算最后一次的疼痛等级，用于判定线条颜色
    const lastLevel = patient.total_result && patient.total_result.length > 0 
      ? patient.total_result[patient.total_result.length - 1] 
      : 0;

    // 初始化折线图
    chartInstances[id] = new Chart(ctx, {
      type: 'line',
      data: {
        // 横坐标使用对应的检测时间数组，若为空则给个默认提示
        labels: patient.detect_time && patient.detect_time.length > 0 ? [...patient.detect_time] : ['无数据'],
        datasets: [{
          label: '疼痛指数',
          data: patient.total_result && patient.total_result.length > 0 ? [...patient.total_result] : [0], // 纵坐标数据
          borderColor: getPainLevelColor(lastLevel),
          backgroundColor: 'rgba(0, 82, 217, 0.05)',
          borderWidth: 2,
          pointRadius: 3,
          pointHoverRadius: 5,
          fill: true,
          // tension: 0.4 // 使线条圆滑
        }]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: { display: false } // 隐藏顶部图例
        },
        scales: {
          y: {
            beginAtZero: true,
            max: 5, // 💡 根据后端文档，疼痛范围变更为 0-4
            ticks: { 
              stepSize: 1,
              callback: function(value) { return '级' + value; } // 格式化刻度
            }
          },
          x: {
            grid: { display: false },
            ticks: {
              maxRotation: 15, // 防止时间太长重叠，微旋
              font: { size: 10 }
            }
          }
        }
      }
    });
  }
};

// 辅助函数：根据最后一次疼痛等级获取颜色
const getPainLevelColor = (level) => {
  if (level >= 3) return '#ef4444'; // 重度
  if (level >= 1) return '#f59e0b'; // 中度
  return '#10b981'; // 轻微
};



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

// 用于绑定输入框的患者姓名
const targetPatientName = ref('')
// 用于控制是否锁定输入（true 为锁定，false 为可编辑）
const isNameLocked = ref(false)

// 确认按钮逻辑
const confirmPatientName = () => {
  if (targetPatientName.value.trim()) {
    isNameLocked.value = true
    showToast({ title: '患者信息已固定' })
  } else {
    showToast({ title: '请输入姓名' })
  }
}

// 重置按钮逻辑
const resetPatientName = () => {
  targetPatientName.value = ''
  isNameLocked.value = false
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
const rawVideoFile = ref(null)
const rawGsrFile = ref(null)
const rawEcgFile = ref(null)

// 视频上传
const handleVideoUpload = (e) => {
  const file = e.target.files[0];
  if (!file) return;
  rawVideoFile.value = file; // 存储原始文件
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
  if (!file) return
  rawGsrFile.value = file // 存储原始文件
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
  if (!file) return
  rawEcgFile.value = file // 存储原始文件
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

const showToast = (options) => {
  console.log("Toast:", options.title);
}


onBeforeUnmount(() => {
  if (videoUrl.value) URL.revokeObjectURL(videoUrl.value);
  if (ecgChartInstance) ecgChartInstance.destroy();
  if (gsrChartInstance) gsrChartInstance.destroy();
})


// 模拟计算疼痛等级逻辑

const isAnalyzing = ref(false) // 是否正在请求后端

// 计算属性：判断是否三个文件都已上传
const canStartAnalysis = computed(() => {
  // return isNameLocked.value && videoUrl.value && hasGsrData.value && hasEcgData.value
  return videoUrl.value && hasGsrData.value && hasEcgData.value
})

// 处理后端连接请求
const handleStartAnalysis = async () => {
  if (!canStartAnalysis.value) return;

  isAnalyzing.value = true;
  showToast({ title: '正在连接后端分析引擎...' });

  analysisStatus.value = 'analyzing';

  // 1. 创建表单数据对象
  const formData = new FormData()
  formData.append('video', rawVideoFile.value)
  formData.append('ecg', rawEcgFile.value)
  formData.append('gsr', rawGsrFile.value)
  formData.append('fusion_method', 'average') // 根据文档要求的必填参数
  formData.append('patient_name', targetPatientName.value.trim())

  try {
    // 2. 发起 POST 请求 (假设后端地址是 http://localhost:5000)
    // 注意：实际开发中，基础路径通常配置在 axios 的配置文件里
    const response = await axios.post('/api/client/detection/infer-upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
        // 👇 加上这一行，从 userStore 取 token
        Authorization: 'Bearer ' + userStore.token
      }
    })

    // 3. 处理中转后返回的结果
    const resData = response.data;
    console.log('【后端完整返回的数据】:', resData);

    if (resData) {
      // 🚀 核心修正：严格按照控制台打印的路径，精准锁定 resData.data 内部的最终 pain_level
      let returnedPainLevel = undefined;
      
      if (resData.data && resData.data.pain_level !== undefined) {
        returnedPainLevel = resData.data.pain_level; // 这样能精准拿到内层的 0
      } else if (resData.pain_level !== undefined) {
        returnedPainLevel = resData.pain_level;
      }
      
      console.log('【提取出来的最终疼痛等级】:', returnedPainLevel);

      // ⚠️ 注意：因为数字 0 在 JS 里是假值，必须用 !== undefined 和 !== null 来做严格判断
      if (returnedPainLevel !== undefined && returnedPainLevel !== null) {
        painLevel.value = Number(returnedPainLevel) // 稳稳地赋值 0 给前端变量
        poseResult.value = { code: 200, data: { keypoints: new Array(17) } } 
        showToast({ title: '分析完成' })
        analysisStatus.value = 'finished';
      } else {
        showToast({ title: '后端未透传疼痛等级数据' })
      }
    }
  } catch (error) {
    console.error('API Error:', error)
    showToast({ title: '分析失败，请检查后端服务' })
    analysisStatus.value = 'idle';
  } finally {
    isAnalyzing.value = false
  }
}



const logout = () => { if(confirm('退出系统？')) router.push('/') }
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
.top-header { height: 64px; background: #fff; border-bottom: 1px solid #e2e8f0; display: flex; align-items: center; justify-content: flex-end; padding: 0 2rem; }
.page-container { padding: 2rem; overflow-y: auto; }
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
/* 统一按钮高度，使其与输入框一致 */
.search-btn, .reset-btn {
  height: 38px;
  padding: 0 20px;
  border-radius: 8px;
  font-size: 14px;
  cursor: pointer;
  transition: 0.2s;
  display: flex;
  align-items: center;
  justify-content: center;
}

.search-btn {
  background: #1e293b;
  color: white;
  border: none;
}

.reset-btn {
  background: white;
  color: #64748b;
  border: 1px solid #e2e8f0;
}
/* 标题与头部 */
.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}
.page-title { font-size: 24px; color: #1e293b; margin: 0; }

/* 搜索框美化 */
.search-filter-card {
  background: white;
  padding: 16px 24px;
  border-radius: 12px;
  margin-bottom: 24px;
  box-shadow: 0 1px 3px rgba(0,0,0,0.05);
}
.input-group {
  position: relative;
  display: flex;
  align-items: center;
  background: #f1f5f9;
  border-radius: 8px;
  padding: 0 12px;
  width: 260px;
}
.input-group i { color: #94a3b8; }
.filter-input {
  background: transparent;
  border: none;
  padding: 10px;
  outline: none;
  width: 100%;
}

.search-row {
  display: flex;
  align-items: center; /* 垂直居中对齐 */
  gap: 16px; /* 输入框和按钮组之间的间距 */
}

.button-group {
  display: flex;
  gap: 8px; /* 查询和重置按钮之间的间距 */
}


/* 表格卡片化 */
.table-card {
  background: white;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 1px 3px rgba(0,0,0,0.05);
  border: 1px solid #e2e8f0;
}
.case-table { width: 100%; border-collapse: collapse;  pointer-events: all; }
.case-table th { background: #f8fafc; padding: 16px; text-align: left; color: #64748b; font-weight: 500; border-bottom: 1px solid #e2e8f0; }
.case-table td { padding: 16px; border-bottom: 1px solid #f1f5f9; vertical-align: middle; }

.status-tag { padding: 4px 10px; border-radius: 4px; font-size: 12px; }
.status-tag.online { background: #dcfce7; color: #166534; }
.status-tag.offline { background: #f1f5f9; color: #64748b; }
/* 操作列与箭头 */
.action-cell { text-align: right; display: flex; align-items: center; justify-content: flex-end; gap: 15px; }
.view-detail { color: #0052D9; font-weight: 500; cursor: pointer; }
.btn-delete { background: transparent; border: none; color: #ef4444; cursor: pointer; }
.expand-icon { color: #94a3b8; transition: transform 0.3s ease; font-size: 12px; }
.expand-icon.rotated { transform: rotate(90deg); }


/* 折叠区域内容 */
.detail-container {
  background: #f8fafc;
  margin: 0 16px 16px;
  padding: 20px;
  border-radius: 8px;
  border: 1px solid #e2e8f0;
}
.pain-chart-wrapper {
  height: 100px;
  margin-top: 15px;
  display: flex;
  align-items: flex-end;
  gap: 4px;
}
.mini-bar { flex: 1; border-radius: 2px 2px 0 0; min-height: 4px; }

.op-wrapper {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: 12px;
}

.divider {
  width: 1px;
  height: 14px;
  background: #e2e8f0;
}

/* 红色文本按钮样式 */
.btn-text-danger {
  background: transparent;
  border: none;
  color: #ef4444;
  cursor: pointer;
  padding: 4px 8px;
  font-size: 14px;
  border-radius: 4px;
}
.btn-text-danger:hover {
  background: #fef2f2;
}

.detail-trigger {
  display: flex;
  align-items: center;
  gap: 4px;
  cursor: pointer;
  color: #0052D9;
}

.view-detail {
  font-size: 14px;
  font-weight: 500;
}

/* 让姓名单元格更简洁 */
.patient-name-cell {
  color: #1e293b;
  font-weight: 500;
}

/* 折线图 */
.detail-container {
  padding: 20px;
  background: #fcfdfe;
  border-radius: 8px;
  margin: 10px;
  border: 1px solid #edf2f7;
}
.chart-header {
  font-size: 0.85rem;
  color: #4a5568;
  margin-bottom: 15px;
  display: flex;
  align-items: center;
  gap: 8px;
}
.pain-line-chart-wrapper {
  height: 200px; /* 设置折线图展示高度 */
  width: 100%;
  position: relative;
}

/* 疼痛状态样式 */
.welcome-section { margin-bottom: 2rem; }
.text-green { color: #10b981; font-weight: bold; }
.text-gray { color: #94a3b8; }
.text-blue { color: #6996eb; font-weight: bold; }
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

/* 新增：分析控制栏样式 */
.analysis-control-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: #fff;
  padding: 1rem 1.5rem;
  border-radius: 12px;
  border: 1px solid #e2e8f0;
  margin-bottom: 1.5rem;
  box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05);
}

.status-tip {
  color: #64748b;
  font-size: 0.9rem;
  display: flex;
  align-items: center;
  gap: 8px;
}

.start-analysis-btn {
  background: linear-gradient(135deg, #0052D9 0%, #003eb3 100%);
  color: white;
  border: none;
  padding: 12px 24px;
  border-radius: 8px;
  font-weight: 600;
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 10px;
  transition: all 0.3s ease;
  box-shadow: 0 4px 12px rgba(0, 82, 217, 0.3);
}

.start-analysis-btn:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 6px 15px rgba(0, 82, 217, 0.4);
}

.start-analysis-btn:disabled {
  background: #cbd5e0;
  cursor: not-allowed;
  box-shadow: none;
}

/* 按钮图标旋转动画 */
.fa-spin {
  animation: fa-spin 2s infinite linear;
}
@keyframes fa-spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}


/* pending */
.pending-notice {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 400px;
}
.notice-card {
  text-align: center;
  padding: 40px;
  background: #fff;
  border-radius: 12px;
  box-shadow: 0 4px 12px rgba(0,0,0,0.05);
}
.notice-card i {
  font-size: 40px;
  color: #0052D9;
  margin-bottom: 16px;
}
.update-btn { background: #0052D9; border: 1px solid #e2e8f0; padding: 10px 20px; border-radius: 20px; cursor: pointer; font-weight: 500; transition: 0.2s; }



/* 患者姓名输入卡片组件样式 (新增) */
/* 输入框外层包裹 */
.name-input-wrapper {
  margin-top: 10px;
  display: flex;
  gap: 8px;
}

/* 姓名输入框基础样式 */
.patient-name-input {
  flex: 1;
  padding: 6px 10px;
  border-radius: 6px;
  border: 1px solid #e2e8f0;
  outline: none;
  font-size: 14px;
  transition: all 0.2s ease;
}

/* 输入框获得焦点时的效果 */
.patient-name-input:focus {
  border-color: #0052D9;
  box-shadow: 0 0 0 2px rgba(0, 82, 217, 0.1);
}

/* 输入框被锁定(禁用)时的样式 */
.patient-name-input:disabled {
  background-color: #f1f5f9;
  color: #94a3b8;
  cursor: not-allowed;
}

/* 按钮组合包裹 */
.name-action-buttons {
  margin-top: 10px;
  display: flex;
  gap: 8px;
}

/* 确认与重置按钮的共有基础样式 */
.btn-confirm,
.btn-reset {
  padding: 6px 12px;
  border-radius: 6px;
  font-size: 12px;
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 4px;
  cursor: pointer;
  transition: all 0.2s ease;
}

/* 确认按钮专属样式 */
.btn-confirm {
  border: none;
  background-color: #0052D9;
  color: white;
}

.btn-confirm:hover:not(:disabled) {
  background-color: #003eb3;
}

/* 确认按钮被锁定(禁用)时的样式 */
.btn-confirm:disabled {
  background-color: #cbd5e0;
  color: #ffffff;
  cursor: not-allowed;
}

/* 重置按钮专属样式 */
.btn-reset {
  border: 1px solid #e2e8f0;
  background-color: #ffffff;
  color: #64748b;
}

.btn-reset:hover {
  background-color: #f8fafc;
  color: #1e293b;
  border-color: #cbd5e0;
}

</style>