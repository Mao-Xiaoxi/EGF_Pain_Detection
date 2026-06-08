<!-- 管理员后台：全局概览、病人与用户管理。 -->

<template>
  <div class="server-layout">
    <!-- 左侧导航栏 -->
    <aside class="sidebar">
      <div class="logo">
        <div class="logo-icon">+</div>
        <span class="logo-text">EGF Server</span>
      </div>
      
      <nav class="nav-menu">
        <div 
          v-for="item in menuItems" 
          :key="item.id" 
          class="nav-item" 
          :class="{ active: currentTab === item.id }"
          @click="switchTab(item.id)"
        >
          <i :class="['fa', item.icon]"></i>
          <span>{{ item.name }}</span>
        </div>
      </nav>

      <div class="sidebar-footer" @click="logout">
        <i class="fa fa-sign-out"></i>
        <span>退出登录</span>
      </div>
    </aside>

    <!-- 右侧主内容区 -->
    <main class="main-content">
      <!-- 顶部功能头 -->
      <header class="top-header">
        <div class="user-info">
          <i class="fa fa-bell-o notification"></i>
          <div class="avatar">Admin</div>
          <span class="username">系统管理员</span>
        </div>
      </header>

      <div class="page-container">
        <TabPanelTransition :tab-key="currentTab" :tabs-order="TAB_ORDER">
          <div :key="currentTab" class="tab-panel-root">
            <section v-if="currentTab === 'dashboard'" class="dashboard-view">
        <!-- 欢迎及统计概览 -->
        <section class="welcome-section">
          <h2>你好，管理员 👋</h2>
          <p>今天是 {{ currentDate }}，当前有 {{ severeCount }} 个重度疼痛预警待处理。</p>
          
          <div class="stat-cards">
            <div class="stat-card">
              <span class="stat-label">总监测人数</span>
              <span class="stat-value">{{ totalMonitoringCount }}</span>
            </div>
            <div class="stat-card">
              <span class="stat-label">在线监测</span>
              <span class="stat-value green">{{ normalConditionCount }}</span>
            </div>
            <div class="stat-card">
              <span class="stat-label">异常警报</span>
              <span class="stat-value red">{{ alertConditionCount }}</span>
            </div>
          </div>
        </section>

        <!-- 功能操作区 -->
        <section class="action-bar" style="position: relative; z-index: 999;">
          <div class="tabs">
            <button 
              :class="{ active: activeFilter === 'all' }"
              @click="activeFilter = 'all'"
            >
              全部患者
            </button>
            <button 
              :class="{ active: activeFilter === 'normal' }"
              @click="activeFilter = 'normal'"
            >
              正常范围(0-2)
            </button>
            <button 
              :class="{ active: activeFilter === 'severe' }"
              @click="activeFilter = 'severe'"
            >
              重度疼痛(3-4)
            </button>
          </div>
        </section>

        <!-- 患者列表（列表模式） -->
        <section class="data-table-container">
          <table class="data-table">
            <thead>
              <tr>
                <th>患者姓名</th>
                <th>负责医生</th>
                <th>当前疼痛指数</th>
                <th>最后更新时间</th>
                <th>操作</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="(p, index) in filteredRecentRecords" :key="index">
                <td class="font-bold">{{ p.patient_id }}</td>
                <td>
                  {{ p.doctor || '未分配' }}
                </td>
                <td>
                  <span :class="['pain-badge', getPainLevelClass(p.detect_results)]">
                    {{ p.detect_results }}
                  </span>
                </td>
                <td class="text-secondary">{{ p.detect_time || '暂无时间记录' }}</td>
                <td>
                  <div class="table-actions">
                    <!-- <button class="text-btn" @click="togglePainHistory(p.id)">趋势</button> -->
                    <button class="text-btn red" @click="handleDeleteUser(p.name)">删除</button>
                  </div>
                </td>
              </tr>
            </tbody>
          </table>
          
          <!-- 暂无数据提示 -->
          <div v-if="filteredPatientList.length === 0" class="empty-state">
            暂无匹配的监测数据
          </div>
        </section>
            </section>

            <section v-else-if="currentTab === 'patients'" class="patients-view">
  <div class="breadcrumb">病人管理 > 病例列表</div>
  <div class="page-header">
    <h2 class="page-title">病人管理</h2>
  </div>

  <!-- 搜索筛选卡片 -->
  <div class="search-filter-card">
    <div class="search-row">
      <div class="input-group">
        <i class="fa fa-search"></i>
        <input type="text" placeholder="搜索病例编号、姓名..." class="filter-input" />
      </div> 
      <div class="button-group">
        <button class="search-btn" @click="handleSearch">查询</button>
        <button class="reset-btn" @click="handleReset">重置</button>
      </div>
    </div>
  </div>

  <!-- 优化的表格 -->
  <div class="table-card">
    <table class="case-table">
      <thead>
        <tr>
          <th>患者姓名</th>
          <th>负责医生</th>
          <th>当前疼痛指数</th>
          <th>最后更新时间</th>
          <th style="text-align: right;">操作</th>
        </tr>
      </thead>
      <tbody>
        <template v-for="p in filteredPatientList" :key="p.patient_id">
          <!-- 主信息行：点击整行触发详情展示 -->
          <tr class="case-row" :class="{ 'is-active': isShowHistory[p.patient_id] }" @click="togglePainHistory(p.patient_id)">
            <td class="patient-name-cell">
              <span>{{ p.patient_id }}</span>
            </td>
            <td class="patient-name-cell">
              <span style="color: #475569; font-weight: 500;">{{ p.doctor || '未分配' }}</span>
            </td>
            <td>
              <span class="status-tag" :class="(p.total_result && p.total_result.length > 0 ? p.total_result[p.total_result.length - 1] : 0) >= 3 ? 'offline' : 'online'">
                {{ p.total_result && p.total_result.length > 0 ? p.total_result[p.total_result.length - 1] : 0 }} 级
              </span>
            </td>
            <td class="text-time">
              {{ p.detect_time && p.detect_time.length > 0 ? p.detect_time[p.detect_time.length - 1] : '暂无检测记录' }}
            </td>
            <td class="action-cell">
              <div class="op-wrapper">
                <!-- .stop 阻止冒泡，防止触发整行的点击展开事件 -->
                <button class="btn-text-danger" @click.stop="handleDeleteUser(p.patient_id)">删除</button>
                <div class="divider"></div>
                <div class="detail-trigger">
                  <span class="view-detail">{{ isShowHistory[p.patient_id] ? '收起详情' : '查看详情' }}</span>
                  <i class="fa fa-chevron-right expand-icon" :class="{ 'rotated': isShowHistory[p.patient_id] }"></i>
                </div>
              </div>
            </td>
          </tr>

          <!-- 疼痛趋势折叠层 -->
          <tr v-if="isShowHistory[p.patient_id]" class="detail-row">
            <td colspan="5">
              <div class="detail-container">
                <div class="chart-header">
                  <i class="fa fa-line-chart"></i> 疼痛水平趋势 (历史监测)
                </div>
                <div class="pain-line-chart-wrapper">
                  <canvas :id="'painChart-' + p.patient_id"></canvas>
                </div>
              </div>
            </td>
          </tr>
        </template>
      </tbody>
    </table>
  </div>
            </section>

            <section v-else-if="currentTab === 'accounts'" class="accounts-view">
  
  <div class="breadcrumb">系统管理 > 账户设置</div>
  <div class="page-header">
    <h2 class="page-title">账户管理</h2>
    <button class="add-case-btn" @click="handleBatchAssign">
      <i class="fa fa-user-plus"></i> 权限分配
    </button>
  </div>

  <div class="table-card">
    <table class="case-table">
      <thead>
        <tr>
          <th>用户信息</th>
          <th>详细内容 (职务/科室)</th>
          <th>账号类型</th>
          <th style="text-align: right;">操作</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="item in accountList" :key="item.id" class="case-row">
          
          <td>
            <strong>{{ item.realName }}</strong>
            <div style="font-size: 12px; color: #999;">ID: {{ item.id }}</div>
          </td>

          <td>
            <div v-if="item.role === 'client'">
              {{ item.dept || '内科' }} - {{ item.title || '主治医师' }}
            </div>
            <div v-if="item.role === 'pending'">
              未知
            </div>
            <div v-if="item.role === 'admin'">
              系统运维管理岗
            </div>
          </td>

          <td>
            <span :class="['status-tag', getRoleClass(item.role)]">
              {{ getRoleName(item.role) }}
            </span>
          </td>

          <td class="action-cell">
            <div class="op-wrapper" style="justify-content: flex-end;">
              <button class="btn-text-primary" @click="handleAssignRole(item)">分配页面</button>
              <button class="btn-text-primary" style="color: #ff4d4f" @click="handleDeleteUser(item)">删除</button>
            </div>
          </td>
        </tr>

        <tr v-if="!accountList || accountList.length === 0">
          <td colspan="4" style="text-align: center; padding: 40px; color: #999;">
            暂无账号数据，请先同步或添加账号
          </td>
        </tr>
      </tbody>
    </table>
  </div>
            </section>
          </div>
        </TabPanelTransition>
      </div>
    </main>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, reactive, nextTick } from 'vue'
