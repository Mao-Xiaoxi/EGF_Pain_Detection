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
 * 对应4.1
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

// 获取病人列表
export function getPatientList() {
  return request({
    url: '/admin/patients',
    method: 'get'
  })
}

// 获取最近5条病人列表
export function get5PatientList() {
  return request({
    url: '/admin/detections/latest',
    method: 'get'
  })
}