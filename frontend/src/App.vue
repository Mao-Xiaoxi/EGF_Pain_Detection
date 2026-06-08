<!-- 根组件：路由视图与全站页面切换动画。 -->

<template>
  <div class="route-view">
    <router-view v-slot="{ Component, route }">
      <transition :name="pageTransition" mode="out-in">
        <component :is="Component" :key="route.path" class="route-page" />
      </transition>
    </router-view>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { resolveRouteTransition } from '@/composables/useRouteTransition'

const router = useRouter()
const pageTransition = ref('page-fade-up')

router.afterEach((to, from) => {
  pageTransition.value = resolveRouteTransition(from.path, to.path)
})

onMounted(() => {
  document.getElementById('app')?.classList.add('app-mounted')
})
</script>

<style>
.route-page {
  width: 100%;
  min-height: 100vh;
}
</style>
