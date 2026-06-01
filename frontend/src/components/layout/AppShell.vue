<template>
  <div class="shell-layout">
    <aside class="sidebar">
      <div class="logo">
        <div class="logo-icon">+</div>
        <span class="logo-text">{{ logoText }}</span>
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

      <div class="sidebar-footer" @click="$emit('logout')">
        <i class="fa fa-sign-out"></i>
        <span>退出系统</span>
      </div>
    </aside>

    <main class="main-content">
      <header class="top-header">
        <div class="user-info">
          <i class="fa fa-bell-o notification"></i>
          <div class="avatar" :style="{ background: avatarColor }">{{ avatarText }}</div>
          <span class="username">{{ usernameLabel }}</span>
        </div>
      </header>

      <div class="page-container">
        <slot />
      </div>
    </main>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'

defineEmits(['logout'])

const props = defineProps({
  menuItems: {
    type: Array,
    default: () => []
  },
  logoText: {
    type: String,
    default: ''
  },
  avatarText: {
    type: String,
    default: ''
  },
  avatarColor: {
    type: String,
    default: '#0052D9'
  },
  usernameLabel: {
    type: String,
    default: ''
  }
})

const router = useRouter()
const route = useRoute()

const currentPath = computed(() => route.path)

const navigateTo = (path) => {
  router.push(path)
}
</script>

<style scoped>
.shell-layout {
  display: flex;
  height: 100vh;
  background: #f8fafc;
}

.sidebar {
  width: 240px;
  display: flex;
  flex-direction: column;
  padding: 1.5rem 0;
  background: #1e293b;
  border-right: 1px solid #334155;
}

.logo {
  padding: 0 1.5rem 2rem;
  display: flex;
  align-items: center;
  gap: 10px;
  color: #fff;
  font-weight: bold;
}

.logo-icon {
  width: 30px;
  height: 30px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 6px;
  background: #0052d9;
  color: #fff;
}

.nav-menu {
  flex: 1;
  display: flex;
  flex-direction: column;
}

.nav-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 0.8rem 1.5rem;
  color: #94a3b8;
  cursor: pointer;
}

.nav-item.active {
  background: rgba(0, 82, 217, 0.2);
  color: #fff;
  border-right: 3px solid #0052d9;
  font-weight: 600;
}

.sidebar-footer {
  padding: 1rem 1.5rem;
  border-top: 1px solid #334155;
  color: #64748b;
  cursor: pointer;
}

.main-content {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.top-header {
  height: 64px;
  display: flex;
  align-items: center;
  justify-content: flex-end;
  padding: 0 2rem;
  background: #fff;
  border-bottom: 1px solid #e2e8f0;
}

.page-container {
  flex: 1;
  padding: 2rem;
  overflow-y: auto;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 15px;
}

.avatar {
  width: 36px;
  height: 36px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 50%;
  color: #fff;
  font-size: 0.75rem;
}
</style>

