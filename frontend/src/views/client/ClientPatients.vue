<template>
  <div class="patients-view">
    <div class="breadcrumb">病人管理 > 病例列表</div>
    <div class="page-header">
      <h2 class="page-title">病人管理</h2>
      <button class="add-case-btn" @click="goToDetection">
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
                  <button class="btn-text-danger" @click.stop="handleDeleteUser(p.patient_id)">删除</button>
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
  </div>

  <!-- 页面提示通知 -->
  <div class="toast-container" v-if="toastMessages.length > 0">
    <div v-for="msg in toastMessages" :key="msg.id" class="toast-item">
      <i class="fa fa-info-circle"></i> {{ msg.title }}
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed, nextTick, onMounted, onBeforeUnmount } from 'vue'
import { useUserStore } from '@/stores/user'
import { useRouter } from 'vue-router'
import Chart from 'chart.js/auto'
import axios from 'axios'

defineOptions({
  name: 'ClientPatients'
})

const userStore = useUserStore()
const router = useRouter()

const patientList = ref([])
const searchQuery = ref('')
const activeSearch = ref('')
const isShowHistory = reactive({})
const chartInstances = {}
const toastMessages = ref([])

let refreshTimer = null
let toastTimer = null

const filteredPatientList = computed(() => {
  if (!patientList.value) return []
  let result = patientList.value.filter(p => {
    const searchLower = activeSearch.value.trim().toLowerCase()
    return p.patient_id.toLowerCase().includes(searchLower)
  })
  return result
})

const goToDetection = () => {
  router.push('/client/detection')
}

const handleSearch = () => {
  activeSearch.value = searchQuery.value
}

const handleReset = () => {
  searchQuery.value = ''
  activeSearch.value = ''
}

const showToast = (options) => {
  const id = Date.now()
  toastMessages.value.push({ id, title: options.title || '' })
  if (toastTimer) clearTimeout(toastTimer)
  toastTimer = setTimeout(() => {
    toastMessages.value = []
  }, 3000)
}

const fetchPatientList = async () => {
  try {
    const response = await axios.get('/api/client/patients', {
      headers: {
        Authorization: 'Bearer ' + userStore.token
      }
    })
    if (response.data && response.data.code === 200) {
      patientList.value = response.data.data
    } else {
      showToast({ title: response.data?.msg || '获取数据失败' })
    }
  } catch (error) {
    console.error('Fetch patients error:', error)
  }
}

const handleDeleteUser = async (patientId) => {
  if (!confirm(`确定要删除患者 ${patientId} 的全部检测记录吗？此操作不可逆！`)) {
    return
  }
  try {
    const response = await axios.delete(`/api/client/patient/delete/${patientId}`, {
      headers: {
        Authorization: 'Bearer ' + userStore.token
      }
    })
    if (response.data && (response.data.code === 200 || response.data.code === '200')) {
      showToast({ title: response.data.msg || '删除成功' })
      await fetchPatientList()
    } else {
      showToast({ title: response.data?.msg || '删除失败' })
    }
  } catch (error) {
    console.error('Delete patient error:', error)
    showToast({ title: '删除失败，请检查后端服务' })
  }
}

const getPainLevelColor = (level) => {
  if (level >= 3) return '#ef4444'
  if (level >= 1) return '#f59e0b'
  return '#10b981'
}

