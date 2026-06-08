/** Token 工具函数单元测试。 */

import { describe, it, expect, beforeEach } from 'vitest'
import { getAccessToken, getAuthHeaders, clearAuth } from '@/utils/authToken'

describe('Token 工具', () => {
  beforeEach(() => {
    localStorage.clear()
  })

  it('读取 access_token', () => {
    localStorage.setItem('access_token', 'abc')
    expect(getAccessToken()).toBe('abc')
  })

  it('生成 Authorization 头', () => {
    localStorage.setItem('access_token', 'tok')
    expect(getAuthHeaders()).toEqual({ Authorization: 'Bearer tok' })
  })

  it('clearAuth 清理关键字段', () => {
    localStorage.setItem('access_token', 'x')
    localStorage.setItem('role', 'client')
    localStorage.setItem('username', 'u')
    clearAuth()
    expect(localStorage.getItem('access_token')).toBeNull()
    expect(localStorage.getItem('role')).toBeNull()
  })
})
