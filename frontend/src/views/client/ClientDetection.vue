<template>
  <div class="detection-view">
    <section class="welcome-section">
      <h2>实时疼痛监测</h2>
      <p>
        当前监测状态：
        <span :class="statusClass">
          {{ analysisStatusText }}
        </span>
      </p>

      <div class="stat-cards">
        <div class="stat-card" style="position: relative;">
          <span class="stat-label">当前疼痛指数预测</span>
          <div class="card-actions-top-right">
            <button class="view-details-btn" :disabled="!lastAnalysisDetails" @click="isDetailModalShow = true">
              <i class="fa fa-info-circle"></i> 查看结果详情
            </button>
            <button class="reset-analysis-btn" :disabled="painLevel === null" @click="handleResetAnalysis">
              <i class="fa fa-refresh"></i> 重置检测
            </button>
          </div>

          <div class="pain-value-row">
            <template v-if="painLevel !== null">
              <span class="stat-value" :style="{ color: getPainColor() }">{{ Number(painLevel).toFixed(1) }}</span>
              <span class="pain-unit">/ 4.0</span>
            </template>
            <template v-else>
              <span class="stat-value empty-value">待检测</span>
            </template>
            <span :class="['pain-badge', getPainLevelClass()]">{{ getPainLevelText() }}</span>
          </div>

          <div v-if="painLevel !== null" class="progress-track">
            <div class="progress-fill" :style="{ width: `${(painLevel / 4) * 100}%`, background: getPainColor() }"></div>
          </div>
        </div>

        <div class="stat-card analysis-action-card">
          <span class="stat-label">监测配置与患者信息</span>
          <div class="config-card-content">
            <div class="status-tip">
              <i class="fa fa-info-circle"></i>
              <span>请上传视频、GSR 和 ECG 数据后，再开始疼痛等级分析。</span>
            </div>
            <button class="start-analysis-btn" :disabled="!canStartAnalysis || isAnalyzing" @click="handleStartAnalysis">
              <i :class="['fa', isAnalyzing ? 'fa-spinner fa-spin' : 'fa-magic']"></i>
              {{ isAnalyzing ? '正在深度分析中...' : '计算疼痛等级' }}
            </button>
          </div>
        </div>
      </div>
    </section>

    <div class="monitoring-grid">
      <div class="data-table-container module-card">
        <div class="card-header-flex">
          <h3 class="card-title"><i class="fa fa-video-camera"></i> 视频分析窗口</h3>
          <button class="primary-btn-sm" @click="videoFileInput?.click()">
            <i class="fa fa-upload"></i> 上传视频
          </button>
          <input ref="videoFileInput" type="file" hidden accept="video/*" @change="handleVideoUpload" />
        </div>
        <div class="video-container">
          <div v-if="!videoUrl" class="empty-state-placeholder">
            <i class="fa fa-file-video-o"></i>
            <p>请上传患者监控视频以进行疼痛检测</p>
          </div>
          <video v-else :src="videoUrl" controls class="main-video-player"></video>
        </div>
      </div>

      <div class="waveform-section">
        <div class="data-table-container module-card">
          <div class="card-header-flex">
            <h3 class="card-title"><i class="fa fa-bolt"></i> 皮肤电信号 (GSR)</h3>
            <button class="primary-btn-sm" @click="gsrFileInput?.click()">
              <i class="fa fa-upload"></i> 上传 GSR
            </button>
            <input ref="gsrFileInput" type="file" hidden accept=".csv,.xlsx,.xls" @change="handleGsrUpload" />
          </div>
          <div class="chart-wrapper">
            <div v-if="!hasGsrData" class="empty-state-placeholder sm">
              <i class="fa fa-line-chart"></i>
            </div>
            <canvas id="gsrChart" :class="{ hidden: !hasGsrData }"></canvas>
          </div>
        </div>

        <div class="data-table-container module-card">
          <div class="card-header-flex">
            <h3 class="card-title"><i class="fa fa-heartbeat"></i> 心电信号 (ECG)</h3>
            <button class="primary-btn-sm" @click="ecgFileInput?.click()">
              <i class="fa fa-upload"></i> 上传 ECG
            </button>
            <input ref="ecgFileInput" type="file" hidden accept=".csv,.xlsx,.xls" @change="handleEcgUpload" />
          </div>
          <div class="chart-wrapper">
            <div v-if="!hasEcgData" class="empty-state-placeholder sm">
              <i class="fa fa-area-chart"></i>
            </div>
            <canvas id="ecgChart" :class="{ hidden: !hasEcgData }"></canvas>
          </div>
        </div>
      </div>
    </div>

    <BaseModal :show="isDetailModalShow" title="多模态疼痛监测详细报告" icon="fa-file-text-o" max-width="720px" @close="isDetailModalShow = false">
      <template #default>
        <div v-if="lastAnalysisDetails" class="modal-scroll-body">
          <div class="report-section highlight">
            <h4 class="section-title"><i class="fa fa-compress"></i> 决策层融合结果</h4>
            <table class="report-table">
              <tbody>
                <tr>
                  <td class="lbl">融合计算方法:</td>
                  <td><span class="badge-blue">{{ lastAnalysisDetails.fusion_method || '未知' }}</span></td>
                  <td class="lbl">最终疼痛等级:</td>
                  <td>
                    <span class="badge-pain" :style="{ backgroundColor: getPainLevelColor(lastAnalysisDetails.pain_level) }">
                      {{ lastAnalysisDetails.pain_level }}
                    </span>
                  </td>
                </tr>
                <tr>
                  <td class="lbl">综合概率分布:</td>
                  <td colspan="3" class="prob-row">
                    <div v-for="(p, index) in lastAnalysisDetails.prob || []" :key="index" class="prob-item">
                      <span class="p-idx">{{ index }}级</span>
                      <span class="p-val">{{ (p * 100).toFixed(1) }}%</span>
                    </div>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>

          <div class="report-section">
            <h4 class="section-title"><i class="fa fa-pie-chart"></i> 独立模态监测数据</h4>
            <div class="sub-model-grid">
              <div v-if="lastAnalysisDetails.details?.ecg" class="sub-model-card">
                <div class="sub-title ecg-border"><i class="fa fa-heartbeat"></i> ECG 心电模型</div>
                <div class="sub-level">预测等级: <strong>{{ lastAnalysisDetails.details.ecg.pain_level }} 级</strong></div>
                <div class="sub-prob-title">概率分布:</div>
                <div class="sub-prob-list">
                  <div v-for="(p, idx) in lastAnalysisDetails.details.ecg.prob" :key="idx" class="sub-prob-line">
                    <span>{{ idx }}级</span>
                    <div class="mini-progress"><div class="mini-fill ecg-bg" :style="{ width: `${p * 100}%` }"></div></div>
                    <span class="mini-num">{{ (p * 100).toFixed(0) }}%</span>
                  </div>
                </div>
              </div>

              <div v-if="lastAnalysisDetails.details?.gsr" class="sub-model-card">
                <div class="sub-title gsr-border"><i class="fa fa-bolt"></i> GSR 皮肤电模型</div>
                <div class="sub-level">预测等级: <strong>{{ lastAnalysisDetails.details.gsr.pain_level }} 级</strong></div>
                <div class="sub-prob-title">概率分布:</div>
                <div class="sub-prob-list">
                  <div v-for="(p, idx) in lastAnalysisDetails.details.gsr.prob" :key="idx" class="sub-prob-line">
                    <span>{{ idx }}级</span>
                    <div class="mini-progress"><div class="mini-fill gsr-bg" :style="{ width: `${p * 100}%` }"></div></div>
                    <span class="mini-num">{{ (p * 100).toFixed(0) }}%</span>
                  </div>
                </div>
              </div>

              <div v-if="lastAnalysisDetails.details?.facial" class="sub-model-card">
                <div class="sub-title facial-border"><i class="fa fa-video-camera"></i> 面部视频模型</div>
                <div class="sub-level">预测等级: <strong>{{ lastAnalysisDetails.details.facial.pain_level }} 级</strong></div>
                <div class="sub-prob-title">概率分布:</div>
                <div class="sub-prob-list">
                  <div v-for="(p, idx) in lastAnalysisDetails.details.facial.prob" :key="idx" class="sub-prob-line">
                    <span>{{ idx }}级</span>
                    <div class="mini-progress"><div class="mini-fill facial-bg" :style="{ width: `${p * 100}%` }"></div></div>
                    <span class="mini-num">{{ (p * 100).toFixed(0) }}%</span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </template>
      <template #footer>
        <button class="modal-close-btn" @click="isDetailModalShow = false">返回检测页面</button>
      </template>
    </BaseModal>

    <BaseModal :show="isConfigModalShow" title="监测配置与患者信息" icon="fa-cog" max-width="520px" @close="closeConfigModal">
      <template #default>
        <div class="config-form">
          <div class="form-item">
            <label class="form-item-label">患者姓名</label>
            <input v-model="modalPatientName" type="text" placeholder="请输入患者真实姓名" class="patient-name-input-v2" />
          </div>

          <div class="form-item">
            <label class="form-item-label">算法融合方法</label>
            <select v-model="modalFusionMethod" class="fusion-method-select-v2">
              <option value="average">average (平均)</option>
              <option value="weighted">weighted (加权)</option>
              <option value="vote">vote (投票)</option>
            </select>
          </div>
        </div>
      </template>
      <template #footer>
        <button class="modal-close-btn cancel-btn" @click="closeConfigModal" :disabled="isConfigLoading">取消</button>
        <button class="modal-close-btn" @click="confirmConfigAndStart" :disabled="isConfigLoading">
          <i v-if="isConfigLoading" class="fa fa-spinner fa-spin"></i>
          <i v-else class="fa fa-check"></i>
          {{ isConfigLoading ? '正在分析中...' : '确认并开始分析' }}
        </button>
      </template>
    </BaseModal>

    <ToastStack :messages="toastMessages" />
  </div>
