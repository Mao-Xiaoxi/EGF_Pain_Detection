<template>
  <div class="users-view">
    <div class="breadcrumb">用户管理 > 用户列表</div>
    <div class="page-header">
      <h2 class="page-title">用户管理</h2>
      <button class="add-user-btn" @click="isCreateModalShow = true">
        <i class="fa fa-user-plus"></i> 创建用户
      </button>
    </div>

    <SearchToolbar
      v-model="searchQuery"
      placeholder="搜索用户名..."
      @search="handleSearch"
      @reset="handleReset"
    />

    <div class="table-card">
      <table class="user-table">
        <thead>
          <tr>
            <th>ID</th>
            <th>用户名</th>
            <th>角色</th>
            <th>状态</th>
            <th>创建时间</th>
            <th style="text-align: right;">操作</th>
          </tr>
        </thead>
        <tbody>
          <template v-for="user in filteredUserList" :key="user.id">
            <tr class="user-row">
              <td class="user-id-cell"><span>{{ user.id }}</span></td>
              <td class="user-name-cell"><span>{{ user.username }}</span></td>
              <td>
                <span class="role-tag" :class="user.role">{{ getRoleText(user.role) }}</span>
              </td>
              <td>
                <span class="status-tag" :class="user.role === 'pending' ? 'pending' : 'active'">
                  {{ user.role === 'pending' ? '待审核' : '已激活' }}
                </span>
              </td>
              <td class="text-time">{{ user.created_at }}</td>
              <td class="action-cell">
                <div class="op-wrapper">
                  <button class="btn-text-primary" @click.stop="handleChangeRole(user)">
                    <i class="fa fa-exchange"></i> 变更角色
                  </button>
                  <button class="btn-text-danger" @click.stop="handleDeleteUser(user.id)">
                    <i class="fa fa-trash"></i> 删除
                  </button>
                </div>
              </td>
            </tr>
          </template>
        </tbody>
      </table>
    </div>

    <BaseModal :show="isCreateModalShow" icon="fa-user-plus" title="创建新用户" @close="isCreateModalShow = false">
      <template #default>
        <div class="form-item">
          <label class="form-item-label">用户名</label>
          <input type="text" v-model="createForm.username" placeholder="请输入用户名" class="form-input" />
        </div>
        <div class="form-item">
          <label class="form-item-label">密码</label>
          <input type="password" v-model="createForm.password" placeholder="请输入密码" class="form-input" />
        </div>
        <div class="form-item">
          <label class="form-item-label">角色</label>
          <select v-model="createForm.role" class="form-select">
            <option value="client">医生 (client)</option>
            <option value="admin">管理员 (admin)</option>
            <option value="pending">待审核 (pending)</option>
          </select>
        </div>
      </template>
      <template #footer>
        <button class="modal-close-btn" style="background: #e2e8f0; color: #64748b;" @click="isCreateModalShow = false" :disabled="isCreating">取消</button>
        <button class="modal-close-btn" @click="handleCreateUser" :disabled="isCreating || !createForm.username || !createForm.password">
          <i v-if="isCreating" class="fa fa-spinner fa-spin"></i>
          <i v-else class="fa fa-check"></i>
          {{ isCreating ? '创建中...' : '确认创建' }}
        </button>
      </template>
    </BaseModal>

    <BaseModal :show="isRoleModalShow" icon="fa-exchange" title="变更角色" @close="isRoleModalShow = false">
      <template #default>
        <p style="color: #475569; margin-bottom: 16px;">用户：<strong>{{ roleTargetUser?.username }}</strong></p>
        <div class="form-item">
          <label class="form-item-label">新角色</label>
          <select v-model="selectedRole" class="form-select">
            <option value="client">医生 (client)</option>
            <option value="admin">管理员 (admin)</option>
            <option value="pending">待审核 (pending)</option>
          </select>
        </div>
      </template>
      <template #footer>
        <button class="modal-close-btn" style="background: #e2e8f0; color: #64748b;" @click="isRoleModalShow = false" :disabled="isChangingRole">取消</button>
        <button class="modal-close-btn" @click="confirmChangeRole" :disabled="isChangingRole">
          <i v-if="isChangingRole" class="fa fa-spinner fa-spin"></i>
          <i v-else class="fa fa-check"></i>
          {{ isChangingRole ? '变更中...' : '确认变更' }}
        </button>
      </template>
    </BaseModal>
  </div>

  <ToastStack :messages="toastMessages" />
