<template>
  <div class="dashboard-view">
    <section class="welcome-section">
      <h2>工作台 👋</h2>
      <p>欢迎回来，管理员！当前有 <strong>{{ severeCount }}</strong> 个重度疼痛预警待处理。</p>
      
      <div class="stat-cards">
        <div class="stat-card">
          <span class="stat-label">总用户数</span>
          <span class="stat-value">{{ totalUsersCount }}</span>
        </div>
        <div class="stat-card">
          <span class="stat-label">待审核用户</span>
          <span class="stat-value warning">{{ pendingUsersCount }}</span>
        </div>
        <div class="stat-card">
          <span class="stat-label">医生用户</span>
          <span class="stat-value success">{{ clientUsersCount }}</span>
        </div>
        <div class="stat-card">
          <span class="stat-label">总监测人数</span>
          <span class="stat-value">{{ totalMonitoringCount }}</span>
        </div>
        <div class="stat-card">
          <span class="stat-label">正常范围</span>
          <span class="stat-value success">{{ normalConditionCount }}</span>
        </div>
        <div class="stat-card">
          <span class="stat-label">异常警报</span>
          <span class="stat-value red">{{ alertConditionCount }}</span>
        </div>
      </div>
    </section>

    <div class="dashboard-grid">
      <div class="quick-actions">
        <div class="action-card" @click="goToUsers">
          <i class="fa fa-users"></i>
          <span>用户管理</span>
        </div>
        <div class="action-card" @click="goToPatients">
          <i class="fa fa-user-md"></i>
          <span>病人管理</span>
        </div>
      </div>
    </div>

    <section class="data-section">
      <div class="section-header">
        <h3><i class="fa fa-list"></i> 最近检测记录</h3>
        <div class="filter-tabs">
          <button :class="{ active: activeFilter === 'all' }" @click="activeFilter = 'all'">全部</button>
          <button :class="{ active: activeFilter === 'normal' }" @click="activeFilter = 'normal'">正常范围(0-2)</button>
          <button :class="{ active: activeFilter === 'severe' }" @click="activeFilter = 'severe'">重度疼痛(3-4)</button>
        </div>
      </div>
      <div class="data-table-container">
        <table class="data-table">
          <thead>
            <tr>
              <th>患者姓名</th>
              <th>负责医生</th>
              <th>当前疼痛指数</th>
              <th>最后更新时间</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="(r, index) in filteredRecentRecords" :key="index">
              <td class="font-bold">{{ r.patient_id }}</td>
              <td>{{ r.doctor || '未分配' }}</td>
              <td>
                <span :class="['pain-badge', r.detect_results >= 3 ? 'level-high' : 'level-low']">
                  {{ r.detect_results }}
                </span>
              </td>
              <td class="text-secondary">{{ r.detect_time || '暂无时间记录' }}</td>
            </tr>
          </tbody>
        </table>
        <div v-if="filteredRecentRecords.length === 0" class="empty-state">
          暂无匹配的监测数据
        </div>
      </div>
    </section>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useUserStore } from '@/stores/user'
import { useRouter } from 'vue-router'
import axios from 'axios'

defineOptions({
  name: 'ServerDashboard'
})

const userStore = useUserStore()
const router = useRouter()

const userList = ref([])
const patientList = ref([])
const recentRecords = ref([])
const activeFilter = ref('all')

const totalUsersCount = ref(0)
const pendingUsersCount = ref(0)
const clientUsersCount = ref(0)

const totalDetectionCount = computed(() => {
  if (!patientList.value || patientList.value.length === 0) return 0
  return patientList.value.reduce((sum, patient) => {
    const resultCount = Array.isArray(patient.total_result) ? patient.total_result.length : 0
    return sum + resultCount
  }, 0)
})

const totalMonitoringCount = computed(() => patientList.value.length)

const normalConditionCount = computed(() => {
  return patientList.value.filter(p => {
    const lastResult = p.total_result && p.total_result.length > 0 ? p.total_result[p.total_result.length - 1] : 0
    return lastResult >= 0 && lastResult <= 2
  }).length
})

const alertConditionCount = computed(() => {
  return patientList.value.filter(p => {
    const lastResult = p.total_result && p.total_result.length > 0 ? p.total_result[p.total_result.length - 1] : 0
    return lastResult >= 3 && lastResult <= 4
  }).length
})

const severeCount = computed(() => alertConditionCount.value)

const filteredRecentRecords = computed(() => {
  if (activeFilter.value === 'normal') {
    return recentRecords.value.filter(r => r.detect_results >= 0 && r.detect_results <= 2)
  } else if (activeFilter.value === 'severe') {
    return recentRecords.value.filter(r => r.detect_results >= 3 && r.detect_results <= 4)
  }
  return recentRecords.value
})

