<template>
  <div class="patients-view">
    <div class="breadcrumb">{{ breadcrumb }}</div>
    <div class="page-header">
      <h2 class="page-title">{{ title }}</h2>
      <button v-if="actionText" class="action-btn" @click="$emit('action')">
        <i class="fa fa-plus"></i>
        {{ actionText }}
      </button>
    </div>

    <SearchToolbar
      v-model="searchQuery"
      :placeholder="placeholder"
      @search="activeSearch = searchQuery"
      @reset="handleReset"
    />

    <div class="table-card">
      <table class="case-table">
        <thead>
          <tr>
            <th>患者姓名</th>
            <th v-if="showDoctor">负责医生</th>
            <th>患者状态</th>
            <th>最后更新时间</th>
            <th style="text-align: right;">操作</th>
          </tr>
        </thead>
        <tbody>
          <template v-for="patient in filteredPatients" :key="patient.patient_id">
            <tr class="case-row" @click="togglePainHistory(patient.patient_id)">
              <td class="patient-name-cell">{{ patient.patient_id }}</td>
              <td v-if="showDoctor" class="doctor-cell">{{ patient.doctor || '未分配' }}</td>
              <td>
                <span class="status-tag" :class="getStatusClass(patient)">
                  最新结果 {{ getLastLevel(patient) }} 级
                </span>
              </td>
              <td class="text-time">{{ getLastTime(patient) }}</td>
              <td class="action-cell">
                <div class="op-wrapper">
                  <button class="btn-text-danger" @click.stop="$emit('delete', patient.patient_id)">删除</button>
                  <div class="divider"></div>
                  <div class="detail-trigger">
                    <span class="view-detail">{{ expandedMap[patient.patient_id] ? '收起详情' : '查看详情' }}</span>
                    <i class="fa fa-chevron-right expand-icon" :class="{ rotated: expandedMap[patient.patient_id] }"></i>
                  </div>
                </div>
              </td>
            </tr>

            <tr v-if="expandedMap[patient.patient_id]" class="detail-row">
              <td :colspan="showDoctor ? 5 : 4">
                <div class="detail-container">
                  <div class="chart-header">
                    <i class="fa fa-line-chart"></i>
                    疼痛水平趋势 (历史监测)
                  </div>
                  <div class="pain-line-chart-wrapper">
                    <canvas :id="getChartId(patient.patient_id)"></canvas>
                  </div>
                </div>
              </td>
            </tr>
          </template>
        </tbody>
      </table>
    </div>
  </div>
</template>

<script setup>
import { computed, nextTick, onBeforeUnmount, reactive, ref } from 'vue'
import Chart from 'chart.js/auto'
import SearchToolbar from '@/components/common/SearchToolbar.vue'

const props = defineProps({
  patients: { type: Array, default: () => [] },
  title: { type: String, default: '病人管理' },
  breadcrumb: { type: String, default: '病人管理 > 病例列表' },
  placeholder: { type: String, default: '搜索病例编号、姓名...' },
  actionText: { type: String, default: '' },
  showDoctor: { type: Boolean, default: false }
})

defineEmits(['action', 'delete'])

const searchQuery = ref('')
const activeSearch = ref('')
const expandedMap = reactive({})
const chartInstances = {}

const filteredPatients = computed(() => {
  const keyword = activeSearch.value.trim().toLowerCase()
  if (!keyword) return props.patients

  return props.patients.filter((patient) => {
    const patientId = patient.patient_id?.toLowerCase?.() || ''
    const doctor = patient.doctor?.toLowerCase?.() || ''
    return patientId.includes(keyword) || doctor.includes(keyword)
  })
})

const handleReset = () => {
  searchQuery.value = ''
  activeSearch.value = ''
}

const getLastLevel = (patient) => {
  if (!Array.isArray(patient.total_result) || patient.total_result.length === 0) return 0
  const lastItem = patient.total_result[patient.total_result.length - 1]
  return Array.isArray(lastItem) ? Number(lastItem[0] || 0) : Number(lastItem || 0)
}

const getLastTime = (patient) => {
  if (!Array.isArray(patient.detect_time) || patient.detect_time.length === 0) return '暂无检测记录'
  return patient.detect_time[patient.detect_time.length - 1]
}

const getStatusClass = (patient) => (getLastLevel(patient) >= 3 ? 'offline' : 'online')

const getPainLevelColor = (level) => {
  if (level >= 3) return '#ef4444'
  if (level >= 1) return '#f59e0b'
  return '#10b981'
}

const getChartId = (patientId) => `painChart-${patientId}`