</template>

<script setup>
import { computed, onBeforeUnmount, ref } from 'vue'
import * as XLSX from 'xlsx'
import Chart from 'chart.js/auto'
import BaseModal from '@/components/common/BaseModal.vue'
import ToastStack from '@/components/common/ToastStack.vue'
import { useToast } from '@/composables/useToast'
import { uploadDetectionFiles } from '@/api/client'

defineOptions({
  name: 'ClientDetection'
})

const painLevel = ref(null)
const isDetailModalShow = ref(false)
const lastAnalysisDetails = ref(null)
const analysisStatus = ref('idle')
const videoUrl = ref(null)
const hasGsrData = ref(false)
const hasEcgData = ref(false)
const isAnalyzing = ref(false)
const isConfigLoading = ref(false)
const isConfigModalShow = ref(false)
const modalPatientName = ref('')
const modalFusionMethod = ref('average')
const targetPatientName = ref('')
const selectedFusionMethod = ref('average')
const videoFileInput = ref(null)
const ecgFileInput = ref(null)
const gsrFileInput = ref(null)
const rawVideoFile = ref(null)
const rawGsrFile = ref(null)
const rawEcgFile = ref(null)
const { toastMessages, showToast } = useToast()

let ecgChartInstance = null
let gsrChartInstance = null

