import { onBeforeUnmount } from 'vue'

export function usePolling(callback, interval = 60000) {
  let timer = null

  const stopPolling = () => {
    if (timer) {
      clearInterval(timer)
      timer = null
    }
  }

  const startPolling = () => {
    stopPolling()
    timer = setInterval(callback, interval)
  }

  onBeforeUnmount(stopPolling)

  return {
    startPolling,
    stopPolling
  }
}

