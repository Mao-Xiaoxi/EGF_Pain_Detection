<template>
  <div class="dashboard-view">
    <div v-if="userStore.role === 'pending'" class="pending-notice">
      <div class="notice-card">
        <i class="fa fa-clock-o"></i>
        <h3>账号权限分配中</h3>
        <p>您的账号目前处于待分配状态，请联系管理员为您开通“医生”权限。</p>
        <button class="update-btn" style="color: white;" @click="() => window.location.reload()">刷新状态</button>
      </div>
    </div>

    <div v-else-if="userStore.role === 'client'" class="dashboard-content">
      <section class="welcome-section">
        <h2>工作台 👋</h2>
        <p>欢迎回来，您可以快速管理病例或启动新的疼痛检测任务。</p>
        
        <div class="quick-actions">
          <div class="action-card" @click="goToPatients">
            <i class="fa fa-user"></i>
            <span>查看病例</span>
          </div>
          <div class="action-card primary" @click="goToDetection">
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
            <span class="stat-label">总检测次数</span>
            <span class="stat-value">{{ totalDetectedCount }}</span>
          </div>
        </div>
      </section>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onBeforeUnmount } from 'vue'
import { useUserStore } from '@/stores/user'
import { useRouter } from 'vue-router'
import axios from 'axios'

defineOptions({
  name: 'ClientDashboard'
})

const userStore = useUserStore()
const router = useRouter()

const patientList = ref([])
const totalPatientsCount = ref(0)

let refreshTimer = null

const totalDetectedCount = computed(() => {
  if (!patientList.value || patientList.value.length === 0) return 0
  return patientList.value.reduce((sum, patient) => {
    const resultCount = Array.isArray(patient.total_result) ? patient.total_result.length : 0
    return sum + resultCount
  }, 0)
})

const goToPatients = () => {
  router.push('/client/patients')
}

const goToDetection = () => {
  router.push('/client/detection')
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
      totalPatientsCount.value = response.data.total_patients
    }
  } catch (error) {
    console.error('Fetch patients error:', error)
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
})
</script>

<style scoped>
.dashboard-view {
  width: 100%;
}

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
.update-btn { 
  background: #0052D9; 
  border: 1px solid #e2e8f0; 
  padding: 10px 20px; 
  border-radius: 20px; 
  cursor: pointer; 
  font-weight: 500; 
  transition: 0.2s; 
}

.welcome-section { margin-bottom: 2rem; }
.quick-actions { display: flex; gap: 20px; margin: 2rem 0; }
.action-card { flex: 1; padding: 2rem; background: #fff; border-radius: 12px; border: 1px solid #e2e8f0; display: flex; flex-direction: column; align-items: center; gap: 15px; cursor: pointer; transition: 0.2s; }
.action-card i { font-size: 2rem; color: #64748b; }
.action-card:hover { transform: translateY(-5px); box-shadow: 0 4px 12px rgba(0,0,0,0.05); }
.action-card.primary { background: #0052D9; color: white; }
.action-card.primary i { color: white; }

.stat-cards { display: flex; gap: 20px; margin-top: 1.5rem; }
.stat-card { background: #fff; padding: 1.5rem; border-radius: 12px; border: 1px solid #e2e8f0; flex: 1; }
.stat-label { color: #64748b; font-size: 0.9rem; }
.stat-value { display: block; font-size: 1.8rem; font-weight: bold; margin-top: 5px; color: #0052D9; }
</style>