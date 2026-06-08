<!-- 工作台内 Tab 面板切换过渡动画组件。 -->

<template>
  <transition :name="panelTransition" mode="out-in">
    <slot />
  </transition>
</template>

<script setup>
import { ref, watch } from 'vue'

const props = defineProps({
  tabKey: {
    type: String,
    required: true,
  },
  tabsOrder: {
    type: Object,
    default: () => ({}),
  },
})

const panelTransition = ref('panel-fade')
let previousKey = props.tabKey

watch(
  () => props.tabKey,
  (next, prev) => {
    const fromKey = prev ?? previousKey
    const nextIdx = props.tabsOrder[next] ?? 0
    const fromIdx = props.tabsOrder[fromKey] ?? 0

    if (nextIdx > fromIdx) panelTransition.value = 'panel-slide-forward'
    else if (nextIdx < fromIdx) panelTransition.value = 'panel-slide-back'
    else panelTransition.value = 'panel-fade'

    previousKey = next
  },
)
</script>
