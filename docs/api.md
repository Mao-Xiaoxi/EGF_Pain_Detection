# 医疗系统后端 API 接口文档

**文档版本**：1.0  
**基础路径说明**：各模块基础路径见具体章节  
**数据格式**：请求与响应均为 `JSON`  
**令牌规范**：除特别说明外，需要认证的接口需在请求头携带：`Authorization: Bearer {access_token}`

---

## 目录

- [1. 认证授权接口（backend）](#1-认证授权接口backend)
- [2. AI服务接口（ai_service）](#2-ai服务接口ai_service)
- [3. 管理员后台接口](#3-管理员后台接口)
- [4. 客户端/医生端接口](#4-客户端医生端接口)

---

## 1. 认证授权接口（backend）

**基础路径**：`/api/auth`  
**黑名单机制**：登出后令牌立即失效，无法复用

### 1.1 用户登录

- **接口地址**：`POST /api/auth/login`
- **接口说明**：用户账号密码登录，返回双令牌（访问令牌 + 刷新令牌）
- **权限要求**：公开接口

#### 请求参数

| 参数名   | 类型   | 必填 | 说明        |
| -------- | ------ | ---- | ----------- |
| username | string | 是   | 患者ID/账号 |
| password | string | 是   | 登录密码    |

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
    "role": "client"
}
```

> `role` 取值：`client`（普通患者） / `admin`（管理员）

#### 失败响应

| 状态码 | 响应体                          | 说明             |
| ------ | ------------------------------- | ---------------- |
| 400    | `{"code":400,"msg":"参数错误"}` | 缺少必填参数     |
| 401    | `{"code":401,"role":"unknow"}`  | 用户名或密码错误 |
| 401    | `{"code":402,"role":"unknow"}`  | 用户不存在       |

---

### 1.2 用户注册

- **接口地址**：`POST /api/auth/register`
- **接口说明**：注册普通患者账号，默认角色为 `client`
- **权限要求**：公开接口

#### 请求参数

| 参数名   | 类型   | 必填 | 说明               |
| -------- | ------ | ---- | ------------------ |
| username | string | 是   | 患者ID（唯一）     |
| password | string | 是   | 登录密码           |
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

### 1.3 刷新访问令牌

- **接口地址**：`POST /api/auth/refresh`
- **接口说明**：`access_token` 过期后，使用 `refresh_token` 刷新，无需重新登录
- **权限要求**：仅允许携带 `refresh_token` 访问（请求头使用 `Bearer {refresh_token}`）

#### 请求头

```
Authorization: Bearer {refresh_token}
```

#### 请求参数

无

#### 成功响应 (200)

```json
{
    "code": 200,
    "access_token": "新的访问令牌"
}
```

#### 失败响应

- `401`：刷新令牌无效/过期/已拉黑

---

### 1.4 用户登出

- **接口地址**：`POST /api/auth/logout`
- **接口说明**：将当前令牌加入黑名单，登出后立即失效
- **权限要求**：登录用户（携带有效 `access_token`）

#### 请求头

```
Authorization: Bearer {access_token}
```

#### 请求参数

无

#### 成功响应 (200)

```json
{
    "code": 200,
    "msg": "登出成功，当前令牌已失效"
}
```

#### 失败响应

- `401`：令牌无效/已过期/已拉黑

---

### 1.5 公共错误说明

| 响应信息                 | 含义                      |
| ------------------------ | ------------------------- |
| `Token has been revoked` | 令牌已登出/拉黑，无法使用 |
| `401 未授权`             | 令牌缺失/无效/过期        |
| `403 权限不足`           | 无接口操作权限            |

---

## 2. AI服务接口（ai_service）

**基础路径**：`/ai`  
**权限要求**：所有接口均为公开，无需认证

### 2.1 健康检查

- **接口地址**：`GET /ai/health`
- **接口说明**：使用随机向量调用模型推理，验证模型是否正常工作并已成功加载

#### 请求参数

无

#### 成功响应 (200)

```json
{
    "status": "healthy",
    "model_loaded": true
}
```

| 字段 | 类型 | 说明 |
| ---- | ---- | ---- |
| status | string | 健康状态，`healthy` 表示正常 |
| model_loaded | boolean | 模型是否成功加载 |

#### 失败响应 (500)

```json
{
    "status": "unhealthy",
    "model_loaded": false,
    "error": "错误信息"
}
```

---

### 2.2 获取模型列表

- **接口地址**：`GET /ai/models`
- **接口说明**：获取AI服务可用的模型列表

#### 请求参数

无

#### 成功响应 (200)

```json
[
    "EGFmodel"
]
```

---

### 2.3 推理（路径方式）

- **接口地址**：`POST /ai/infer`
- **接口说明**：通过服务器上的文件路径进行多模态疼痛预测推理

#### 请求参数

| 参数名          | 类型   | 必填 | 说明                                                         |
| --------------- | ------ | ---- | ------------------------------------------------------------ |
| file_path       | object | 是   | 文件路径对象                                                 |
| file_path.video | string | 是   | 视频文件路径（mp4）                                          |
| file_path.ecg   | string | 是   | ECG信号文件路径（csv，制表符分隔）                           |
| file_path.gsr   | string | 是   | GSR信号文件路径（csv，制表符分隔）                           |
| fusion_method   | string | 是   | 融合方法，可选 `average`（平均）、`weighted`（加权）、`vote`（投票） |

#### 请求示例

```json
{
    "file_path": {
        "video": "/data/video.mp4",
        "ecg": "/data/ecg.csv",
        "gsr": "/data/gsr.csv"
    },
    "fusion_method": "average"
}
```

#### 成功响应 (200)

```json
{
    "pain_level": 2,
    "prob": [0.05, 0.15, 0.60, 0.15, 0.05],
    "fusion_method": "average",
    "details": {
        "ecg": {
            "pain_level": 2,
            "prob": [0.04, 0.12, 0.65, 0.14, 0.05]
        },
        "gsr": {
            "pain_level": 1,
            "prob": [0.08, 0.42, 0.35, 0.10, 0.05]
        },
        "facial": {
            "pain_level": 3,
            "prob": [0.03, 0.08, 0.20, 0.55, 0.14]
        }
    }
}
```

| 字段 | 类型 | 说明 |
| ---- | ---- | ---- |
| pain_level | int | 融合后的最终疼痛等级（0-4） |
| prob | float[] | 融合后的各类别概率分布，长度为5，总和为1 |
| fusion_method | string | 本次使用的融合方法 |
| details.ecg | object | ECG模型单独预测结果 |
| details.gsr | object | GSR模型单独预测结果 |
| details.facial | object | 面部视频模型单独预测结果 |

> **疼痛等级说明**：0=无疼痛，1=轻度疼痛，2=中度疼痛，3=重度疼痛，4=剧烈疼痛

#### 失败响应

| 状态码 | 响应体                           | 说明                  |
| ------ | -------------------------------- | --------------------- |
| 400    | `{"error": "Missing file_path"}` | 缺少 `file_path` 参数 |
| 500    | `{"error": "错误信息"}`          | 服务器内部错误        |

---

### 2.4 推理（上传方式）

- **接口地址**：`POST /ai/infer-upload`
- **接口说明**：通过文件上传进行多模态疼痛预测推理（推荐使用）

#### 请求参数（multipart/form-data）

| 参数名        | 类型   | 必填 | 说明                                              |
| ------------- | ------ | ---- |-------------------------------------------------|
| video         | file   | 是   | 视频文件（mp4）                                   |
| ecg           | file   | 是   | ECG信号文件（csv，制表符分隔）                    |
| gsr           | file   | 是   | GSR信号文件（csv，制表符分隔）                    |
| fusion_method | string | 是   | 融合方法，可选 `average`、`weighted`、`vote`      |

#### 成功响应 (200)

响应格式与 2.3 节相同，包含 `pain_level`、`prob`、`fusion_method` 和 `details` 字段。

#### 失败响应

| 状态码 | 响应体                                | 说明             |
| ------ | ------------------------------------- | ---------------- |
| 400    | `{"error": "Missing required files"}` | 缺少必要文件     |
| 400    | `{"error": "Missing fusion_method"}`  | 缺少融合方法参数 |
| 500    | `{"error": "错误信息"}`               | 服务器内部错误   |

---

### 2.5 融合方法说明

| 方法      | 描述                                       |
| --------- | ------------------------------------------ |
| average   | 三个模型预测概率取算术平均                 |
| weighted  | 加权平均（默认权重各 1/3）                 |
| vote      | 多数投票，选择出现次数最多的疼痛等级       |

---

## 3. 管理员后台接口

**基础路径**：`/api/admin`  
**权限要求**：所有接口必须携带有效管理员 `access_token`（`Authorization: Bearer {管理员登录Token}`）

### 3.1 获取用户列表

- **请求方式**：`GET`
- **接口地址**：`/api/admin/users`

#### 成功返回 (200)

```json
{
    "code": 200,
    "data": [
        {
            "id": 1,
            "username": "admin",
            "role": "admin",
            "created_at": "2026-05-06 15:40:00"
        },
        {
            "id": 2,
            "username": "patient001",
            "role": "client",
            "created_at": "2026-05-06 15:42:00"
        }
    ]
}
```

---

### 3.2 创建用户（可分配角色）

- **请求方式**：`POST`
- **接口地址**：`/api/admin/user/create`

#### 请求体

```json
{
    "username": "test123",
    "password": "123456",
    "role": "client"
}
```

- `role` 可选值：`admin`、`client`、`pending`（默认 `pending`）

#### 成功返回 (200)

```json
{
    "code": 200,
    "msg": "用户创建成功",
    "data": {
        "id": 5,
        "username": "test123",
        "role": "client"
    }
}
```

#### 失败响应

| code | 说明              |
| ---- | ----------------- |
| 400  | 参数错误/无效角色 |
| 409  | 用户名已存在      |

---

### 3.3 修改用户角色

- **请求方式**：`POST`
- **接口地址**：`/api/admin/user/change-role/{user_id}`

#### 路径参数

| 参数名  | 类型 | 说明       |
| ------- | ---- | ---------- |
| user_id | int  | 用户唯一ID |

#### 请求体

```json
{
    "role": "client"
}
```

#### 成功返回 (200)

```json
{
    "code": 200,
    "msg": "权限修改成功"
}
```

#### 失败响应

| code | 说明       |
| ---- | ---------- |
| 400  | 无效角色   |
| 404  | 用户不存在 |

---

### 3.4 删除用户

- **请求方式**：`DELETE`
- **接口地址**：`/api/admin/user/delete/{user_id}`

#### 路径参数

| 参数名  | 类型 | 说明       |
| ------- | ---- | ---------- |
| user_id | int  | 用户唯一ID |

#### 成功返回 (200)

```json
{
    "code": 200,
    "msg": "用户删除成功"
}
```

#### 失败响应

| code | 说明               |
| ---- | ------------------ |
| 403  | 禁止删除管理员账号 |
| 404  | 用户不存在         |

---

### 3.5 获取所有病人列表（去重）

- **请求方式**：`GET`
- **接口地址**：`/api/admin/patients`
- **接口说明**：获取系统所有病人（去重），包含医生信息、检测结果和检测时间

#### 成功返回 (200)

```json
{
    "code": 200,
    "total_patients": 10,
    "data": [
        {
            "patient_id": "张三",
            "doctor": "doctor001",
            "total_result": [[2.5], [3.0], [2.0]],
            "detect_time": ["2026-05-10 10:00:00", "2026-05-12 14:30:00", "2026-05-15 09:15:00"]
        }
    ],
    "msg": "Get all patients successfully"
}
```

| 字段 | 类型 | 说明 |
| ---- | ---- | ---- |
| total_patients | int | 病人总数 |
| data | array | 病人列表 |
| data[].patient_id | string | 患者姓名/标识 |
| data[].doctor | string | 操作医生 |
| data[].total_result | array | 所有检测结果数组 |
| data[].detect_time | array | 所有检测时间数组（按时间正序） |

---

### 3.6 获取最近5条检测记录

- **请求方式**：`GET`
- **接口地址**：`/api/admin/detections/latest`
- **接口说明**：获取系统最近5条检测记录（按时间倒序）

#### 成功返回 (200)

```json
{
    "code": 200,
    "data": [
        {
            "patient_id": "张三",
            "doctor": "doctor001",
            "detect_results": [2.5],
            "medical_advice": "疼痛等级: 2.5",
            "detect_time": "2026-05-18 16:45:00"
        }
    ],
    "msg": "Get latest 5 detections successfully"
}
```

---

### 3.7 删除指定病人所有检测记录

- **请求方式**：`DELETE`
- **接口地址**：`/api/admin/patient/delete/{patient_id}`
- **接口说明**：全局删除系统内指定病人的所有检测记录（不删除用户）

#### 路径参数

| 参数名    | 类型   | 说明               |
| --------- | ------ | ------------------ |
| patient_id | string | 患者姓名/患者标识 |

#### 成功返回 (200)

```json
{
    "code": 200,
    "msg": "病人 张三 的所有检测记录已删除",
    "deleted_count": 5
}
```

#### 失败响应

| code | 说明                     |
| ---- | ------------------------ |
| 404  | 未找到病人的检测记录     |

---

### 3.8 获取患者总数（去重统计）

- **请求方式**：`GET`
- **接口地址**：`/api/admin/patients/count`
- **接口说明**：统计系统内所有去重患者总数量

#### 成功返回 (200)

```json
{
    "code": 200,
    "data": {
        "total_patients_count": 28
    },
    "msg": "获取患者总数成功"
}
```

---

### 3.9 通用状态码说明（管理员接口）

| code | 说明                      |
| ---- | ------------------------- |
| 200  | 操作成功                  |
| 400  | 参数错误 / 无效角色       |
| 401  | 未登录 / Token 无效       |
| 403  | 无管理员权限              |
| 404  | 用户不存在 / 接口路径错误 |
| 409  | 用户名已存在              |

---

## 4. 客户端/医生端接口

**基础路径**：`/api/client`  
**权限要求**：所有接口必须携带有效 `access_token`（`Authorization: Bearer {access_token}`）

### 4.1 获取检测历史

- **请求方式**：`GET`
- **接口地址**：`/api/client/detection/history`
- **接口说明**：获取当前登录用户的所有检测记录（按时间倒序）

#### 成功返回 (200)

```json
{
    "code": 200,
    "data": [
        {
            "id": 1,
            "patient_id": "张三",
            "detect_results": [2.5],
            "detect_time": "2026-05-18 16:45:00",
            "medical_advice": "疼痛等级: 2.5"
        }
    ]
}
```

---

### 4.2 上传文件并推理

- **请求方式**：`POST`
- **接口地址**：`/api/client/detection/infer-upload`
- **接口说明**：上传视频、ECG、GSR文件，调用AI推理并保存结果到数据库

#### 请求参数（multipart/form-data）

| 参数名        | 类型   | 必填 | 说明                                              |
| ------------- | ------ | ---- |-------------------------------------------------|
| video         | file   | 是   | 视频文件（mp4）                                   |
| ecg           | file   | 是   | ECG信号文件（csv，制表符分隔）                    |
| gsr           | file   | 是   | GSR信号文件（csv，制表符分隔）                    |
| fusion_method | string | 否   | 融合方法，可选 `average`、`weighted`、`vote`，默认 `average` |
| patient_name  | string | 是   | 患者姓名                                         |

#### 成功返回 (200)

```json
{
    "code": 200,
    "data": {
        "pain_level": 2,
        "prob": [0.05, 0.15, 0.60, 0.15, 0.05],
        "fusion_method": "average",
        "details": {
            "ecg": { ... },
            "gsr": { ... },
            "facial": { ... }
        }
    }
}
```

#### 失败响应

| code | 说明             |
| ---- | ---------------- |
| 400  | 缺少必要文件或病人姓名 |
| 500  | AI服务错误或服务器内部错误 |

---

### 4.3 获取当前医生的病人列表

- **请求方式**：`GET`
- **接口地址**：`/api/client/patients`
- **接口说明**：获取当前登录医生诊断的所有病人（去重），按时间排序检测记录

#### 成功返回 (200)

```json
{
    "code": 200,
    "total_patients": 5,
    "data": [
        {
            "patient_id": "张三",
            "total_result": [[2.5], [3.0]],
            "detect_time": ["2026-05-10 10:00:00", "2026-05-15 14:30:00"]
        }
    ],
    "msg": "Get my patients successfully"
}
```

| 字段 | 类型 | 说明 |
| ---- | ---- | ---- |
| total_patients | int | 当前医生的病人总数 |
| data | array | 病人列表 |
| data[].patient_id | string | 患者姓名/标识 |
| data[].total_result | array | 所有检测结果数组 |
| data[].detect_time | array | 所有检测时间数组（按时间正序） |

---

### 4.4 删除当前医生名下病人的所有检测记录

- **请求方式**：`DELETE`
- **接口地址**：`/api/client/patient/delete/{patient_id}`
- **接口说明**：删除当前登录医生名下指定病人的全部检测记录（只能删除自己的病人）

#### 路径参数

| 参数名    | 类型   | 说明               |
| --------- | ------ | ------------------ |
| patient_id | string | 患者姓名/患者标识 |

#### 成功返回 (200)

```json
{
    "code": 200,
    "msg": "病人 张三 的所有记录已删除",
    "deleted_count": 3
}
```

#### 失败响应

| code | 说明                     |
| ---- | ------------------------ |
| 404  | 未找到该病人的检测记录   |
| 500  | 删除失败                 |

---

### 4.5 删除单条检测记录

- **请求方式**：`DELETE`
- **接口地址**：`/api/client/detection/delete/{record_id}`
- **接口说明**：删除当前医生的单条检测记录（只能删除自己的记录）

#### 路径参数

| 参数名    | 类型 | 说明           |
| --------- | ---- | -------------- |
| record_id | int  | 检测记录主键ID |

#### 成功返回 (200)

```json
{
    "code": 200,
    "msg": "检测记录已删除"
}
```

#### 失败响应

| code | 说明                           |
| ---- | ------------------------------ |
| 404  | 记录不存在或无权限删除         |
| 500  | 删除失败                       |

---

### 4.6 通用状态码说明（客户端接口）

| code | 说明                      |
| ---- | ------------------------- |
| 200  | 操作成功                  |
| 400  | 参数错误                  |
| 401  | 未登录 / Token 无效       |
| 404  | 记录不存在或无权限        |
| 500  | 服务器内部错误            |