import { useRouter } from 'vue-router'
import TabPanelTransition from '@/components/TabPanelTransition.vue'
import Chart from 'chart.js/auto';
import { getUserList, deleteUser, changeUserRole, getAdminPatientList, getAdminRecentRecords } from '@/api/admin'

/**
 * 自定义Toast提示 
 */
const showToast = (options) => {
  const toast = document.createElement('div')
  toast.style.cssText = `
    position: fixed; top: 50%; left: 50%; transform: translate(-50%, -50%);
    padding: 8px 16px; background: rgba(0,0,0,0.7); color: #fff;
    border-radius: 4px; font-size: 14px; z-index: 9999;
  `
  toast.textContent = options.title || '提示'
  document.body.appendChild(toast)
  setTimeout(() => document.body.removeChild(toast), 2000)
}

/**
 * 自定义Modal确认弹窗
 */
const showModal = (options) => {
  return new Promise((resolve) => {
    // 1. 创建遮罩层
    const mask = document.createElement('div')
    mask.style.cssText = `
      position: fixed; top: 0; left: 0; width: 100%; height: 100%;
      background: rgba(0,0,0,0.5); z-index: 9998;
      display: flex; align-items: center; justify-content: center;
    `

    // 2. 创建弹窗主体
    const modal = document.createElement('div')
    modal.style.cssText = `
      background: #fff; padding: 20px; border-radius: 8px;
      width: 300px; box-shadow: 0 4px 12px rgba(0,0,0,0.15);
      text-align: center; font-family: sans-serif;
    `

    // 3. 填充内容
    modal.innerHTML = `
      <div style="font-weight: bold; font-size: 16px; margin-bottom: 10px;">${options.title || '提示'}</div>
      <div style="font-size: 14px; color: #666; margin-bottom: 20px;">${options.content || ''}</div>
      <div style="display: flex; justify-content: space-around;">
        <button id="modal-cancel" style="padding: 6px 16px; border: 1px solid #ddd; background: #fff; border-radius: 4px; cursor: pointer;">${options.cancelText || '取消'}</button>
        <button id="modal-confirm" style="padding: 6px 16px; border: none; background: #0052D9; color: #fff; border-radius: 4px; cursor: pointer;">${options.confirmText || '确定'}</button>
      </div>
    `

    mask.appendChild(modal)
    document.body.appendChild(mask)

    // 4. 绑定事件
    const closeModal = (result) => {
      document.body.removeChild(mask)
      resolve(result)
    }

    mask.querySelector('#modal-confirm').onclick = () => closeModal({ confirm: true, cancel: false })
    mask.querySelector('#modal-cancel').onclick = () => closeModal({ confirm: false, cancel: true })
    
    // 点击背景也可以关闭（可选）
    mask.onclick = (e) => { if(e.target === mask) closeModal({ confirm: false, cancel: false }) }
  })
}


