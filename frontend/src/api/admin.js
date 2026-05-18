// src/api/admin.js
import request from '@/utils/request'


// 对应 3.4 删除用户
export function deleteUser(userId) {
  return request({
    url: `/admin/user/delete/${userId}`,
    method: 'delete'
  })
}


/**
 * 获取所有用户列表 (包含 admin, client, pending)
 * 对应接口：GET /api/admin/users
 */
export function getUserList() {
  return request({
    url: '/admin/users', // 匹配 vite.config.js 中的 /api 代理
    method: 'get'
  })
}

/**
 * 修改用户角色 (用于你界面上的“分配页面”按钮)
 * 对应接口：POST /api/admin/user/change-role/{user_id}
 */
export function changeUserRole(userId, role) {
  return request({
    url: `/admin/user/change-role/${userId}`,
    method: 'post',
    data: { role }
  })
}


// 获取系统所有病人数据接口
export const getAdminPatientList = () => {
  return request({
    url: '/admin/patients',
    method: 'GET'
  })
}

// 获取最近5条病人列表
export const getAdminRecentRecords = () => {
  return request({
    url: '/admin/detections/latest',
    method: 'GET'
  })
}

/**
 * 对应 管理端删除病人数据
 * 接口：DELETE /api/admin/patient/delete/{patient_id}
 * 说明：由于使用了统一的封装好的 request，它会自动从你本地带上 Bearer Token 鉴权
 */
export function deletePatient(patientId) {
  return request({
    url: `/admin/patient/delete/${patientId}`,
    method: 'delete'
  })
}