const canStartAnalysis = computed(() => Boolean(videoUrl.value && hasGsrData.value && hasEcgData.value))

const analysisStatusText = computed(() => {
  if (analysisStatus.value === 'analyzing') return '正在分析...'
  if (analysisStatus.value === 'finished') return '分析结束'
  return '待机中'
})

const statusClass = computed(() => ({
  'text-green': analysisStatus.value === 'analyzing',
  'text-blue': analysisStatus.value === 'finished',
  'text-gray': analysisStatus.value === 'idle'
}))

const getPainColor = () => {
  if (painLevel.value === null) return '#94a3b8'
  if (painLevel.value >= 4) return '#991111'
  if (painLevel.value >= 3) return '#ef4444'
  if (painLevel.value >= 2) return '#f59e0b'
  if (painLevel.value >= 1) return '#eab308'
  return '#10b981'
}

const getPainLevelText = () => {
  if (painLevel.value === null) return '待检测'
  if (painLevel.value >= 4) return '极度疼痛'
  if (painLevel.value >= 3) return '重度疼痛'
  if (painLevel.value >= 2) return '中度疼痛'
  if (painLevel.value >= 1) return '轻度疼痛'
  return '无疼痛'
}

const getPainLevelClass = () => {
  if (painLevel.value === null) return 'idle'
  if (painLevel.value >= 3) return 'danger'
  if (painLevel.value >= 1) return 'warning'
  return 'success'
}

const getPainLevelColor = (level) => {
  if (level >= 3) return '#ef4444'
  if (level >= 1) return '#f59e0b'
  return '#10b981'
}

