/** 医生端 API：病人列表与检测推理上传。 */

import { api, uploadApi } from '@/utils/http'

export function getMyPatients() {
  return api.get('/client/patients')
}

export function getDetectionHistory() {
  return api.get('/client/detection/history')
}

export function inferAndSave(formData) {
  return uploadApi.post('/client/detection/infer-upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
}

export function deletePatient(patientId) {
  return api.delete(`/client/patient/delete/${patientId}`)
}

export function deleteDetection(recordId) {
  return api.delete(`/client/detection/delete/${recordId}`)
}
