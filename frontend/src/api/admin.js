import request from '@/utils/request'

export function deleteUser(userId) {
  return request({
    url: `/admin/user/delete/${userId}`,
    method: 'delete'
  })
}

export function getUserList() {
  return request({
    url: '/admin/users',
    method: 'get'
  })
}

export function changeUserRole(userId, role) {
  return request({
    url: `/admin/user/change-role/${userId}`,
    method: 'post',
    data: { role }
  })
}

export const getAdminPatientList = () => {
  return request({
    url: '/admin/patients',
    method: 'GET'
  })
}

export const getAdminRecentRecords = () => {
  return request({
    url: '/admin/detections/latest',
    method: 'GET'
  })
}

export const createUser = (data) => {
  return request({
    url: '/admin/user/create',
    method: 'post',
    data
  })
}

export function deletePatient(patientId) {
  return request({
    url: `/admin/patient/delete/${patientId}`,
    method: 'delete'
  })
}

