<template>
  <AppShell
    :menu-items="CLIENT_MENU_ITEMS"
    avatar-color="#0052D9"
    avatar-text="MD"
    logo-text="EGF CLIENT"
    :username-label="`医生: ${userStore.username || '未登录'}`"
    @logout="logout"
  >
    <router-view />
  </AppShell>
</template>

<script setup>
import { useUserStore } from '@/stores/user'
import AppShell from '@/components/layout/AppShell.vue'
import { CLIENT_MENU_ITEMS } from '@/constants/app'

const userStore = useUserStore()

const logout = () => {
  if (confirm('退出系统？')) {
    userStore.logout()
    window.location.href = '/login'
  }
}
</script>

