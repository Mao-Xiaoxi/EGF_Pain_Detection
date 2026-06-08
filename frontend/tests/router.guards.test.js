/** 路由权限守卫单元测试。 */

import { describe, it, expect } from 'vitest'
import {
  canAccessDashboard,
  canAccessServer,
  resolveAuthRedirect,
} from '@/router/guards'

describe('路由权限守卫', () => {
  it('client/pending 可进医生端', () => {
    expect(canAccessDashboard('client')).toBe(true)
    expect(canAccessDashboard('pending')).toBe(true)
    expect(canAccessDashboard('admin')).toBe(false)
  })

  it('仅 admin 可进管理端', () => {
    expect(canAccessServer('admin')).toBe(true)
    expect(canAccessServer('client')).toBe(false)
    expect(canAccessServer('pending')).toBe(false)
  })

  it('pending 访问 dashboard 应放行（修复历史死循环）', () => {
    expect(resolveAuthRedirect('/dashboard', 'token', 'pending')).toBe(true)
  })

  it('pending 访问 server 应重定向 dashboard 而非 server', () => {
    expect(resolveAuthRedirect('/server', 'token', 'pending')).toEqual({
      path: '/dashboard',
      replace: true,
    })
  })

  it('admin 访问 dashboard 应重定向 server', () => {
    expect(resolveAuthRedirect('/dashboard', 'token', 'admin')).toEqual({
      path: '/server',
      replace: true,
    })
  })

  it('无 token 访问受保护页应去登录', () => {
    expect(resolveAuthRedirect('/dashboard', '', 'client')).toEqual({
      path: '/login',
      replace: true,
    })
  })
})
