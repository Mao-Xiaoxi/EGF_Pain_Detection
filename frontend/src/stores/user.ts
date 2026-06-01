import { defineStore } from 'pinia'
import { clearAuthSession } from '@/utils/auth'
import { getAccessToken, getStoredRole, getStoredUsername } from '@/utils/storage'

export const useUserStore = defineStore('user', {
  state: () => ({
    token: '',
    role: '',
    patientId: '',
    username: ''
  }),
  actions: {
    setUser(userData: { token: string; role: string; patientId: string; username: string }) {
      this.token = userData.token
      this.role = userData.role
      this.patientId = userData.patientId
      this.username = userData.username
    },
    initUser() {
      const token = getAccessToken()
      const role = getStoredRole()
      const username = getStoredUsername()

      if (token) {
        this.token = token
        this.role = role || ''
        this.username = username || ''
        this.patientId = username || ''
      }
    },
    logout() {
      clearAuthSession()
      this.token = ''
      this.role = ''
      this.patientId = ''
      this.username = ''
    }
  }
})

