---
name: avatar-service-admin
description: 管理 Avatar 服务负责人权限，包括：修改服务 Owner、新增/更新/删除服务开发负责人（rdAdmin）、更新服务测试负责人（epAdmin）。通过 curl + SSO Token 直接调用 Avatar 审批流接口。当用户提到：修改服务 Owner、变更负责人、新增开发负责人、删除负责人、调整负责人顺序、更新测试负责人、服务权限管理 等时激活。

metadata:
  skillhub.creator: "qiusiming"
  skillhub.version: "V1"

skill-dependencies:
  mtsso-skills-official:
    audience:
      - "c1e095b546"
---

# Avatar 服务负责人管理

通过 curl 直接调用 Avatar 审批流接口管理服务负责人。所有操作均会创建一个审批流程，返回流程 ID 和预检结果。

> **鉴权说明**：本 Skill 依赖 `mtsso-skills-official` 进行 SSO 鉴权。Token 获取方式请参考 [mtsso-skills-official](../mtsso-skills-official/SKILL.md)。

---

## 环境与域名

| 环境 | 域名 |
|------|------|
| 国内版（默认） | `https://avatar.vip.sankuai.com` |
| 海外版 | `https://avatar.vip.keetapp.com` |

**判断规则：** 用户提问中包含以下任意关键字时，使用海外版域名；否则默认国内版：

> 海外、境外、Keeta、Keetapp、keetapp、overseas

```bash
# 国内版（默认）
AVATAR_BASE_URL="https://avatar.vip.sankuai.com"

# 海外版
AVATAR_BASE_URL="https://avatar.vip.keetapp.com"
```

---

## 角色说明

服务下共有以下几种角色：

| 角色 | 字段名 | 人数 | 说明 |
|------|--------|------|------|
| 服务 Owner | `admin` | 仅 1 人 | 决定服务归属部门，必填不可空缺 |
| 服务开发负责人 | `rdAdmin` | 可多人 | 一般包含 Owner（Owner 默认排在第一位，历史服务可能不对齐），必填不可空缺 |
| 服务运维负责人 | `opAdmin` | 可多人 | 从服务所属应用/部门继承，无法单独设置（仅支持运维岗位员工申请单独服务的临时运维角色），必填不可空缺 |
| 服务测试负责人 | `epAdmin` | 可多人 | 可在服务维度单独设置，默认继承部门测试负责人，非必填可空缺 |
| 服务关注人 | `dutyAdmin` | 可多人 | 任意用户可关注，无操作权限，仅收到服务告警等通知 |

> 角色 1～4 对服务有操作权限；关注人（5）无操作权限。

---

## 前置步骤：获取服务详情

执行负责人变更前，建议先调用服务详情接口获取 `service_name`（即 `key` 字段）及当前负责人列表，用于构造请求 Body 和做变更前确认。

```bash
curl -s --max-time 10 -X GET "${AVATAR_BASE_URL}/api/v2/avatar/appkey/{appkey}/detail" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl"
```

关键返回字段：

| 字段 | 说明 |
|------|------|
| `key` | 即接口中的 `service_name`，如 `meituan.avatar.ceshi.avatar-develop` |
| `admin.loginName` | 当前 Owner 的 mis |
| `rdAdmin[].loginName` | 当前开发负责人列表（按顺序） |
| `epAdmin[].loginName` | 当前测试负责人列表 |

---

## 通用返回结构

所有负责人管理接口的返回结构一致：

```json
{
  "code": 0,
  "message": "操作成功",
  "data": {
    "id": 11041777,
    "uuid": "cb752e6d-8b97-48df-9ccb-f6007b945c27",
    "state": 2,
    "stateName": "预检通过",
    "checkList": [],
    "childResults": []
  }
}
```

| 字段 | 说明 |
|------|------|
| `data.id` | 流程 ID（数字） |
| `data.uuid` | 流程 UUID |
| `data.state` | 流程状态码：`2` = 预检通过，`3` = 预检拦截 |
| `data.stateName` | 状态名称 |
| `data.checkList` | 预检项列表，预检拦截时包含拦截原因 |
| `data.childResults` | 子流程结果 |

**预检拦截时**，`checkList` 中会包含拦截原因，例如：

```json
"checkList": [
  {
    "msg": "不允许删除服务owner，请检查",
    "type": "error"
  }
]
```

遇到预检拦截时，须将 `checkList[].msg` 展示给用户，说明拦截原因。

---

## 接口一：修改服务 Owner

```bash
curl -s --max-time 10 -X POST "${AVATAR_BASE_URL}/api/v2/avatar/workflow/flow/create/update_service_owner" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl" \
  -H "Content-Type: application/json" \
  -d '{
    "input": {
      "appkey": "<服务Appkey>",
      "service_name": "<服务key，即详情接口返回的key字段>",
      "owner": "<新Owner的mis>"
    }
  }'
```

