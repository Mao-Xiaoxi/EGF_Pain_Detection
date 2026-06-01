<template>
  <AppShell
    :menu-items="SERVER_MENU_ITEMS"
    avatar-color="#dc2626"
    avatar-text="AD"
    logo-text="EGF SERVER"
    :username-label="`管理员: ${userStore.username || '未登录'}`"
    @logout="logout"
  >
    <router-view />
  </AppShell>
</template>

<script setup>
import { useUserStore } from '@/stores/user'
import AppShell from '@/components/layout/AppShell.vue'
import { SERVER_MENU_ITEMS } from '@/constants/app'

const userStore = useUserStore()

const logout = () => {
  if (confirm('退出系统？')) {
    userStore.logout()
    window.location.href = '/login'
  }
}
</script>

