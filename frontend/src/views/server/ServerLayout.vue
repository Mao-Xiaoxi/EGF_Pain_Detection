<template>
  <div class="server-layout">
    <!-- 左侧导航栏 -->
    <aside class="sidebar">
      <div class="logo">
        <div class="logo-icon">+</div>
        <span class="logo-text">EGF SERVER</span>
      </div>
      
      <nav class="nav-menu">
        <div 
          v-for="item in menuItems" 
          :key="item.id" 
          class="nav-item" 
          :class="{ active: currentPath === item.path }"
          @click="navigateTo(item.path)"
        >
          <i :class="['fa', item.icon]"></i>
          <span>{{ item.name }}</span>
        </div>
      </nav>

      <div class="sidebar-footer" @click="logout">
        <i class="fa fa-sign-out"></i>
        <span>退出系统</span>
      </div>
    </aside>

    <!-- 右侧主内容区 -->
    <main class="main-content">
      <!-- 顶部功能头 -->
      <header class="top-header">
        <div class="user-info">
          <i class="fa fa-bell-o notification"></i>
          <div class="avatar">AD</div>
          <span class="username">管理员: {{ userStore.username || '未登录' }}</span>
        </div>
      </header>

      <div class="page-container">
        <router-view />
      </div>
    </main>
  </div>

  <!-- 页面提示通知 -->
  <div class="toast-container" v-if="toastMessages.length > 0">
    <div v-for="msg in toastMessages" :key="msg.id" class="toast-item">
      <i class="fa fa-info-circle"></i> {{ msg.title }}
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useUserStore } from '@/stores/user'
import { useRouter, useRoute } from 'vue-router'

const userStore = useUserStore()
const router = useRouter()
const route = useRoute()

const menuItems = [
  { id: 'dashboard', name: '工作台', icon: 'fa-dashboard', path: '/server/dashboard' },
  { id: 'patients', name: '病人管理', icon: 'fa-user-md', path: '/server/patients' },
  { id: 'users', name: '用户管理', icon: 'fa-users', path: '/server/users' }
]

const toastMessages = ref([])
let toastTimer = null

const currentPath = computed(() => route.path)

const navigateTo = (path) => {
  router.push(path)
}

const showToast = (options) => {
  const id = Date.now()
  toastMessages.value.push({ id, title: options.title || '' })
  if (toastTimer) clearTimeout(toastTimer)
  toastTimer = setTimeout(() => {
    toastMessages.value = []
  }, 3000)
}

const logout = () => {
  if (confirm('退出系统？')) {
    userStore.logout()
    window.location.href = '/login'
  }
}

onMounted(() => {
  userStore.initUser()
})
</script>

<style scoped>
.server-layout { display: flex; height: 100vh; background: #f8fafc; font-family: 'Inter', sans-serif; }
.sidebar { width: 240px; background: #1e293b; border-right: 1px solid #334155; display: flex; flex-direction: column; padding: 1.5rem 0; }
.logo { padding: 0 1.5rem 2rem; display: flex; align-items: center; gap: 10px; color: #fff; font-weight: bold; }
.logo-icon { background: #0052D9; color: white; width: 30px; height: 30px; border-radius: 6px; display: flex; align-items: center; justify-content: center; }

.nav-item { padding: 0.8rem 1.5rem; display: flex; align-items: center; gap: 12px; cursor: pointer; color: #94a3b8; }
.nav-item.active { background: rgba(0, 82, 217, 0.2); color: #fff; border-right: 3px solid #0052D9; font-weight: 600; }

.nav-menu {
  flex: 1;
  display: flex;
  flex-direction: column;
}
.sidebar-footer {
  padding: 1rem 1.5rem;
  border-top: 1px solid #334155;
  color: #64748b;
  cursor: pointer;
}

.main-content { flex: 1; display: flex; flex-direction: column; overflow: hidden; }
.top-header { height: 64px; background: #fff; border-bottom: 1px solid #e2e8f0; display: flex; align-items: center; justify-content: flex-end; padding: 0 2rem; }
.page-container { padding: 2rem; overflow-y: auto; }
.user-info {
  display: flex;
  align-items: center;
  gap: 15px;
}
.avatar {
  width: 36px; height: 36px;
  background: #dc2626;
  color: white;
  border-radius: 50%;
  display: flex; align-items: center; justify-content: center;
  font-size: 0.75rem;
}

/* 页面切换动画 */
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.2s ease;
}
.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}

/* Toast样式 */
.toast-container {
  position: fixed;
  top: 20px;
  right: 20px;
  z-index: 9999;
}
.toast-item {
  background: #1e293b;
  color: #fff;
  padding: 12px 20px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  gap: 8px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}
</style>