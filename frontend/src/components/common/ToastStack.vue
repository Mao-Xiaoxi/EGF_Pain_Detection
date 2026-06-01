<template>
  <div v-if="messages.length > 0" class="toast-container">
    <div v-for="msg in messages" :key="msg.id" class="toast-item">
      <i class="fa fa-info-circle"></i>
      {{ msg.title }}
    </div>
  </div>
</template>

<script setup>
defineProps({
  messages: {
    type: Array,
    default: () => []
  }
})
</script>

<style scoped>
.toast-container {
  position: fixed;
  top: 20px;
  right: 20px;
  z-index: 9999;
}

.toast-item {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 10px;
  padding: 12px 20px;
  border-radius: 8px;
  background: #1e293b;
  color: #fff;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}
</style>

