import { ref } from 'vue'

export function useToast(duration = 3000) {
  const toastMessages = ref([])
  let timer = null

  const clearToast = () => {
    toastMessages.value = []
    if (timer) {
      clearTimeout(timer)
      timer = null
    }
  }

  const showToast = ({ title = '' }) => {
    toastMessages.value.push({ id: Date.now() + Math.random(), title })
    if (timer) clearTimeout(timer)
    timer = setTimeout(() => {
      toastMessages.value = []
      timer = null
    }, duration)
  }

  return {
    toastMessages,
    showToast,
    clearToast
  }
}