const TAB_ORDER = { dashboard: 0, patients: 1, accounts: 2 }

const router = useRouter()
const currentTab = ref('dashboard')
const activeFilter = ref('all')
const patientList = ref([])
const recentRecords = ref([])       // 存储从新接口拿到的最近5条检测记录数据

// const activeFilterTab = ref('all')  // 工作台小列表的筛选状态：'all'(全部), 'normal'(正常0-2), 'severe'(重度3-4)
const searchQuery = ref('') // 用于绑定搜索框输入
const activeSearch = ref('') // 实际生效的搜索关键词


const menuItems = [
  { id: 'dashboard', name: '工作台', icon: 'fa-th-large' },
  { id: 'patients', name: '病人管理', icon: 'fa-user-md' },
  { id: 'accounts', name: '账户管理', icon: 'fa-user-circle-o' }
]

// 定义控制图表展开的变量
const isShowHistory = reactive({})

// 点击菜单时切换页面的函数
const switchTab = (tabId) => {
  currentTab.value = tabId
}

// const filterOptions = [
//   { key: 'all', label: '全部患者' },
//   { key: 'mild', label: '轻度 (0-3)' },
//   { key: 'moderate', label: '中度 (3-7)' },
//   { key: 'severe', label: '重度 (≥7)' }
// ]
// 工作台方块1：总监测人数
const totalMonitoringCount = computed(() => patientList.value.length)

