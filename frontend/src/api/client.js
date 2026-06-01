import request from '@/utils/request'

export function getClientPatients() {
  return request({
    url: '/client/patients',
    method: 'get'
  })
}

export function deleteClientPatient(patientId) {
  return request({
    url: `/client/patient/delete/${patientId}`,
    method: 'delete'
  })
}

export function uploadDetectionFiles(formData) {
  return request({
    url: '/client/detection/infer-upload',
    method: 'post',
    headers: {
      'Content-Type': 'multipart/form-data'
    },
    data: formData
  })
}