const createLineChart = (canvasId, label, data, color) => {
  const canvas = document.getElementById(canvasId)
  if (!canvas) return null

  return new Chart(canvas.getContext('2d'), {
    type: 'line',
    data: {
      labels: Array.from({ length: data.length }, (_, index) => index),
      datasets: [{
        label,
        data,
        borderColor: color,
        borderWidth: 1.5,
        pointRadius: 0,
        fill: false,
        tension: 0.1
      }]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      scales: { x: { display: false }, y: { beginAtZero: false } },
      plugins: { legend: { display: false } }
    }
  })
}

const extractSignalValues = async (file, signalKeys) => {
  const data = await file.arrayBuffer()
  const workbook = XLSX.read(data)
  const worksheet = workbook.Sheets[workbook.SheetNames[0]]
  const jsonData = XLSX.utils.sheet_to_json(worksheet)

  return jsonData
    .map((row) => {
      const key = signalKeys.find((item) => row[item] !== undefined)
      return key ? row[key] : Object.values(row)[0]
    })
    .filter((value) => !Number.isNaN(parseFloat(value)))
    .map((value) => Number(value))
}

const handleVideoUpload = (event) => {
  const file = event.target.files?.[0]
  if (!file) return

  rawVideoFile.value = file
  if (videoUrl.value) {
    URL.revokeObjectURL(videoUrl.value)
  }
  videoUrl.value = URL.createObjectURL(file)
  showToast({ title: '视频已加载' })
}

const handleGsrUpload = async (event) => {
  const file = event.target.files?.[0]
  if (!file) return

  rawGsrFile.value = file
  try {
    const values = await extractSignalValues(file, ['gsr', 'Gsr', 'GSR'])
    if (values.length > 0) {
      hasGsrData.value = true
      if (gsrChartInstance) gsrChartInstance.destroy()
      gsrChartInstance = createLineChart('gsrChart', 'GSR', values, '#0052D9')
      showToast({ title: 'GSR 数据同步成功' })
    }
  } catch (error) {
    showToast({ title: 'GSR 文件格式错误' })
  }
}

const handleEcgUpload = async (event) => {
  const file = event.target.files?.[0]
  if (!file) return

  rawEcgFile.value = file
  try {
    const values = await extractSignalValues(file, ['ecg', 'Ecg', 'ECG'])
    if (values.length > 0) {
      hasEcgData.value = true
      if (ecgChartInstance) ecgChartInstance.destroy()
      ecgChartInstance = createLineChart('ecgChart', 'ECG', values, '#ef4444')
      showToast({ title: 'ECG 数据同步成功' })
    }
  } catch (error) {
    showToast({ title: 'ECG 文件格式错误' })
  }
}

const refreshData = () => {
  if (videoUrl.value) {
    URL.revokeObjectURL(videoUrl.value)
  }

  videoUrl.value = null
  rawVideoFile.value = null
  rawGsrFile.value = null
  rawEcgFile.value = null
  hasEcgData.value = false
  hasGsrData.value = false
  painLevel.value = null
  lastAnalysisDetails.value = null
  analysisStatus.value = 'idle'
  targetPatientName.value = ''
  selectedFusionMethod.value = 'average'
  modalPatientName.value = ''
  modalFusionMethod.value = 'average'

  if (ecgChartInstance) {
    ecgChartInstance.destroy()
    ecgChartInstance = null
  }

  if (gsrChartInstance) {
    gsrChartInstance.destroy()
    gsrChartInstance = null
  }
}

const handleResetAnalysis = () => {
  refreshData()
  showToast({ title: '已重置，请重新上传文件并检测' })
}

const handleStartAnalysis = () => {
  if (!canStartAnalysis.value) return
  modalPatientName.value = targetPatientName.value
  modalFusionMethod.value = selectedFusionMethod.value
  isConfigModalShow.value = true
}

const closeConfigModal = () => {
  if (isConfigLoading.value) return
  isConfigModalShow.value = false
}