// 工作台方块2：正常范围人数（最后一项检测结果为 0-2）
const normalConditionCount = computed(() => {
  return patientList.value.filter(p => {
    const lastResult = p.total_result && p.total_result.length > 0 ? p.total_result[p.total_result.length - 1] : 0
    return lastResult >= 0 && lastResult <= 2
  }).length
})

// 工作台方块3：异常警报人数（最后一项检测结果为 3 或 4）
const alertConditionCount = computed(() => {
  return patientList.value.filter(p => {
    const lastResult = p.total_result && p.total_result.length > 0 ? p.total_result[p.total_result.length - 1] : 0
    return lastResult >= 3 && lastResult <= 4
  }).length
})

// 工作台小列表根据 Tab 切换的筛选逻辑
const filteredRecentRecords = computed(() => {
  if (activeFilter.value === 'normal') {
    // 正常范围：detect_results 在 0 到 2 之间
    return recentRecords.value.filter(r => r.detect_results >= 0 && r.detect_results <= 2)
  } else if (activeFilter.value === 'severe') {
    // 重度疼痛：detect_results 在 3 到 4 之间
    return recentRecords.value.filter(r => r.detect_results >= 3 && r.detect_results <= 4)
  }
  return recentRecords.value // 'all' 返回全部
})

// 获取工作台最近五条检测记录
const fetchRecentRecords = async () => {
  try {
    const res = await getAdminRecentRecords()
    if (res.code === 200) {
      recentRecords.value = res.data // 存入 5 条原始记录数据
    }
  } catch (error) {
    console.error('Fetch recent records error:', error)
  }
  // 2. 模拟最近五条检测记录数据（用于测试下方列表的 Tab 状态切换）
  // 预期：
  // 点击“全部患者”：显示全部 5 条
  // 点击“正常范围”：显示 3 条 (P101, P102, P101再检)
  // 点击“重度疼痛”：显示 2 条 (P103, P105)
  recentRecords.value = [
    {
      patient_id: "P103",
      doctor: "王医生",
      detect_results: 4, // 重度
      detect_time: "2026-05-16 21:00:00"
    },
    {
      patient_id: "P101",
      doctor: "张医生",
      detect_results: 2, // 正常
      detect_time: "2026-05-16 20:00:00"
    },
    {
      patient_id: "P102",
      doctor: "李医生",
      detect_results: 1, // 正常
      detect_time: "2026-05-16 20:30:00"
    },
    {
      patient_id: "P105",
      doctor: "刘医生",
      detect_results: 3, // 重度
      detect_time: "2026-05-16 19:45:00"
    },
    {
      patient_id: "P101",
      doctor: "张医生",
      detect_results: 0, // 正常
      detect_time: "2026-05-16 19:00:00"
    }
  ]

  // ==========================================
  // 👆 👆 👆 【临时测试数据注入结束】 👆 👆 👆
  // ==========================================
}



// 病人搜索筛选逻辑
const filteredSearchPatientList = computed(() => {
  if (!patientList.value) return []
  
  // 1. 首先根据搜索关键词过滤 (支持 ID 或 姓名)
  let result = patientList.value.filter(p => {
    const searchLower = activeSearch.value.trim().toLowerCase()
    return p.name.toLowerCase().includes(searchLower) || p.id.includes(searchLower)
  })
  
  return result
})

// --- 添加按钮处理函数 ---
const handleSearch = () => {
  activeSearch.value = searchQuery.value // 只有点击查询时才触发实际过滤
}

const handleReset = () => {
  searchQuery.value = ''
  activeSearch.value = '' // 清空后自动回到原界面
}

const currentDate = new Date().toLocaleDateString('zh-CN', { year: 'numeric', month: 'long', day: 'numeric' })

// 计算属性
const onlineCount = computed(() => patientList.value.filter(p => p.online).length)
const severeCount = computed(() => patientList.value.filter(p => p.lastPainLevel >= 7).length)

// // 疼痛筛选逻辑（待改）
// const filteredPatientList = computed(() => {
//   if (!patientList.value) return []
//   switch (activeFilter.value) {
//     case 'mild':
//       return patientList.value.filter(p => p.lastPainLevel >= 0 && p.lastPainLevel < 3)
//     case 'moderate':
//       return patientList.value.filter(p => p.lastPainLevel >= 3 && p.lastPainLevel < 7)
//     case 'severe':
//       return patientList.value.filter(p => p.lastPainLevel >= 7)
//     default:
//       return patientList.value
//   }
// })



const getPainLevelClass = (level) => level >= 3 ? 'level-high' : 'level-low'

