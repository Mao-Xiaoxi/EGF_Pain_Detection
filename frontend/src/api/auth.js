// src/api/auth.js
import request from '@/utils/request'

/**
 * 用户登录接口
 * @param {Object} data { username, password }
 */
export function login(data) {
  return request({
    url: '/api/auth/login', // 对应 1.1 的接口地址
    method: 'post',
    data
  })
}

/**
 * 用户注册接口
 * @param {Object} data { username, password, name }
 */
export function register(data) {
  return request({
    url: '/api/auth/register', // 对应 1.2 的接口地址
    method: 'post',
    data
  })
}

/**
 * 刷新令牌接口
 */
export function refreshToken() {
  return request({
    url: '/api/auth/refresh', // 对应文档 1.3 
    method: 'post'
  })
}