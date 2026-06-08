# EGF 多模态疼痛评估系统 API 文档

**文档版本**：2.0
**更新日期**：2026-06-08
**后端基础地址**：`http://localhost:9999`
**AI 服务基础地址**：`http://localhost:5001`
**认证方式**：除公开接口外，请求头携带 `Authorization: Bearer {token}`

---

## 1. 通用约定

### 1.1 后端响应格式

后端 `backend` 业务接口统一返回 JSON，并尽量包含：

| 字段 | 类型 | 说明 |
|------|------|------|
| code | int | 业务状态码，成功为 `200` |
| msg | string | 可选，面向前端展示或调试的说明 |
| data | object/array | 可选，接口数据 |

常见 HTTP 状态码：

| 状态码 | 说明 |
|--------|------|
| 200 | 请求成功 |
| 400 | 请求体、路径参数或表单字段不合法 |
| 401 | 未登录、Token 无效、Token 过期或已登出 |
| 403 | 已登录但角色权限不足 |
| 404 | 资源或接口不存在 |
| 409 | 唯一性冲突，例如用户名已存在 |
| 413 | 上传文件超过服务限制 |
| 500 | 服务端内部错误 |
| 502 | 后端调用 AI 服务失败 |

### 1.2 角色与 Token

| 角色 | 说明 |
|------|------|
| admin | 管理员，可管理用户和全局检测记录 |
| client | 医生端/业务端用户，可上传推理并查看自己名下病人 |
| pending | 已注册但尚未由管理员分配权限 |

登录成功会返回 `access_token` 和 `refresh_token`。普通接口使用 `access_token`，刷新接口使用 `refresh_token`。

### 1.3 融合方法

| 值 | 说明 |
|----|------|
| average | 三个模型概率算术平均 |
| weighted | 加权平均，当前默认权重均为 1/3 |
| vote | 三个模型预测类别多数投票，概率字段仍返回平均概率 |

---

## 2. 认证授权接口

基础路径：`/api/auth`

### 2.1 登录

`POST /api/auth/login`

权限：公开

请求体：

```json
{
  "username": "doctor01",
  "password": "123456"
}
```

成功响应：

```json
{
  "code": 200,
  "access_token": "access.jwt",
  "refresh_token": "refresh.jwt",
  "role": "client",
  "status": "active"
}
```

pending 用户登录也返回 200，但 `status` 为 `pending`：

```json
{
  "code": 200,
  "access_token": "access.jwt",
  "refresh_token": "refresh.jwt",
  "role": "pending",
  "status": "pending",
  "msg": "账号待分配权限，请等待管理员审核"
}
```

失败响应：

| 状态码 | 示例 | 说明 |
|--------|------|------|
| 400 | `{"code":400,"msg":"缺少或为空: username"}` | 缺少用户名或密码 |
| 401 | `{"code":401,"role":"unknown","msg":"用户名或密码错误"}` | 用户不存在或密码错误 |

### 2.2 注册

`POST /api/auth/register`

权限：公开；如果请求 `admin` 或 `client` 角色，必须使用管理员 Token。

请求体：

```json
{
  "username": "doctor02",
  "password": "123456",
  "name": "张三",
  "role": "pending"
}
```

字段说明：

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| username | string | 是 | 唯一账号，最长 80 字符 |
| password | string | 是 | 登录密码 |
| name | string | 否 | 兼容字段，当前用户表不单独存储 |
| role | string | 否 | 默认 `pending`；公开注册不能直接设置 `admin/client` |

成功响应：

```json
{
  "code": 200,
  "msg": "注册成功，请等待管理员分配权限"
}
```

失败响应：

| 状态码 | 说明 |
|--------|------|
| 400 | 参数为空、长度超限或用户名已存在 |
| 403 | 非管理员尝试注册 `admin/client` 角色 |

### 2.3 刷新访问令牌

`POST /api/auth/refresh`

权限：必须携带 `refresh_token`

成功响应：

```json
{
  "code": 200,
  "access_token": "new.access.jwt"
}
```

### 2.4 登出

`POST /api/auth/logout`

权限：登录用户

成功响应：

```json
{
  "code": 200,
  "msg": "登出成功，当前令牌已失效"
}
```

### 2.5 查询当前权限

`GET /api/auth/check-permission`

权限：登录用户

成功响应：

```json
{
  "code": 200,
  "username": "doctor01",
  "role": "client",
  "status": "active"
}
```

### 2.6 分配用户角色

`POST /api/auth/assign-role`

权限：管理员

请求体：

```json
{
  "username": "doctor02",
  "role": "client"
}
```

说明：

- `role` 仅允许 `admin` 或 `client`。
- 禁止修改默认管理员账号角色，默认账号由 `DEFAULT_ADMIN_USERNAME` 配置。

### 2.7 获取待审核用户

`GET /api/auth/pending-users`

权限：管理员

成功响应：