// 2.病人管理界面
// 获取病人列表数据
const fetchPatients = async () => {
  try {
    const res = await getAdminPatientList()
    if (res.code === 200) {
      // 存储新接口返回的 data 数组
      patientList.value = res.data
    } else {
      showToast({ title: res.msg || '获取病人列表失败' })
    }
  } catch (error) {
    console.error('Fetch admin patients error:', error)
    // showToast({ title: '无法连接到后端服务' })
  }

  // 👇 👇 👇 【临时测试代码：强制注入虚拟数据】 👇 👇 👇
  // 当你测试完毕，后端有数据后，把下面这一段删掉即可
  
  // 模拟一组包含多次检测记录的病人（包含多级疼痛，用于测试折线图和最新状态）
  const mockPatient1 = {
    patient_id: "P001",
    doctor: "123",
    total_result: [1, 2, 0, 3, 4], // 历史检测结果，最后一项是 4 (重度疼痛)
    detect_time: [
      "2026-05-16 10:00:00",
      "2026-05-16 11:00:00",
      "2026-05-16 12:00:00",
      "2026-05-16 13:00:00",
      "2026-05-16 14:00:00" // 最新更新时间
    ]
  };

  // 模拟一组完全没有检测记录的空数据病人（用于测试健壮性，防止前端因零数据崩溃）
  const mockPatient2 = {
    patient_id: "P002",
    doctor: "123",
    total_result: [], // 数组为空
    detect_time: []   // 时间为空
  };

  // 模拟一组只有单次检测记录的病人
  const mockPatient3 = {
    patient_id: "P003",
    doctor: "123",
    total_result: [2], // 最后一项是 2 (中度疼痛)
    detect_time: ["2026-05-16 15:30:00"]
  };

  // 强行覆盖前端状态机
  patientList.value = [mockPatient1, mockPatient2, mockPatient3];
  // totalPatientsCount.value = patientList.value.length; // 工作台患者总数显示 3

  // 👆 👆 👆 【临时测试代码结束】 👆 👆 👆

}
// 病人筛选逻辑
const filteredPatientList = computed(() => {
  if (!patientList.value) return []
  return patientList.value.filter(p => {
    const searchLower = activeSearch.value.trim().toLowerCase()
    // 根据患者 id 进行过滤
    return p.patient_id.toLowerCase().includes(searchLower)
  })
})




// 3. 账户管理界面
const accountList = ref([]) // 账户管理列表

// 定义适配函数
const getRoleName = (role) => {
  if (role === 'admin') return '管理端';
  if (role === 'client') return '用户端(医生)';
  if (role === 'pending') return '待审核';
  return '未知';
}

const getRoleClass = (role) => {
  if (role === 'admin') return 'online';
  return 'offline';
}

const fetchUserList = async () => {
  try {
    // 1. 调用刚才定义的接口函数
    const res = await getUserList()
    
    // 2. 根据 api.md 4.1 节，后端返回的结构是 { code: 200, data: [...] }
    if (res && res.code === 200 && Array.isArray(res.data)) {
      
      // A. 处理“账户管理”列表：包含所有人 (admin, client, pending)
      accountList.value = res.data.map(u => ({
        id: u.id,
        realName: u.username,
        role: u.role,
        // 根据角色简单区分显示
        dept: u.role === 'admin' ? '信息科' : '临床科室',
        title: u.role === 'admin' ? '管理员' : '医护人员'
      }))

      // // B. 处理“工作台”监控列表：只保留角色为 client 的人
      // patientList.value = res.data
      //   .filter(u => u.role === 'client')
      //   .map(u => ({
      //     id: u.id,
      //     name: u.username,
      //     online: false, // 初始设为离线
      //     lastPainLevel: 0,
      //     updateTime: '尚未更新',
      //     painHistory: [0, 0, 0, 0, 0, 0, 0, 0, 0, 0] // 预留10位绘图数据
      //   }))
        
      console.log("账户数据加载成功:", accountList.value.length, "条")
    }
  } catch (error) {
    // request.js 已经帮你 alert 错误了，这里只需要记录日志即可
    console.error("fetchUserList error:", error)
  }
}

const handleAssignRole = async (user) => {
  // 1. 调用你项目中已有的 showModal
  // 根据你之前删除逻辑的用法，它会返回一个包含 confirm 和 cancel 状态的对象
  const res = await showModal({
    title: '角色分配',
    content: `请选择用户 "${user.realName}" 的新角色：`,
    confirmText: '管理员(admin)',
    cancelText: '普通用户(client)'
  })

  // 2. 判断用户点了哪个按钮
  let newRole = ''
  if (res.confirm) {
    newRole = 'admin'
  } else if (res.cancel) {
    newRole = 'client'
  } else {
    return // 用户点背景关闭或点击了其他取消方式，直接返回
  }

  // 3. 执行请求逻辑
  try {
    const response = await changeUserRole(user.id, newRole)
    if (response.code === 200) {
      // 调用你项目已有的 showToast
      showToast({ title: '修改成功' })
      // 刷新列表
      fetchUserList()
    }
  } catch (error) {
    console.error("分配角色失败:", error)
  }
}

