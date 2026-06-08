/** Pinia 用户状态：Token、角色与本地持久化。 */

import { defineStore } from 'pinia'

export const useUserStore = defineStore('user', {
  state: () => ({
    token: '',
    role: '', // client/server
    patientId: '',
    username: ''
  }),
  actions: {
    // 新增：设置用户信息
    setUser(userData: { token: string; role: string; patientId: string; username: string }) {
      this.token = userData.token
      this.role = userData.role
      this.patientId = userData.patientId
      this.username = userData.username
    },
    // 新增：初始化方法，从本地存储恢复数据
    initUser() {
    const token = localStorage.getItem('access_token')
    const role = localStorage.getItem('role')
    const username = localStorage.getItem('username') // 确保登录时存了这一项
    if (token) {
      this.token = token
      this.role = role || ''
      this.username = username || ''
      this.patientId = username || ''
    }
    },
    // 退出登录
    logout() {
      localStorage.removeItem('access_token')
      localStorage.removeItem('role')
      localStorage.removeItem('username')
      this.token = ''
      this.role = ''
      this.patientId = ''
      this.username = ''
    }
  }
})