const goToUsers = () => {
  router.push('/server/users')
}

const goToPatients = () => {
  router.push('/server/patients')
}

const fetchUsers = async () => {
  try {
    const response = await axios.get('/api/admin/users', {
      headers: {
        Authorization: 'Bearer ' + userStore.token
      }
    })
    if (response.data && response.data.code === 200) {
      userList.value = response.data.data
      totalUsersCount.value = userList.value.length
      pendingUsersCount.value = userList.value.filter(u => u.role === 'pending').length
      clientUsersCount.value = userList.value.filter(u => u.role === 'client').length
    }
  } catch (error) {
    console.error('Fetch users error:', error)
  }
}

const fetchPatients = async () => {
  try {
    const response = await axios.get('/api/admin/patients', {
      headers: {
        Authorization: 'Bearer ' + userStore.token
      }
    })
    if (response.data && response.data.code === 200) {
      patientList.value = response.data.data
    }
  } catch (error) {
    console.error('Fetch patients error:', error)
  }
}

const fetchRecentRecords = async () => {
  try {
    const response = await axios.get('/api/admin/detections/latest', {
      headers: {
        Authorization: 'Bearer ' + userStore.token
      }
    })
    if (response.data && response.data.code === 200) {
      recentRecords.value = response.data.data
    }
  } catch (error) {
    console.error('Fetch recent records error:', error)
  }
}

onMounted(async () => {
  userStore.initUser()
  await Promise.all([fetchUsers(), fetchPatients(), fetchRecentRecords()])
})
</script>

<style scoped>
.dashboard-view {
  width: 100%;
}

.welcome-section { margin-bottom: 2rem; }
.stat-cards { display: flex; gap: 16px; margin-top: 1.5rem; flex-wrap: wrap; }
.stat-card { background: #fff; padding: 1.25rem; border-radius: 12px; border: 1px solid #e2e8f0; flex: 1; min-width: 140px; }
.stat-label { color: #64748b; font-size: 0.85rem; }
.stat-value { display: block; font-size: 1.6rem; font-weight: bold; margin-top: 5px; color: #0052D9; }
.stat-value.warning { color: #f59e0b; }
.stat-value.success { color: #10b981; }
.stat-value.red { color: #ef4444; }

.dashboard-grid { margin-top: 1.5rem; }
.quick-actions { display: flex; gap: 20px; }
.action-card { flex: 1; padding: 1.5rem; background: #fff; border-radius: 12px; border: 1px solid #e2e8f0; display: flex; flex-direction: column; align-items: center; gap: 12px; cursor: pointer; transition: 0.2s; }
.action-card i { font-size: 1.8rem; color: #64748b; }
.action-card:hover { transform: translateY(-5px); box-shadow: 0 4px 12px rgba(0,0,0,0.05); }

.data-section { margin-top: 2rem; }
.section-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 1rem; }
.section-header h3 { margin: 0; font-size: 1.1rem; color: #1e293b; }
.section-header h3 i { margin-right: 8px; color: #64748b; }

.filter-tabs { display: flex; gap: 8px; }
.filter-tabs button { padding: 6px 16px; border: 1px solid #e2e8f0; background: #fff; border-radius: 6px; cursor: pointer; font-size: 13px; color: #64748b; transition: 0.2s; }
.filter-tabs button.active { background: #1e293b; color: #fff; border-color: #1e293b; }
.filter-tabs button:hover:not(.active) { background: #f8fafc; }

.data-table-container { background: #fff; border-radius: 12px; border: 1px solid #e2e8f0; overflow: hidden; }
.data-table { width: 100%; border-collapse: collapse; }
.data-table th { background: #f8fafc; padding: 14px 16px; text-align: left; color: #64748b; font-weight: 500; border-bottom: 1px solid #e2e8f0; font-size: 0.85rem; }
.data-table td { padding: 14px 16px; border-bottom: 1px solid #f1f5f9; font-size: 0.9rem; }
.data-table tr:last-child td { border-bottom: none; }

.font-bold { font-weight: 600; color: #1e293b; }
.text-secondary { color: #64748b; }

.pain-badge { padding: 3px 10px; border-radius: 4px; font-size: 13px; font-weight: 500; }
.pain-badge.level-high { background: #fef2f2; color: #dc2626; }
.pain-badge.level-low { background: #dcfce7; color: #166534; }

.empty-state { text-align: center; padding: 40px; color: #94a3b8; }
</style>