// 删除账号逻辑
const handleDeleteUser = async (item) => {
  const res = await showModal({
    title: '确认删除',
    content: `确定要删除用户 "${item.realName}" 吗？`
  })

  if (res.confirm) {
    try {
      const response = await deleteUser(item.id) // 调用 admin.js 里的方法
      if (response.code === 200) {
        showToast({ title: '删除成功' })
        // 重新刷新列表
        fetchUserList()
      }
    } catch (error) {
      // 错误已经在 request.js 统一处理了，这里可以保持简洁
    }
  }
}

/*账户管理界面结束*/


onMounted(() => {
  // 页面加载时校验：如果没有 token，直接踢回登录页
  const token = localStorage.getItem('access_token')
  if (!token) {
    router.push('/') // 假设 '/' 是登录页
    return
  }
  fetchRecentRecords()
  fetchPatients()
  fetchUserList()
})

const logout = () => {
  if (confirm('确定退出系统？')) {
    localStorage.removeItem('access_token')
    localStorage.removeItem('role')
    localStorage.removeItem('username')
    localStorage.removeItem('refresh_token')
    router.replace('/login')
  }
}
// 存储每个患者的图表实例，防止重复创建
const chartInstances = {};

const togglePainHistory = async (id) => {
  // 切换显示状态
  isShowHistory[id] = !isShowHistory[id];

  if (isShowHistory[id]) {
    // 等待 Vue 渲染出 Canvas 元素
    await nextTick();
    
    const rawPatient = patientList.value.find(p => p.patient_id === id);
    if (!rawPatient) return;
    const patient = { ...rawPatient };
    
    const ctx = document.getElementById(`painChart-${id}`).getContext('2d');

    // 如果已有实例则销毁，确保重绘
    if (chartInstances[id]) {
      chartInstances[id].destroy();
    }

    // 计算最后一次的疼痛等级，用于判定线条颜色
    const lastLevel = patient.total_result && patient.total_result.length > 0 
      ? patient.total_result[patient.total_result.length - 1] 
      : 0;

    // 初始化折线图
    chartInstances[id] = new Chart(ctx, {
      type: 'line',
      data: {
        // 横坐标使用对应的检测时间数组，若为空则给个默认提示
        labels: patient.detect_time && patient.detect_time.length > 0 ? [...patient.detect_time] : ['无数据'],
        datasets: [{
          label: '疼痛指数',
          data: patient.total_result && patient.total_result.length > 0 ? [...patient.total_result] : [0], // 纵坐标数据
          borderColor: getPainLevelColor(lastLevel),
          backgroundColor: 'rgba(0, 82, 217, 0.05)',
          borderWidth: 2,
          pointRadius: 3,
          pointHoverRadius: 5,
          fill: true,
          // tension: 0.4 // 使线条圆滑
        }]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: { display: false } // 隐藏顶部图例
        },
        scales: {
          y: {
            beginAtZero: true,
            max: 5, // 
            ticks: { 
              stepSize: 1,
              callback: function(value) { return '级' + value; } // 格式化刻度
            }
          },
          x: {
            grid: { display: false },
            ticks: {
              maxRotation: 15, // 防止时间太长重叠，微旋
              font: { size: 10 }
            }
          }
        }
      }
    });
  }
};

// 辅助函数：根据最后一次疼痛等级获取颜色
const getPainLevelColor = (level) => {
  if (level >= 7) return '#ef4444'; // 重度
  if (level >= 3) return '#f59e0b'; // 中度
  return '#10b981'; // 轻微
};



</script>

<style scoped>
/* 基础布局 */
.server-layout {
  display: flex;
  height: 100vh;
  background-color: #f8fafc;
  color: #1e293b;
  font-family: 'Inter', -apple-system, sans-serif;
}