const confirmConfigAndStart = async () => {
  if (!modalPatientName.value.trim()) {
    showToast({ title: '请输入患者姓名' })
    return
  }

  targetPatientName.value = modalPatientName.value.trim()
  selectedFusionMethod.value = modalFusionMethod.value
  isConfigLoading.value = true
  isAnalyzing.value = true
  analysisStatus.value = 'analyzing'

  const formData = new FormData()
  formData.append('video', rawVideoFile.value)
  formData.append('ecg', rawEcgFile.value)
  formData.append('gsr', rawGsrFile.value)
  formData.append('fusion_method', selectedFusionMethod.value)
  formData.append('patient_name', targetPatientName.value)

  try {
    const result = await uploadDetectionFiles(formData)
    const details = result.data || result
    const returnedPainLevel = details?.pain_level

    if (returnedPainLevel === undefined || returnedPainLevel === null) {
      showToast({ title: '后端未返回疼痛等级数据' })
      analysisStatus.value = 'idle'
      return
    }

    painLevel.value = Number(returnedPainLevel)
    lastAnalysisDetails.value = details
    analysisStatus.value = 'finished'
    isConfigModalShow.value = false
    showToast({ title: '分析完成' })
  } catch (error) {
    console.error('API Error:', error)
    analysisStatus.value = 'idle'
    showToast({ title: '分析失败，请检查后端服务' })
  } finally {
    isConfigLoading.value = false
    isAnalyzing.value = false
  }
}

onBeforeUnmount(() => {
  if (videoUrl.value) URL.revokeObjectURL(videoUrl.value)
  if (ecgChartInstance) ecgChartInstance.destroy()
  if (gsrChartInstance) gsrChartInstance.destroy()
})
</script>

