<template>
  <div class="search-filter-card">
    <div class="search-row">
      <div class="input-group">
        <i class="fa fa-search"></i>
        <input
          :value="modelValue"
          :placeholder="placeholder"
          class="filter-input"
          type="text"
          @input="$emit('update:modelValue', $event.target.value)"
          @keyup.enter="$emit('search')"
        />
      </div>
      <div class="button-group">
        <button class="search-btn" @click="$emit('search')">查询</button>
        <button class="reset-btn" @click="$emit('reset')">重置</button>
      </div>
      <slot />
    </div>
  </div>
</template>

<script setup>
defineProps({
  modelValue: {
    type: String,
    default: ''
  },
  placeholder: {
    type: String,
    default: ''
  }
})

defineEmits(['update:modelValue', 'search', 'reset'])
</script>

<style scoped>
.search-filter-card {
  background: white;
  padding: 16px 24px;
  border-radius: 12px;
  margin-bottom: 24px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.05);
}

.search-row {
  display: flex;
  align-items: center;
  gap: 16px;
  flex-wrap: wrap;
}

.input-group {
  position: relative;
  display: flex;
  align-items: center;
  background: #f1f5f9;
  border-radius: 8px;
  padding: 0 12px;
  width: 260px;
}

.input-group i {
  color: #94a3b8;
}

.filter-input {
  width: 100%;
  padding: 10px;
  border: none;
  outline: none;
  background: transparent;
}

.button-group {
  display: flex;
  gap: 8px;
}

.search-btn,
.reset-btn {
  height: 38px;
  padding: 0 20px;
  border-radius: 8px;
  font-size: 14px;
  cursor: pointer;
  transition: 0.2s;
  display: flex;
  align-items: center;
  justify-content: center;
}

.search-btn {
  background: #1e293b;
  color: white;
  border: none;
}

.reset-btn {
  background: white;
  color: #64748b;
  border: 1px solid #e2e8f0;
}
</style>