### 参数说明

| 参数 | 必填 | 说明 |
|------|------|------|
| `appkey` | ✅ | 服务唯一标识，如 `com.sankuai.avatar.develop` |
| `service_name` | ✅ | 服务 key，从服务详情接口的 `key` 字段获取，如 `meituan.avatar.ceshi.avatar-develop` |
| `owner` | ✅ | 新 Owner 的 mis（loginName） |

### 注意事项

- Owner 只能有 1 人，修改后旧 Owner 会被替换
- Owner 变更会影响服务归属部门信息
- 修改 Owner 不会自动将新 Owner 加入 rdAdmin，如需同步更新 rdAdmin，需另外调用 `update_service_admin` 或 `add_service_admin`

---

## 接口二：新增服务开发负责人

用于**增量添加**新的开发负责人，新增的人会追加到现有负责人列表的末尾。

```bash
curl -s --max-time 10 -X POST "${AVATAR_BASE_URL}/api/v2/avatar/workflow/flow/create/add_service_admin" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl" \
  -H "Content-Type: application/json" \
  -d '{
    "input": {
      "appkey": "<服务Appkey>",
      "service_name": "<服务key>",
      "rd_admin": "<mis1,mis2,...>",
      "reason": "<操作原因>"
    }
  }'
```

### 参数说明

| 参数 | 必填 | 说明 |
|------|------|------|
| `appkey` | ✅ | 服务唯一标识 |
| `service_name` | ✅ | 服务 key |
| `rd_admin` | ✅ | 要新增的开发负责人 mis，多人用英文逗号分隔，如 `qiusiming,lizhenglin02` |
| `reason` | ✅ | 操作原因说明 |

### 注意事项

- 仅用于**新增**，不能用于删除或调整顺序
- 新增的人员默认追加到负责人列表末尾
- 如需调整顺序，新增后再调用 `update_service_admin`

---

## 接口三：更新服务开发负责人顺序

用于**调整现有开发负责人的排列顺序**，不能增删人员。

```bash
curl -s --max-time 10 -X POST "${AVATAR_BASE_URL}/api/v2/avatar/workflow/flow/create/update_service_admin" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl" \
  -H "Content-Type: application/json" \
  -d '{
    "input": {
      "appkey": "<服务Appkey>",
      "service_name": "<服务key>",
      "rd_admin": "<mis1,mis2,...（完整列表，按期望顺序排列）>",
      "reason": "<操作原因>"
    }
  }'
```

### 参数说明

| 参数 | 必填 | 说明 |
|------|------|------|
| `appkey` | ✅ | 服务唯一标识 |
| `service_name` | ✅ | 服务 key |
| `rd_admin` | ✅ | **完整的开发负责人列表**，按期望顺序排列，多人用英文逗号分隔 |
| `reason` | ✅ | 操作原因说明 |

### 注意事项

- 传入的列表必须与当前 rdAdmin 人员**完全一致**（不能增加或减少），仅顺序可不同
- 如果列表中缺少现有负责人，会触发预检拦截，拦截信息示例：
  > `新的负责人列表中缺少现有负责人: xxx，更新顺序不能删除负责人!`
- 执行前需先通过服务详情接口获取当前完整的 rdAdmin 列表

---

## 接口四：删除服务开发负责人

用于**删除**指定的开发负责人。

```bash
curl -s --max-time 10 -X POST "${AVATAR_BASE_URL}/api/v2/avatar/workflow/flow/create/delete_service_admin" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl" \
  -H "Content-Type: application/json" \
  -d '{
    "input": {
      "appkey": "<服务Appkey>",
      "service_name": "<服务key>",
      "rd_admin": "<要删除的mis>",
      "reason": "<操作原因>"
    }
  }'
```

### 参数说明

| 参数 | 必填 | 说明 |
|------|------|------|
| `appkey` | ✅ | 服务唯一标识 |
| `service_name` | ✅ | 服务 key |
| `rd_admin` | ✅ | 要删除的开发负责人 mis，多人用英文逗号分隔 |
| `reason` | ✅ | 操作原因说明 |

### 注意事项

- **不能删除服务 Owner**，否则会触发预检拦截：
  > `不允许删除服务owner，请检查`
- 如需将 Owner 从 rdAdmin 中移除，需先通过 `update_service_owner` 变更 Owner，再执行删除
- 仅用于删除，不能用于新增或调整顺序

---

## 接口五：更新服务测试负责人

用于**全量更新**服务测试负责人列表（可新增、删除、调整顺序）。

```bash
curl -s --max-time 10 -X POST "${AVATAR_BASE_URL}/api/v2/avatar/workflow/flow/create/update_service_test_principal" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl" \
  -H "Content-Type: application/json" \
  -d '{
    "input": {
      "appkey": "<服务Appkey>",
      "service_name": "<服务key>",
      "ep_admin": "<mis1,mis2,...>",
      "reason": "<操作原因>"
    }
  }'
```