```json
{
  "code": 200,
  "data": [
    {
      "id": 2,
      "username": "doctor02",
      "created_at": "2026-06-08 17:30:00"
    }
  ],
  "count": 1
}
```

---

## 3. 后端健康检查

### 3.1 服务与依赖探活

`GET /api/health`

权限：公开

成功响应固定返回 HTTP 200；依赖异常时 `data.status` 为 `degraded`，便于容器编排不误杀进程。

```json
{
  "code": 200,
  "data": {
    "service": "backend",
    "status": "healthy",
    "checks": {
      "database": "ok",
      "ai_service": "ok"
    }
  }
}
```

---

## 4. 管理员接口

基础路径：`/api/admin`
权限：所有接口均要求管理员 `access_token`

### 4.1 获取用户列表

`GET /api/admin/users`

响应：

```json
{
  "code": 200,
  "data": [
    {
      "id": 1,
      "username": "admin",
      "role": "admin",
      "created_at": "2026-06-08 17:30:00"
    }
  ]
}
```

### 4.2 创建用户

`POST /api/admin/user/create`

请求体：

```json
{
  "username": "doctor03",
  "password": "123456",
  "role": "client"
}
```

字段说明：

| 字段 | 必填 | 说明 |
|------|------|------|
| username | 是 | 唯一账号，最长 80 字符 |
| password | 是 | 密码 |
| role | 否 | `admin`、`client`、`pending`，默认 `pending` |

失败状态：`400` 参数错误，`409` 用户名已存在。

### 4.3 修改用户角色

`POST /api/admin/user/change-role/{user_id}`

请求体：

```json
{
  "role": "client"
}
```

说明：`role` 可为 `admin/client/pending`；默认管理员账号不可改为非管理员。

### 4.4 删除用户

`DELETE /api/admin/user/delete/{user_id}`

说明：默认管理员账号不可删除。删除普通用户时，数据库外键级联删除其检测记录。

### 4.5 获取所有病人聚合列表

`GET /api/admin/patients`

响应：

```json
{
  "code": 200,
  "total_patients": 1,
  "data": [
    {
      "patient_id": "张三",
      "doctor": "doctor01",
      "total_result": [[2.0], [3.0]],
      "detect_time": ["2026-06-08 10:00:00", "2026-06-08 11:00:00"]
    }
  ],
  "msg": "Get all patients successfully"
}
```

### 4.6 获取最近 5 条检测记录

`GET /api/admin/detections/latest`

响应：

```json
{
  "code": 200,
  "data": [
    {
      "id": 10,
      "patient_id": "张三",
      "doctor": "doctor01",
      "detect_results": [2.0],
      "medical_advice": "疼痛等级: 2",
      "detect_time": "2026-06-08 17:30:00"
    }
  ],
  "msg": "Get latest 5 detections successfully"
}
```

### 4.7 删除指定病人的全部检测记录

`DELETE /api/admin/patient/delete/{patient_id}`

响应：

```json
{
  "code": 200,
  "msg": "病人 张三 的所有检测记录已删除",
  "deleted_count": 3
}
```

### 4.8 获取系统患者总数

`GET /api/admin/patients/count`

响应：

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

## 5. 医生端接口

基础路径：`/api/client`
权限：登录用户。当前实现允许 `pending` 用户访问医生端基础页面，避免审核前端出现重定向循环；上传推理应在业务上只开放给已审核用户。

### 5.1 获取当前用户检测历史

`GET /api/client/detection/history`

响应：

```json
{
  "code": 200,
  "data": [
    {
      "id": 1,
      "patient_id": "张三",
      "detect_results": [2.0],
      "medical_advice": "疼痛等级: 2",
      "detect_time": "2026-06-08 17:30:00"
    }
  ]
}
```

### 5.2 上传三模态文件并保存推理记录

`POST /api/client/detection/infer-upload`

Content-Type：`multipart/form-data`

字段：

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| video | file | 是 | 面部视频，AI 服务支持 `mp4/avi/mov/mkv` |
| ecg | file | 是 | ECG 信号，AI 服务支持 `csv/txt/tsv` |
| gsr | file | 是 | GSR 信号，AI 服务支持 `csv/txt/tsv` |
| fusion_method | string | 否 | 默认 `average`，可选 `average/weighted/vote` |
| patient_name | string | 是 | 病人姓名或标识，最长 80 字符 |

成功响应：

```json
{
  "code": 200,
  "data": {
    "pain_level": 2,
    "prob": [0.05, 0.15, 0.6, 0.15, 0.05],
    "fusion_method": "average",
    "details": {
      "ecg": {"pain_level": 2, "prob": [0.04, 0.12, 0.65, 0.14, 0.05]},
      "gsr": {"pain_level": 1, "prob": [0.08, 0.42, 0.35, 0.1, 0.05]},
      "facial": {"pain_level": 3, "prob": [0.03, 0.08, 0.2, 0.55, 0.14]}
    }
  }
}
```

