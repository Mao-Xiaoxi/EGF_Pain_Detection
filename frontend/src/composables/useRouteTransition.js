/** 根据路由方向解析页面切换动画名称。 */

const ROUTE_DEPTH = {
  '/': 0,
  '/login': 0,
  '/dashboard': 1,
  '/server': 1,
}

/**
 * 根据路由深度与方向解析页面切换动画名。
 */
export function resolveRouteTransition(fromPath, toPath) {
  const from = ROUTE_DEPTH[fromPath] ?? 0
  const to = ROUTE_DEPTH[toPath] ?? 0

  if (fromPath === toPath) return 'page-crossfade'

  if (to === 0 && from > 0) return 'page-slide-right'
  if (from === 0 && to > 0) return 'page-slide-left'
  if (to > from) return 'page-slide-left'
  if (to < from) return 'page-slide-right'

  return 'page-crossfade'
}
