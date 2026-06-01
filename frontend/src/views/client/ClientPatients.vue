<template>
  <PatientRecordsTable
    action-text="新建病例"
    :patients="patientList"
    @action="goToDetection"
    @delete="handleDeleteUser"
  />
  <ToastStack :messages="toastMessages" />
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import PatientRecordsTable from '@/components/patients/PatientRecordsTable.vue'
import ToastStack from '@/components/common/ToastStack.vue'
import { deleteClientPatient, getClientPatients } from '@/api/client'
import { usePolling } from '@/composables/usePolling'
import { useToast } from '@/composables/useToast'

defineOptions({
  name: 'ClientPatients'
})

const router = useRouter()
const patientList = ref([])
const { toastMessages, showToast } = useToast()

const goToDetection = () => {
  router.push('/client/detection')
}

const fetchPatientList = async () => {
  try {
    const response = await getClientPatients()
    patientList.value = response.data || []
  } catch (error) {
    console.error('Fetch patients error:', error)
    showToast({ title: '获取数据失败' })
  }
}

const handleDeleteUser = async (patientId) => {
  if (!confirm(`确定要删除患者 ${patientId} 的全部检测记录吗？此操作不可逆。`)) {
    return
  }

  try {
    const response = await deleteClientPatient(patientId)
    showToast({ title: response.msg || '删除成功' })
    await fetchPatientList()
  } catch (error) {
    console.error('Delete patient error:', error)
    showToast({ title: '删除失败，请检查后端服务' })
  }
}

const { startPolling } = usePolling(fetchPatientList)

onMounted(async () => {
  await fetchPatientList()
  startPolling()
})
</script>

