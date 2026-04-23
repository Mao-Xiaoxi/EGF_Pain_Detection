# API接口文档

## 姿态检测器

* 类名：posedetector

* 输入：图片
* 输出：推理结果

## 账号相关

## 认证授权模块接口文档
**基础路径**：`/api/auth`
**数据格式**：请求/响应均为 `JSON`
**令牌规范**：登录后获取 `access_token`，请求需在请求头携带：`Authorization: Bearer {access_token}`
**黑名单机制**：登出后令牌立即失效，无法复用

---

### 目录
1. [用户登录](#1-用户登录)
2. [用户注册](#2-用户注册)
3. [刷新访问令牌](#3-刷新访问令牌)
4. [用户登出](#4-用户登出)
5. [管理员删除用户](#5-管理员删除用户)

---

### 1. 用户登录
**接口地址**：`POST /api/auth/login`
**接口说明**：用户账号密码登录，返回双令牌（访问令牌+刷新令牌）
**无需权限**：公开接口

#### 请求参数
| 参数名   | 类型   | 必填 | 说明       |
| -------- | ------ | ---- | ---------- |
| username | string | 是   | 患者ID/账号 |
| password | string | 是   | 登录密码   |

#### 请求示例
```json
{
    "username": "patient001",
    "password": "123456"
}
```

#### 成功响应 (200)
```json
{
    "code": 200,
    "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "role": "client/admin"
}
```

#### 失败响应
| 状态码 | 响应体 | 说明 |
| ---- | ---- | ---- |
| 400 | `{"code":400,"msg":"参数错误"}` | 缺少必填参数 |
| 401 | `{"code":401,"role":"unknow"}` | 用户名或密码错误 |
| 401 | `{"code":402,"role":"unknow"}` | 用户不存在 |

---

### 2. 用户注册
**接口地址**：`POST /api/auth/register`
**接口说明**：注册普通患者账号，默认角色为 `client`
**无需权限**：公开接口

#### 请求参数
| 参数名   | 类型   | 必填 | 说明           |
| -------- | ------ | ---- | -------------- |
| username | string | 是   | 患者ID（唯一） |
| password | string | 是   | 登录密码       |
| name     | string | 否   | 患者姓名，默认未知 |

#### 请求示例
```json
{
    "username": "patient001",
    "password": "123456",
    "name": "张三"
}
```

#### 成功响应 (200)
```json
{
    "code": 200,
    "msg": "注册成功"
}
```

#### 失败响应 (400)
```json
{
    "code": 400,
    "msg": "用户名已存在"
}
```

---

### 3. 刷新访问令牌
**接口地址**：`POST /api/auth/refresh`
**接口说明**：`access_token` 过期后，使用 `refresh_token` 刷新，无需重新登录
**权限要求**：仅允许 `refresh_token` 访问

#### 请求头
```
Authorization: Bearer {refresh_token}
```

#### 请求参数
无请求体

#### 成功响应 (200)
```json
{
    "code": 200,
    "access_token": "新的访问令牌"
}
```

#### 失败响应
- 401：刷新令牌无效/过期/已拉黑

---

### 4. 用户登出
**接口地址**：`POST /api/auth/logout`
**接口说明**：将当前令牌加入黑名单，登出后立即失效
**权限要求**：登录用户（携带有效 `access_token`）

#### 请求头
```
Authorization: Bearer {access_token}
```

#### 请求参数
无请求体

#### 成功响应 (200)
```json
{
    "code": 200,
    "msg": "登出成功，当前令牌已失效"
}
```

#### 失败响应
- 401：令牌无效/已过期/已拉黑

---

### 5. 管理员删除用户
**接口地址**：`POST /api/auth/delete`
**接口说明**：仅管理员可删除普通用户，禁止删除管理员账号
**权限要求**：`admin` 角色 + 有效 `access_token`

#### 请求头
```
Authorization: Bearer {admin_access_token}
```

#### 请求参数
| 参数名   | 类型   | 必填 | 说明       |
| -------- | ------ | ---- | ---------- |
| username | string | 是   | 要删除的患者ID |

#### 请求示例
```json
{
    "username": "patient001"
}
```

#### 成功响应 (200)
```json
{
    "code": 200,
    "msg": "删除用户成功"
}
```

#### 失败响应
| 状态码 | 响应体 | 说明 |
| ---- | ---- | ---- |
| 400 | `{"code":400,"msg":"参数错误：需要 username"}` | 缺少参数 |
| 400 | `{"code":400,"msg":"用户不存在"}` | 目标用户不存在 |
| 403 | `{"code":403,"msg":"无权限，仅管理员可删除用户"}` | 非管理员操作 |
| 403 | `{"code":403,"msg":"禁止删除管理员账号"}` | 尝试删除admin |

---

### 公共错误说明
| 响应信息 | 含义 |
| ---- | ---- |
| Token has been revoked | 令牌已登出/拉黑，无法使用 |
| 401 未授权 | 令牌缺失/无效/过期 |
| 403 权限不足 | 无接口操作权限 |