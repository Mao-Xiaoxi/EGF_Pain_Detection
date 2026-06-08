/** 页面切换动画解析单元测试。 */

import { describe, it, expect } from 'vitest'
import { resolveRouteTransition } from '@/composables/useRouteTransition'

describe('页面切换动画解析', () => {
  it('登录进入工作台为左滑', () => {
    expect(resolveRouteTransition('/login', '/dashboard')).toBe('page-slide-left')
  })

  it('退出到登录为右滑', () => {
    expect(resolveRouteTransition('/dashboard', '/login')).toBe('page-slide-right')
  })

  it('同路径为交叉淡入', () => {
    expect(resolveRouteTransition('/login', '/login')).toBe('page-crossfade')
  })
})