失败状态：`400` 表单缺失或融合方法不合法，`502` AI 服务不可用/超时/返回异常，`500` 保存记录失败。

### 5.3 获取当前用户名下病人列表

`GET /api/client/patients`

响应：

```json
{
  "code": 200,
  "total_patients": 1,
  "data": [
    {
      "patient_id": "张三",
      "total_result": [[2.0], [3.0]],
      "detect_time": ["2026-06-08 10:00:00", "2026-06-08 11:00:00"]
    }
  ],
  "msg": "Get my patients successfully"
}
```

### 5.4 删除当前用户名下某病人的全部记录

`DELETE /api/client/patient/delete/{patient_id}`

说明：只删除当前登录用户自己的记录。

### 5.5 删除单条检测记录

`DELETE /api/client/detection/delete/{record_id}`

说明：只允许删除当前登录用户自己的记录。

### 5.6 开发测试写入接口

`POST /api/client/test/save_detection`

说明：仅用于开发联调，不上传文件、不调用 AI，直接写入模拟检测记录。

---

## 6. AI 服务接口

基础路径：`/ai`
权限：公开，建议只在内网或由后端服务访问。

### 6.1 健康检查

`GET /ai/health`

默认会使用随机张量做一次模型推理，验证模型权重和推理链路。

成功响应：

```json
{
  "status": "healthy",
  "model_loaded": true
}
```

快速探活：

`GET /ai/health?quick=1`

说明：只检查模型对象是否已加载；容器 healthcheck 使用该模式。

### 6.2 获取模型目录列表

`GET /ai/models`

响应：

```json
[
  "EGF_model"
]
```

### 6.3 路径方式推理

`POST /ai/infer`

请求体：

```json
{
  "file_path": {
    "video": "/data/sample.mp4",
    "ecg": "/data/ecg.csv",
    "gsr": "/data/gsr.csv"
  },
  "fusion_method": "average"
}
```

校验规则：

- `file_path` 必须是对象，且包含 `video/ecg/gsr`。
- `video` 扩展名必须是 `mp4/avi/mov/mkv`。
- `ecg/gsr` 扩展名必须是 `csv/txt/tsv`。
- `fusion_method` 必填，且为 `average/weighted/vote`。

成功响应：

```json
{
  "pain_level": 2,
  "prob": [0.05, 0.15, 0.6, 0.15, 0.05],
  "fusion_method": "average",
  "details": {
    "ecg": {"pain_level": 2, "prob": [0.04, 0.12, 0.65, 0.14, 0.05]},
    "gsr": {"pain_level": 1, "prob": [0.08, 0.42, 0.35, 0.1, 0.05]},
    "facial": {"pain_level": 3, "prob": [0.03, 0.08, 0.2, 0.55, 0.14]}
  }
}
```

### 6.4 上传方式推理

`POST /ai/infer-upload`

Content-Type：`multipart/form-data`

字段：

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| video | file | 是 | `mp4/avi/mov/mkv` |
| ecg | file | 是 | `csv/txt/tsv`，需包含 `ecg` 列 |
| gsr | file | 是 | `csv/txt/tsv`，需包含 `gsr` 列 |
| fusion_method | string | 是 | `average/weighted/vote` |

上传文件会保存到临时目录，并使用服务端生成的安全文件名，不使用用户传入路径。

失败响应示例：

| 状态码 | 示例 |
|--------|------|
| 400 | `{"error":"Missing required files"}` |
| 400 | `{"error":"缺少 fusion_method"}` |
| 400 | `{"error":"视频格式不支持，请上传 mp4/avi/mov/mkv"}` |
| 500 | `{"error":"ECG 信号为空或无法读取"}` |

---

## 7. 数据字段说明

### 7.1 DetectionRecord

| 字段 | 类型 | 说明 |
|------|------|------|
| id | int | 检测记录 ID |
| user_id | int | 创建记录的用户 ID |
| patient_id | string | 病人姓名或标识，最长 80 字符 |
| detect_results | float[] | 当前保存融合后的疼痛等级列表 |
| detect_time | string | `YYYY-MM-DD HH:MM:SS` |
| medical_advice | string | 医嘱/摘要，目前保存疼痛等级和概率分布 |

### 7.2 AI 推理结果

| 字段 | 类型 | 说明 |
|------|------|------|
| pain_level | int | 融合预测疼痛等级，范围 `0-4` |
| prob | float[] | 五分类概率分布 |
| fusion_method | string | 本次使用的融合方法 |
| details.ecg | object | ECG 子模型预测 |
| details.gsr | object | GSR 子模型预测 |
| details.facial | object | 面部视频子模型预测 |

疼痛等级：`0=无疼痛`，`1=轻度疼痛`，`2=中度疼痛`，`3=重度疼痛`，`4=剧烈疼痛`。