/* 侧边栏 */
.sidebar {
  width: 240px;
  background: #fff;
  border-right: 1px solid #e2e8f0;
  display: flex;
  flex-direction: column;
  padding: 1.5rem 0;
  z-index: 99; 
}
.logo {
  display: flex;
  align-items: center;
  padding: 0 1.5rem 2rem;
  gap: 10px;
}
.logo-icon {
  background: #0052D9;
  color: white;
  width: 32px; height: 32px;
  border-radius: 8px;
  display: flex; align-items: center; justify-content: center;
  font-weight: bold;
}
.logo-text { font-size: 1.25rem; font-weight: 700; color: #0052D9; }

.nav-menu { flex: 1; }
.nav-item {
  padding: 0.8rem 1.5rem;
  display: flex;
  align-items: center;
  gap: 12px;
  cursor: pointer;
  color: #64748b;
  border-radius: 0 8px 8px 0;
  margin: 2px 0.5rem 2px 0;
}
.nav-item.active {
  background: linear-gradient(90deg, #eff6ff 0%, rgba(239, 246, 255, 0.4) 100%);
  color: #0052D9;
  font-weight: 600;
  box-shadow: inset 0 0 0 1px rgba(0, 82, 217, 0.08);
}

.sidebar-footer {
  padding: 1rem 1.5rem;
  border-top: 1px solid #f1f5f9;
  color: #94a3b8;
  cursor: pointer;
}

/* 主内容区 */
.main-content {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.top-header {
  height: 64px;
  background: #fff;
  border-bottom: 1px solid #e2e8f0;
  display: flex;
  align-items: center;
  justify-content: flex-end;
  padding: 0 2rem;
}


.user-info {
  display: flex;
  align-items: center;
  justify-content: right;
  gap: 15px;
}
.avatar {
  width: 36px; height: 36px;
  background: #0052D9;
  color: white;
  border-radius: 50%;
  display: flex; align-items: center; justify-content: center;
  font-size: 0.75rem;
}

.page-container {
  padding: 2rem;
  overflow-y: auto;
  pointer-events: all; 
}

/* 统计卡片 */
.stat-cards {
  display: flex;
  gap: 20px;
  margin-top: 1.5rem;
}
.stat-card {
  background: #fff;
  padding: 1.5rem;
  border-radius: 12px;
  flex: 1;
  border: 1px solid #e2e8f0;
  display: flex;
  flex-direction: column;
}
.stat-label { color: #64748b; font-size: 0.875rem; }
.stat-value { font-size: 1.75rem; font-weight: 700; margin-top: 0.5rem; }
.stat-value.green { color: #10b981; }
.stat-value.red { color: #ef4444; }

/* 操作栏与表格 */
.action-bar {
  display: flex;
  justify-content: space-between;
  margin-top: 2.5rem;
  align-items: center;
}
.tabs button {
  background: transparent; border: none;
  padding: 0.5rem 1rem;
  color: #64748b;
  cursor: pointer;
}
.tabs button.active {
  color: #0052D9;
  border-bottom: 2px solid #0052D9;
  font-weight: 600;
}

.primary-btn {
  background: #0052D9;
  color: white;
  border: none;
  padding: 0.6rem 1.2rem;
  border-radius: 8px;
  cursor: pointer;
}

.data-table-container {
  background: #fff;
  border-radius: 12px;
  border: 1px solid #e2e8f0;
  margin-top: 1rem;
}
.data-table {
  width: 100%;
  border-collapse: collapse;
}
.data-table th {
  text-align: left;
  padding: 1rem;
  background: #f8fafc;
  border-bottom: 1px solid #e2e8f0;
  color: #64748b;
  font-weight: 500;
}
.data-table td {
  padding: 1rem;
  border-bottom: 1px solid #f1f5f9;
}

/* 状态标签 */
.tag {
  padding: 2px 8px;
  border-radius: 4px;
  font-size: 0.75rem;
  font-weight: 600;
}
.tag-success { background: #dcfce7; color: #166534; }
.tag-gray { background: #f1f5f9; color: #475569; }

.pain-badge {
  padding: 4px 10px;
  border-radius: 20px;
  font-weight: bold;
}
.level-high { background: #fee2e2; color: #991b1b; }
.level-low { background: #f0fdf4; color: #166534; }

.text-btn {
  background: transparent; border: none;
  color: #0052D9; cursor: pointer;
  margin-right: 10px;
}
.text-btn.red { color: #ef4444; }

/* 确保点击行时有反馈 */
.clickable-row {
  cursor: pointer;
  transition: background 0.2s;
}
.clickable-row:hover {
  background-color: #f1f5f9;
}

/* 标题与头部 */
.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}
.page-title { font-size: 24px; color: #1e293b; margin: 0; }

/* 搜索框美化 */
.search-filter-card {
  background: white;
  padding: 16px 24px;
  border-radius: 12px;
  margin-bottom: 24px;
  box-shadow: 0 1px 3px rgba(0,0,0,0.05);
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
.input-group i { color: #94a3b8; }
.filter-input {
  background: transparent;
  border: none;
  padding: 10px;
  outline: none;
  width: 100%;
}

.search-row {
  display: flex;
  align-items: center; /* 垂直居中对齐 */
  gap: 16px; /* 输入框和按钮组之间的间距 */
}

.button-group {
  display: flex;
  gap: 8px; /* 查询和重置按钮之间的间距 */
}


/* 按钮样式 */
.add-case-btn { background: #fff; border: 1px solid #e2e8f0; padding: 10px 20px; border-radius: 20px; cursor: pointer; font-weight: 500; transition: 0.2s; }
.add-case-btn:hover { background: #f8fafc; border-color: #cbd5e0; } 
/* 统一按钮高度，使其与输入框一致 */
.search-btn, .reset-btn {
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


/* 表格卡片化 */
.table-card {
  background: white;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 1px 3px rgba(0,0,0,0.05);
  border: 1px solid #e2e8f0;
}
.case-table { width: 100%; border-collapse: collapse;  pointer-events: all; }
.case-table th { background: #f8fafc; padding: 16px; text-align: left; color: #64748b; font-weight: 500; border-bottom: 1px solid #e2e8f0; }
.case-table td { padding: 16px; border-bottom: 1px solid #f1f5f9; vertical-align: middle; }

/* 状态标签 */
.status-tag { padding: 4px 12px; border-radius: 6px; font-size: 13px; font-weight: 500; }
/* .status-tag.online { background: #dcfce7; color: #166534; }
.status-tag.offline { background: #f1f5f9; color: #64748b; } */

/* 操作列与箭头 */
.action-cell { text-align: right; display: flex; align-items: center; justify-content: flex-end; gap: 15px; }
.view-detail { color: #0052D9; font-weight: 500; cursor: pointer; }
.btn-delete { background: transparent; border: none; color: #ef4444; cursor: pointer; }
.expand-icon { color: #94a3b8; transition: transform 0.3s ease; font-size: 12px; }
.expand-icon.rotated { transform: rotate(90deg); }

/* 折叠区域内容 */
.detail-container {
  background: #f8fafc;
  margin: 0 16px 16px;
  padding: 20px;
  border-radius: 8px;
  border: 1px solid #e2e8f0;
}
.pain-chart-wrapper {
  height: 100px;
  margin-top: 15px;
  display: flex;
  align-items: flex-end;
  gap: 4px;
}
.mini-bar { flex: 1; border-radius: 2px 2px 0 0; min-height: 4px; }

.op-wrapper {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: 12px;
}

.divider {
  width: 1px;
  height: 14px;
  background: #e2e8f0;
}

/* 红色文本按钮样式 */
.btn-text-danger {
  background: transparent;
  border: none;
  color: #ef4444;
  cursor: pointer;
  padding: 4px 8px;
  font-size: 14px;
  border-radius: 4px;
}
.btn-text-danger:hover {
  background: #fef2f2;
}

.detail-trigger {
  display: flex;
  align-items: center;
  gap: 4px;
  cursor: pointer;
  color: #0052D9;
}

.view-detail {
  font-size: 14px;
  font-weight: 500;
}

/* 让姓名单元格更简洁 */
.patient-name-cell {
  color: #1e293b;
  font-weight: 500;
}

/* 折线图 */
.detail-container {
  padding: 20px;
  background: #fcfdfe;
  border-radius: 8px;
  margin: 10px;
  border: 1px solid #edf2f7;
}
.chart-header {
  font-size: 0.85rem;
  color: #4a5568;
  margin-bottom: 15px;
  display: flex;
  align-items: center;
  gap: 8px;
}
.pain-line-chart-wrapper {
  height: 200px; /* 设置折线图展示高度 */
  width: 100%;
  position: relative;
}

/* 账户管理视图特有样式 */
.accounts-view {
  animation: fadeIn 0.4s ease-out;
}

/* 复用病例管理的表格样式，并针对文字加粗 */
.case-row td strong {
  color: #1e293b;
  font-weight: 600;
}

.btn-text-primary {
  background: none;
  border: none;
  color: #0052D9;
  cursor: pointer;
  font-size: 14px;
}

.btn-text-primary:hover {
  text-decoration: underline;
}

/* 状态标签的颜色补充 */
.status-tag.online {
  background: #dcfce7;
  color: #166534;
}

.status-tag.offline {
  background: #fee2e2; color: #991b1b;
}

@keyframes fadeIn {
  from { opacity: 0; transform: translateY(5px); }
  to { opacity: 1; transform: translateY(0); }
}

</style>