<style scoped>
.detection-view { width: 100%; }
.welcome-section { margin-bottom: 2rem; }
.text-green { color: #10b981; font-weight: bold; }
.text-gray { color: #94a3b8; }
.text-blue { color: #6996eb; font-weight: bold; }
.stat-cards { display: flex; gap: 20px; margin-top: 1.5rem; }
.stat-card { background: #fff; padding: 1.5rem; border-radius: 12px; border: 1px solid #e2e8f0; flex: 1; }
.stat-label { color: #64748b; font-size: 0.9rem; }
.pain-value-row { display: flex; align-items: baseline; gap: 8px; margin: 10px 0; }
.stat-value { font-size: 2rem; font-weight: 800; }
.empty-value { color: #94a3b8; font-size: 1.2rem; font-weight: 500; }
.pain-unit { color: #94a3b8; }
.pain-badge { padding: 4px 8px; border-radius: 6px; font-size: 12px; font-weight: bold; }
.pain-badge.success { background: #dcfce7; color: #166534; }
.pain-badge.warning { background: #fef3c7; color: #92400e; }
.pain-badge.danger { background: #fee2e2; color: #991b1b; }
.pain-badge.idle { background: #f1f5f9; color: #64748b; }
.progress-track { height: 8px; background: #f1f5f9; border-radius: 4px; overflow: hidden; margin-top: 10px; }
.progress-fill { height: 100%; transition: 0.5s ease; }
.card-actions-top-right { position: absolute; top: 15px; right: 15px; display: flex; gap: 8px; }
.view-details-btn, .reset-analysis-btn { background: transparent; border: 1px solid #0052D9; color: #0052D9; padding: 5px 12px; font-size: 13px; font-weight: 500; border-radius: 6px; cursor: pointer; transition: all 0.2s ease; display: flex; align-items: center; gap: 4px; white-space: nowrap; }
.view-details-btn:hover:not(:disabled), .reset-analysis-btn:hover:not(:disabled) { background: rgba(0, 82, 217, 0.05); transform: translateY(-1px); }
.view-details-btn:disabled, .reset-analysis-btn:disabled { border-color: #cbd5e0; color: #94a3b8; cursor: not-allowed; transform: none; }
.reset-analysis-btn { border-color: #94a3b8; color: #64748b; }
.reset-analysis-btn:hover:not(:disabled) { background: #f8fafc; border-color: #64748b; color: #334155; }
.monitoring-grid { display: grid; grid-template-columns: 1.6fr 1fr; gap: 24px; }
.module-card { background: white; border-radius: 12px; border: 1px solid #e2e8f0; padding: 1.5rem; }
.card-header-flex { display: flex; justify-content: space-between; align-items: center; margin-bottom: 1rem; }
.video-container { background: #0f172a; border-radius: 8px; aspect-ratio: 16 / 9; display: flex; align-items: center; justify-content: center; overflow: hidden; }
.empty-state-placeholder { height: 100%; display: flex; flex-direction: column; justify-content: center; align-items: center; color: #94a3b8; gap: 12px; }
.empty-state-placeholder.sm { height: 120px; }
.main-video-player { width: 100%; height: 100%; }
.chart-wrapper { height: 150px; position: relative; }
.waveform-section { display: flex; flex-direction: column; gap: 20px; }
.hidden { display: none; }
canvas { width: 100% !important; height: 100% !important; }
.primary-btn-sm { background: #0052D9; color: white; border: none; padding: 6px 12px; border-radius: 6px; cursor: pointer; font-size: 0.85rem; }
.status-tip { margin-bottom: 12px; color: #64748b; font-size: 0.9rem; display: flex; align-items: center; gap: 8px; }
.start-analysis-btn { width: 100%; justify-content: center; background: linear-gradient(135deg, #0052D9 0%, #003eb3 100%); color: white; border: none; padding: 12px 24px; border-radius: 8px; font-weight: 600; cursor: pointer; display: flex; align-items: center; gap: 10px; transition: all 0.3s ease; box-shadow: 0 4px 12px rgba(0, 82, 217, 0.3); }
.start-analysis-btn:hover:not(:disabled) { transform: translateY(-2px); box-shadow: 0 6px 15px rgba(0, 82, 217, 0.4); }
.start-analysis-btn:disabled { background: #cbd5e0; cursor: not-allowed; box-shadow: none; }
.modal-scroll-body { max-height: 60vh; overflow-y: auto; }
.modal-close-btn { background: #0052D9; color: white; border: none; padding: 10px 20px; border-radius: 8px; cursor: pointer; font-weight: 500; }
.cancel-btn { background: #e2e8f0; color: #64748b; }
.report-section { margin-bottom: 20px; }
.report-section.highlight { background: #f8fafc; padding: 16px; border-radius: 8px; }
.section-title { font-size: 14px; font-weight: 600; color: #1e293b; margin-bottom: 12px; display: flex; align-items: center; gap: 8px; }
.report-table { width: 100%; border-collapse: collapse; }
.report-table td { padding: 8px 12px; border-bottom: 1px solid #e2e8f0; }
.report-table .lbl { font-weight: 500; color: #64748b; width: 30%; }
.badge-blue { background: #dbeafe; color: #1d4ed8; padding: 4px 8px; border-radius: 4px; font-size: 12px; }
.badge-pain { padding: 4px 12px; border-radius: 4px; font-size: 12px; font-weight: bold; color: white; }
.prob-row { display: flex; gap: 16px; }
.prob-item { display: flex; flex-direction: column; align-items: center; gap: 4px; }
.p-idx { font-size: 12px; color: #64748b; }
.p-val { font-size: 14px; font-weight: bold; color: #1e293b; }
.sub-model-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; }
.sub-model-card { background: #f8fafc; padding: 16px; border-radius: 8px; }
.sub-title { font-size: 12px; font-weight: 600; margin-bottom: 8px; padding-bottom: 8px; border-bottom: 2px solid; }
.sub-title.ecg-border { border-color: #ef4444; color: #dc2626; }
.sub-title.gsr-border { border-color: #0052D9; color: #1d4ed8; }
.sub-title.facial-border { border-color: #8b5cf6; color: #7c3aed; }
.sub-level { font-size: 13px; color: #1e293b; margin-bottom: 8px; }
.sub-prob-title { font-size: 11px; color: #64748b; margin-bottom: 8px; }
.sub-prob-list { display: flex; flex-direction: column; gap: 6px; }
.sub-prob-line { display: flex; align-items: center; gap: 8px; font-size: 11px; }
.mini-progress { flex: 1; height: 6px; background: #e2e8f0; border-radius: 3px; overflow: hidden; }
.mini-fill { height: 100%; border-radius: 3px; }
.mini-fill.ecg-bg { background: #ef4444; }
.mini-fill.gsr-bg { background: #0052D9; }
.mini-fill.facial-bg { background: #8b5cf6; }
.mini-num { width: 35px; text-align: right; color: #64748b; }
.config-form { display: flex; flex-direction: column; gap: 16px; }
.form-item { display: flex; flex-direction: column; gap: 8px; }
.form-item-label { font-size: 13px; font-weight: 500; color: #334155; }
.patient-name-input-v2, .fusion-method-select-v2 { padding: 10px 12px; border: 1px solid #e2e8f0; border-radius: 8px; font-size: 14px; outline: none; }
.patient-name-input-v2:focus, .fusion-method-select-v2:focus { border-color: #0052D9; box-shadow: 0 0 0 2px rgba(0, 82, 217, 0.1); }
</style>