const togglePainHistory = async (id) => {
  isShowHistory[id] = !isShowHistory[id]

  if (isShowHistory[id]) {
    await nextTick()
    const rawPatient = patientList.value.find(p => p.patient_id === id)
    if (!rawPatient) return
    const patient = { ...rawPatient }

    const ctx = document.getElementById(`painChart-${id}`).getContext('2d')
    if (chartInstances[id]) {
      chartInstances[id].destroy()
    }

    const lastLevel = patient.total_result && patient.total_result.length > 0 
      ? patient.total_result[patient.total_result.length - 1] 
      : 0

    chartInstances[id] = new Chart(ctx, {
      type: 'line',
      data: {
        labels: patient.detect_time && patient.detect_time.length > 0 ? [...patient.detect_time] : ['无数据'],
        datasets: [{
          label: '疼痛指数',
          data: patient.total_result && patient.total_result.length > 0 
            ? patient.total_result.map(v => Number(v)) 
            : [0],
          borderColor: getPainLevelColor(lastLevel),
          backgroundColor: (context) => {
            const ctx = context.chart.ctx
            const gradient = ctx.createLinearGradient(0, 0, 0, 200)
            gradient.addColorStop(0, getPainLevelColor(lastLevel) + '40')
            gradient.addColorStop(1, getPainLevelColor(lastLevel) + '05')
            return gradient
          },
          borderWidth: 3,
          pointRadius: 5,
          pointHoverRadius: 7,
          pointBackgroundColor: getPainLevelColor(lastLevel),
          pointBorderColor: '#fff',
          pointBorderWidth: 2,
          pointHoverBackgroundColor: '#fff',
          pointHoverBorderColor: getPainLevelColor(lastLevel),
          pointHoverBorderWidth: 3,
          fill: true,
          tension: 0.4
        }]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        layout: {
          padding: { top: 30, right: 20, bottom: 15, left: 20 }
        },
        interaction: { intersect: false, mode: 'index' },
        plugins: {
          legend: { display: false },
          tooltip: {
            backgroundColor: 'rgba(30, 41, 59, 0.95)',
            titleColor: '#fff',
            bodyColor: '#f1f5f9',
            borderColor: '#475569',
            borderWidth: 1,
            borderRadius: 8,
            padding: 12,
            displayColors: false,
            callbacks: { label: (context) => `疼痛等级: ${context.raw}级` }
          }
        },
        scales: {
          y: {
            beginAtZero: true,
            max: 4,
            suggestedMax: 4.2,
            ticks: { 
              stepSize: 1,
              callback: function(value) { return '级' + value; },
              color: '#64748b',
              font: { size: 12 },
              padding: 5
            },
            grid: { color: '#f1f5f9', drawBorder: false }
          },
          x: {
            grid: { display: false },
            ticks: {
              maxRotation: 30,
              minRotation: 0,
              color: '#64748b',
              font: { size: 11 }
            }
          }
        },
        animation: { duration: 750, easing: 'easeInOutQuart' }
      }
    })
  }
}

onMounted(async () => {
  userStore.initUser()
  await fetchPatientList()
  refreshTimer = setInterval(fetchPatientList, 60 * 1000)
})

onBeforeUnmount(() => {
  if (refreshTimer) {
    clearInterval(refreshTimer)
    refreshTimer = null
  }
  Object.values(chartInstances).forEach(chart => chart.destroy())
})
</script>

<style scoped>
.patients-view {
  width: 100%;
}

.breadcrumb {
  color: #64748b;
  font-size: 0.85rem;
  margin-bottom: 10px;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}
.page-title { font-size: 24px; color: #1e293b; margin: 0; }

.add-case-btn { 
  background: #fff; 
  border: 1px solid #e2e8f0; 
  padding: 10px 20px; 
  border-radius: 20px; 
  cursor: pointer; 
  font-weight: 500; 
  transition: 0.2s; 
}
.add-case-btn:hover { 
  background: #f8fafc; 
  border-color: #cbd5e0; 
}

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
  align-items: center;
  gap: 16px;
}

.button-group {
  display: flex;
  gap: 8px;
}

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

.table-card {
  background: white;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 1px 3px rgba(0,0,0,0.05);
  border: 1px solid #e2e8f0;
}
.case-table { width: 100%; border-collapse: collapse; pointer-events: all; }
.case-table th { background: #f8fafc; padding: 16px; text-align: left; color: #64748b; font-weight: 500; border-bottom: 1px solid #e2e8f0; }
.case-table td { padding: 16px; border-bottom: 1px solid #f1f5f9; vertical-align: middle; }

.status-tag { padding: 4px 10px; border-radius: 4px; font-size: 12px; }
.status-tag.online { background: #dcfce7; color: #166534; }
.status-tag.offline { background: #fef2f2; color: #dc2626; }

.action-cell { text-align: right; display: flex; align-items: center; justify-content: flex-end; gap: 15px; }
.view-detail { color: #0052D9; font-weight: 500; cursor: pointer; }
.btn-text-danger {
  background: transparent;
  border: none;
  color: #ef4444;
  cursor: pointer;
  padding: 4px 8px;
  font-size: 14px;
  border-radius: 4px;
}
.btn-text-danger:hover { background: #fef2f2; }
.expand-icon { color: #94a3b8; transition: transform 0.3s ease; font-size: 12px; }
.expand-icon.rotated { transform: rotate(90deg); }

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
  height: 200px;
  width: 100%;
  position: relative;
}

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

.detail-trigger {
  display: flex;
  align-items: center;
  gap: 4px;
  cursor: pointer;
  color: #0052D9;
}

.patient-name-cell {
  color: #1e293b;
  font-weight: 500;
}

.toast-container {
  position: fixed;
  top: 20px;
  right: 20px;
  z-index: 9999;
}
.toast-item {
  background: #1e293b;
  color: #fff;
  padding: 12px 20px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  gap: 8px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}
</style>