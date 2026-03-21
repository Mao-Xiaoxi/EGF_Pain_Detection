import { defineStore } from 'pinia'

export const useUserStore = defineStore('user', {
  state: () => ({
    token: '',
    role: '', // client/server
    patientId: ''
  }),
  actions: {
    // 新增：设置用户信息
    setUser(userData: { token: string; role: string; patientId: string }) {
      this.token = userData.token
      this.role = userData.role
      this.patientId = userData.patientId
    },
    // 退出登录
    logout() {
      this.token = ''
      this.role = ''
      this.patientId = ''
    }
  }
})