const normalizeResults = (results = []) =>
  results.map((value) => (Array.isArray(value) ? Number(value[0] || 0) : Number(value || 0)))

const togglePainHistory = async (patientId) => {
  expandedMap[patientId] = !expandedMap[patientId]
  if (!expandedMap[patientId]) return

  await nextTick()
  const patient = props.patients.find((item) => item.patient_id === patientId)
  const canvas = document.getElementById(getChartId(patientId))
  if (!patient || !canvas) return

  if (chartInstances[patientId]) {
    chartInstances[patientId].destroy()
  }

  const data = normalizeResults(patient.total_result)
  const lastLevel = data[data.length - 1] || 0
  const ctx = canvas.getContext('2d')

  chartInstances[patientId] = new Chart(ctx, {
    type: 'line',
    data: {
      labels: patient.detect_time?.length ? [...patient.detect_time] : ['无数据'],
      datasets: [{
        label: '疼痛指数',
        data: data.length ? data : [0],
        borderColor: getPainLevelColor(lastLevel),
        backgroundColor: (context) => {
          const gradient = context.chart.ctx.createLinearGradient(0, 0, 0, 200)
          gradient.addColorStop(0, `${getPainLevelColor(lastLevel)}40`)
          gradient.addColorStop(1, `${getPainLevelColor(lastLevel)}05`)
          return gradient
        },
        borderWidth: 3,
        pointRadius: 5,
        pointBackgroundColor: getPainLevelColor(lastLevel),
        pointBorderColor: '#fff',
        pointBorderWidth: 2,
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
      plugins: {
        legend: { display: false },
        tooltip: {
          displayColors: false,
          backgroundColor: 'rgba(30, 41, 59, 0.95)',
          callbacks: {
            label: (context) => `疼痛等级: ${context.raw}级`
          }
        }
      },
      scales: {
        y: {
          beginAtZero: true,
          max: 4,
          ticks: {
            stepSize: 1,
            callback: (value) => `级 ${value}`,
            color: '#64748b'
          },
          grid: { color: '#f1f5f9', drawBorder: false }
        },
        x: {
          grid: { display: false },
          ticks: { color: '#64748b', maxRotation: 30, minRotation: 0 }
        }
      }
    }
  })
}

onBeforeUnmount(() => {
  Object.values(chartInstances).forEach((chart) => chart.destroy())
})
</script>

<style scoped>
.patients-view { width: 100%; }
.breadcrumb { color: #64748b; font-size: 0.85rem; margin-bottom: 10px; }
.page-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; }
.page-title { margin: 0; font-size: 24px; color: #1e293b; }
.action-btn { background: #fff; border: 1px solid #e2e8f0; padding: 10px 20px; border-radius: 20px; cursor: pointer; }
.table-card { background: white; border-radius: 12px; overflow: hidden; box-shadow: 0 1px 3px rgba(0, 0, 0, 0.05); border: 1px solid #e2e8f0; }
.case-table { width: 100%; border-collapse: collapse; }
.case-table th { background: #f8fafc; padding: 16px; text-align: left; color: #64748b; font-weight: 500; border-bottom: 1px solid #e2e8f0; }
.case-table td { padding: 16px; border-bottom: 1px solid #f1f5f9; vertical-align: middle; }
.patient-name-cell { color: #1e293b; font-weight: 500; }
.doctor-cell { color: #475569; font-weight: 500; }
.status-tag { padding: 4px 10px; border-radius: 4px; font-size: 12px; }
.status-tag.online { background: #dcfce7; color: #166534; }
.status-tag.offline { background: #fef2f2; color: #dc2626; }
.text-time { color: #64748b; }
.action-cell { text-align: right; }
.op-wrapper { display: flex; align-items: center; justify-content: flex-end; gap: 12px; }
.btn-text-danger { background: transparent; border: none; color: #ef4444; cursor: pointer; padding: 4px 8px; font-size: 14px; }
.divider { width: 1px; height: 14px; background: #e2e8f0; }
.detail-trigger { display: flex; align-items: center; gap: 4px; color: #0052d9; }
.view-detail { font-weight: 500; }
.expand-icon { color: #94a3b8; transition: transform 0.3s ease; font-size: 12px; }
.expand-icon.rotated { transform: rotate(90deg); }
.detail-container { padding: 20px; margin: 10px; background: #fcfdfe; border: 1px solid #edf2f7; border-radius: 8px; }
.chart-header { display: flex; align-items: center; gap: 8px; margin-bottom: 15px; color: #4a5568; font-size: 0.85rem; }
.pain-line-chart-wrapper { width: 100%; height: 200px; position: relative; }
</style>

