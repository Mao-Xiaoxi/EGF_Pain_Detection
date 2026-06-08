/** 管理员 API：用户与病人数据管理。 */

// src/api/admin.js
import api from '@/utils/http'


// 对应 3.4 删除用户
export function deleteUser(userId) {
  return api({
    url: `/admin/user/delete/${userId}`,
    method: 'delete'
  })
}


/**
 * 获取所有用户列表 (包含 admin, client, pending)
 * 对应接口：GET /api/admin/users
 */
export function getUserList() {
  return api({
    url: '/admin/users', // 匹配 vite.config.js 中的 /api 代理
    method: 'get'
  })
}

/**
 * 修改用户角色 (用于你界面上的“分配页面”按钮)
 * 对应接口：POST /api/admin/user/change-role/{user_id}
 */
export function changeUserRole(userId, role) {
  return api({
    url: `/admin/user/change-role/${userId}`,
    method: 'post',
    data: { role }
  })
}


// 获取系统所有病人数据接口
export const getAdminPatientList = () => {
  return api({
    url: '/admin/patients',
    method: 'GET'
  })
}

// 获取最近5条病人列表
export const getAdminRecentRecords = () => {
  return api({
    url: '/admin/detections/latest',
    method: 'GET'
  })
}