</template>

<script setup>
import { ref, computed, onMounted, onBeforeUnmount, reactive } from 'vue'
import SearchToolbar from '@/components/common/SearchToolbar.vue'
import BaseModal from '@/components/common/BaseModal.vue'
import ToastStack from '@/components/common/ToastStack.vue'
import { changeUserRole, createUser, deleteUser, getUserList } from '@/api/admin'
import { useToast } from '@/composables/useToast'

defineOptions({
  name: 'ServerUsers'
})

const userList = ref([])
const searchQuery = ref('')
const activeSearch = ref('')
const { toastMessages, showToast } = useToast()

const isCreateModalShow = ref(false)
const isCreating = ref(false)
const createForm = reactive({
  username: '',
  password: '',
  role: 'client'
})

const isRoleModalShow = ref(false)
const isChangingRole = ref(false)
const roleTargetUser = ref(null)
const selectedRole = ref('client')

let refreshTimer = null

const filteredUserList = computed(() => {
  if (!userList.value) return []
  return userList.value.filter((user) => {
    const searchLower = activeSearch.value.trim().toLowerCase()
    return user.username.toLowerCase().includes(searchLower) || String(user.id).includes(searchLower)
  })
})

const getRoleText = (role) => {
  const roleMap = {
    admin: '管理员',
    client: '医生',
    pending: '待审核'
  }
  return roleMap[role] || role
}

const handleSearch = () => {
  activeSearch.value = searchQuery.value
}

const handleReset = () => {
  searchQuery.value = ''
  activeSearch.value = ''
}

const fetchUsers = async () => {
  try {
    const response = await getUserList()
    userList.value = response.data || []
  } catch (error) {
    console.error('Fetch users error:', error)
    showToast({ title: '获取数据失败' })
  }
}

const handleCreateUser = async () => {
  if (!createForm.username || !createForm.password) return
  isCreating.value = true
  try {
    const response = await createUser({
      username: createForm.username,
      password: createForm.password,
      role: createForm.role
    })
    showToast({ title: response.msg || '用户创建成功' })
    isCreateModalShow.value = false
    createForm.username = ''
    createForm.password = ''
    createForm.role = 'client'
    await fetchUsers()
  } catch (error) {
    const errMsg = error.response?.data?.msg || '创建失败，请检查后端服务'
    showToast({ title: errMsg })
    console.error('Create user error:', error)
  } finally {
    isCreating.value = false
  }
}

const handleChangeRole = (user) => {
  roleTargetUser.value = user
  selectedRole.value = user.role
  isRoleModalShow.value = true
}

const confirmChangeRole = async () => {
  if (!roleTargetUser.value) return
  isChangingRole.value = true
  try {
    const response = await changeUserRole(roleTargetUser.value.id, selectedRole.value)
    showToast({ title: response.msg || '角色变更成功' })
    isRoleModalShow.value = false
    roleTargetUser.value = null
    await fetchUsers()
  } catch (error) {
    const errMsg = error.response?.data?.msg || '角色变更失败，请检查后端服务'
    showToast({ title: errMsg })
    console.error('Change role error:', error)
  } finally {
    isChangingRole.value = false
  }
}

const handleDeleteUser = async (userId) => {
  if (!confirm(`确定要删除 ID 为 ${userId} 的用户吗？此操作不可逆。`)) {
    return
  }
  try {
    const response = await deleteUser(userId)
    showToast({ title: response.msg || '删除成功' })
    await fetchUsers()
  } catch (error) {
    const errMsg = error.response?.data?.msg || '删除失败，请检查后端服务'
    showToast({ title: errMsg })
    console.error('Delete user error:', error)
  }
}

