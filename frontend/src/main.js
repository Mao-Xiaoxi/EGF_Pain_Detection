// frontend/src/main.js
import { createApp } from 'vue'
import router from '@/router'  // 导入路由
import { createPinia } from 'pinia'
import App from './App.vue'    // 导入根组件
//import '@fortawesome/font-awesome-free/css/all.min.css'

// 创建Vue实例并挂载路由
const app = createApp(App)
app.use(createPinia()) 
app.use(router)
app.mount('#app')  // 挂载到index.html的#app节点