### 参数说明

| 参数 | 必填 | 说明 |
|------|------|------|
| `appkey` | ✅ | 服务唯一标识 |
| `service_name` | ✅ | 服务 key |
| `ep_admin` | ✅ | 测试负责人 mis 列表（全量），多人用英文逗号分隔；传空字符串或空列表可清空测试负责人 |
| `reason` | ✅ | 操作原因说明 |

### 注意事项

- 与 rdAdmin 接口不同，epAdmin 支持**全量覆盖**（可增、删、改顺序一步完成）
- 测试负责人为非必填角色，可以为空
- 字段名为 `ep_admin`，注意区分 rdAdmin 接口使用的 `rd_admin`

---

## 接口六：移交服务开发负责人

用于**当前用户将自己的开发负责人身份移交给指定人**。操作主体是当前登录用户（Token 对应的人），移交后当前用户会从 rdAdmin 中移除，接收人会加入 rdAdmin。

```bash
curl -s --max-time 10 -X POST "${AVATAR_BASE_URL}/api/v2/avatar/workflow/flow/create/transfer_service_admin" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl" \
  -H "Content-Type: application/json" \
  -d '{
    "input": {
      "appkey": "<服务Appkey>",
      "service_name": "<服务key>",
      "rd_admin": "<接收人的mis>"
    }
  }'
```

### 参数说明

| 参数 | 必填 | 说明 |
|------|------|------|
| `appkey` | ✅ | 服务唯一标识 |
| `service_name` | ✅ | 服务 key |
| `rd_admin` | ✅ | 接收人的 mis（移交目标） |

### 注意事项

- 操作主体是**当前登录用户**，即"我把我自己的负责人身份移交给 ta"
- 无需 `reason` 字段（与其他接口不同）
- 只能移交自己的身份，不能代替他人移交

---

## 接口七：移交服务测试负责人

用于**当前用户将自己的测试负责人身份移交给指定人**。操作主体是当前登录用户（Token 对应的人），移交后当前用户会从 epAdmin 中移除，接收人会加入 epAdmin。

```bash
curl -s --max-time 10 -X POST "${AVATAR_BASE_URL}/api/v2/avatar/workflow/flow/create/transfer_service_ep_admin" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl" \
  -H "Content-Type: application/json" \
  -d '{
    "input": {
      "appkey": "<服务Appkey>",
      "service_name": "<服务key>",
      "ep_admin": "<接收人的mis>"
    }
  }'
```

### 参数说明

| 参数 | 必填 | 说明 |
|------|------|------|
| `appkey` | ✅ | 服务唯一标识 |
| `service_name` | ✅ | 服务 key |
| `ep_admin` | ✅ | 接收人的 mis（移交目标） |

### 注意事项

- 操作主体是**当前登录用户**，即"我把我自己的测试负责人身份移交给 ta"
- 无需 `reason` 字段
- 只能移交自己的身份，不能代替他人移交
- 字段名为 `ep_admin`，注意区分 rdAdmin 移交接口的 `rd_admin`

---

## 接口汇总

| 接口 | 操作 | 对象 | 增删改 |
|------|------|------|--------|
| `update_service_owner` | 修改 Owner | admin | 替换（仅1人） |
| `add_service_admin` | 新增开发负责人 | rdAdmin | 仅增 |
| `update_service_admin` | 调整开发负责人顺序 | rdAdmin | 仅改顺序，不能增删 |
| `delete_service_admin` | 删除开发负责人 | rdAdmin | 仅删 |
| `update_service_test_principal` | 更新测试负责人 | epAdmin | 增删改均支持（全量覆盖） |
| `transfer_service_admin` | 移交开发负责人 | rdAdmin | 当前用户移交给指定人 |
| `transfer_service_ep_admin` | 移交测试负责人 | epAdmin | 当前用户移交给指定人 |

---

## 操作流程

1. 获取用户 Token（`${user_access_token}`）
2. 调用服务详情接口获取 `service_name`（`key` 字段）和当前负责人列表
3. 根据用户意图选择对应接口，构造请求 Body
4. 执行接口调用，解析返回
5. 若 `state=2`（预检通过）：告知用户流程已提交，展示流程 ID
6. 若 `state=3`（预检拦截）：展示 `checkList[].msg` 拦截原因，引导用户修正

---

## 展示格式建议

**预检通过：**
```
✅ 操作已提交，预检通过
流程 ID：11041777
如需查看审批进度，可通过流程 ID 查询。
```

**预检拦截：**
```
❌ 操作被预检拦截，原因：
  • 不允许删除服务owner，请检查

请修正后重试。
```