onMounted(async () => {
  await fetchUsers()
  refreshTimer = setInterval(fetchUsers, 60000)
})

onBeforeUnmount(() => {
  if (refreshTimer) {
    clearInterval(refreshTimer)
    refreshTimer = null
  }
})
</script>

<style scoped>
.users-view { width: 100%; }
.breadcrumb { color: #64748b; font-size: 0.85rem; margin-bottom: 10px; }
.page-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px; }
.page-title { font-size: 24px; color: #1e293b; margin: 0; }
.add-user-btn { background: #fff; border: 1px solid #e2e8f0; padding: 10px 20px; border-radius: 20px; cursor: pointer; font-weight: 500; transition: 0.2s; display: flex; align-items: center; gap: 6px; }
.add-user-btn:hover { background: #f8fafc; border-color: #cbd5e0; }
.table-card { background: white; border-radius: 12px; overflow: hidden; box-shadow: 0 1px 3px rgba(0,0,0,0.05); border: 1px solid #e2e8f0; }
.user-table { width: 100%; border-collapse: collapse; pointer-events: all; }
.user-table th { background: #f8fafc; padding: 16px; text-align: left; color: #64748b; font-weight: 500; border-bottom: 1px solid #e2e8f0; }
.user-table td { padding: 16px; border-bottom: 1px solid #f1f5f9; vertical-align: middle; }
.role-tag { padding: 4px 10px; border-radius: 4px; font-size: 12px; font-weight: 500; }
.role-tag.admin { background: #fee2e2; color: #dc2626; }
.role-tag.client { background: #dcfce7; color: #166534; }
.role-tag.pending { background: #fef3c7; color: #92400e; }
.status-tag { padding: 4px 10px; border-radius: 4px; font-size: 12px; font-weight: 500; }
.status-tag.active { background: #dcfce7; color: #166534; }
.status-tag.pending { background: #fef3c7; color: #92400e; }
.text-time { color: #64748b; font-size: 0.85rem; }
.action-cell { text-align: right; display: flex; align-items: center; justify-content: flex-end; gap: 15px; }
.op-wrapper { display: flex; align-items: center; justify-content: flex-end; gap: 8px; }
.btn-text-primary { background: transparent; border: none; color: #0052D9; cursor: pointer; padding: 6px 12px; font-size: 13px; border-radius: 6px; display: flex; align-items: center; gap: 4px; }
.btn-text-primary:hover { background: #eff6ff; }
.btn-text-danger { background: transparent; border: none; color: #ef4444; cursor: pointer; padding: 6px 12px; font-size: 13px; border-radius: 6px; display: flex; align-items: center; gap: 4px; }
.btn-text-danger:hover { background: #fef2f2; }
.user-id-cell { color: #64748b; font-size: 0.85rem; }
.user-name-cell { color: #1e293b; font-weight: 500; }
.modal-close-btn { padding: 10px 20px; border: none; border-radius: 8px; font-size: 14px; cursor: pointer; background: #0052D9; color: #fff; display: flex; align-items: center; gap: 6px; transition: 0.2s; }
.modal-close-btn:hover { opacity: 0.9; }
.modal-close-btn:disabled { opacity: 0.5; cursor: not-allowed; }
.form-item { margin-bottom: 20px; }
.form-item-label { display: block; margin-bottom: 6px; font-size: 14px; color: #475569; font-weight: 500; }
.form-input, .form-select { width: 100%; padding: 10px 12px; border: 1px solid #e2e8f0; border-radius: 8px; font-size: 14px; outline: none; transition: 0.2s; box-sizing: border-box; }
.form-input:focus, .form-select:focus { border-color: #0052D9; box-shadow: 0 0 0 2px rgba(0,82,217,0.1); }
</style>

