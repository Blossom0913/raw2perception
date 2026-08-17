---
name: avatar-busy-period-config
description: 管理美团服务（Appkey）的高峰期配置，支持新增、修改、删除高峰期时间段，支持国内版和海外版。通过 curl + SSO Token 直接调用 Avatar 接口，无需安装 mtcli。当用户提到：新增高峰期、添加高峰期、修改高峰期、删除高峰期、配置封禁期、高峰期配置管理、管理高峰期规则、设置高峰期时间、高峰期 CRUD、海外高峰期配置 时激活。

metadata:
  skillhub.creator: "qiusiming"
  skillhub.updater: "qiusiming"
  skillhub.version: "V5"
  skillhub.source: "FRIDAY Skillhub"
  skillhub.skill_id: "16233"
  skillhub.high_sensitive: "false"

skill-dependencies:
  mtsso-skills-official:
    audience:
      - "c1e095b546"
---

# Avatar 高峰期配置管理

通过 curl 直接调用 Avatar REST 接口进行高峰期配置的新增、修改、删除。

> **鉴权说明**：本 Skill 依赖 `mtsso-skills-official` 进行 SSO 鉴权。Token 获取方式请参考 [mtsso-skills-official](../mtsso-skills-official/SKILL.md)。

## 环境与域名

本 Skill 支持国内版和海外版两套环境，SSO ClientId 相同，仅域名不同：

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


```

---

## 支持范围

**本 Skill 仅支持「服务高峰期」维度的配置管理：**

| 支持的维度 | 说明 | 操作权限 |
|-----------|------|---------|
| **服务高峰期** | 针对单个 Appkey 的高峰期规则 | 服务负责人可操作 |

**以下类型均不在本 Skill 支持范围内，请引导用户前往 Avatar 控制台操作：**

| 不支持的维度 | 处理方式 |
|------------|---------|
| 全局高峰期 | 引导至 `${AVATAR_BASE_URL}/` |
| 部门高峰期 | 引导至 `${AVATAR_BASE_URL}/` |
| 应用高峰期 | 引导至 `${AVATAR_BASE_URL}/` |
| 服务 LiteSet 高峰期 | 引导至 `${AVATAR_BASE_URL}/` |
| 业务分组高峰期 | 引导至 `${AVATAR_BASE_URL}/` |

---

## 高峰期类型与优先级

| 类型 | 优先级规则 |
|------|-----------|
| 全局高峰期 | 始终生效，不可被覆盖 |
| 服务高峰期 | 服务 > 应用 > 部门，高优先级生效时低优先级被忽略 |
| 应用高峰期 | 同上 |
| 部门高峰期 | 同上 |
| 服务 LiteSet 高峰期 | 仅对特定 LiteSet 变更生效；未配置则回退服务优先级规则 |
| 业务分组高峰期 | 仅对特定业务分组变更生效；未配置则回退服务优先级规则 |

---

## 高峰期时间设置方式

### 方式一：周循环型

按星期几 + 时间段循环生效，适合常规业务高峰时段。

**weekTime key 对照：**

| key | 星期 |
|-----|------|
| `"1"` | 周一 |
| `"2"` | 周二 |
| `"3"` | 周三 |
| `"4"` | 周四 |
| `"5"` | 周五 |
| `"6"` | 周六 |
| `"7"` | 周日 |

时间格式：`"HH:mm"`（如 `"11:00"`、`"23:59"`、`"24:00"` 表示当天末尾）

### 方式二：指定日期区间型

指定起止日期，整个区间内封禁，适合节假日等一次性场景。

日期格式：`"YYYY-MM-DD HH:mm"`（如 `"2026-04-01 00:00"`）

---

## 查询服务高峰期配置

修改/删除前**必须先查询**，获取配置项的 `id`、`covered`、`periodConfig` 原始值。

```bash
curl -s --max-time 10 -X GET "${AVATAR_BASE_URL}/api/v1/cf/component/busyperiod/appkey/{appkey}" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl" \
  -H "Content-Type: application/json"
```

**返回值为数组**，每项为一条高峰期配置，关键字段：

| 字段 | 说明 |
|------|------|
| `id` | 配置项 ID，**修改和删除时必须提供** |
| `configType` | 配置维度：`APPKEY`=服务、`ORG`=部门、`GLOBAL`=全局 |
| `covered` | `true` 表示被更高优先级覆盖，当前不生效 |
| `display` | 人类可读的时间段描述 |
| `status` | `ONLINE`=启用，`OFFLINE`=禁用 |
| `periodConfig` | 时间配置，修改/删除时需原样带回 |
| `update` / `delete` | `true` 表示当前用户有权限操作该项 |

> 只操作 `configType=APPKEY` 的条目（服务级），`ORG`、`GLOBAL` 类型不支持修改，引导用户去控制台操作。

---

## 新增服务高峰期

### 周循环型

```bash
curl -s --max-time 60 -X POST "${AVATAR_BASE_URL}/api/v2/avatar/workflow/flow/create/busy_period_add" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl" \
  -H "Content-Type: application/json" \
  -d '{
    "input": {
      "status": "ONLINE",
      "actionType": "CLOSE",
      "configType": "APPKEY",
      "covered": false,
      "appkey": "<appkey>",
      "periodConfig": {
        "weekTime": {
          "1": [{"startTime": "11:00", "endTime": "13:00"}, {"startTime": "18:00", "endTime": "20:30"}],
          "2": [{"startTime": "11:00", "endTime": "13:00"}, {"startTime": "18:00", "endTime": "20:30"}],
          "3": [{"startTime": "11:00", "endTime": "13:00"}, {"startTime": "18:00", "endTime": "20:30"}],
          "4": [{"startTime": "11:00", "endTime": "13:00"}, {"startTime": "18:00", "endTime": "20:30"}],
          "5": [{"startTime": "11:00", "endTime": "13:00"}, {"startTime": "18:00", "endTime": "20:30"}],
          "6": [{"startTime": "00:00", "endTime": "23:59"}],
          "7": [{"startTime": "00:00", "endTime": "23:59"}]
        },
        "startDate": null,
        "endDate": null
      },
      "reason": "<申请原因>",
      "description": "<高峰期说明>"
    }
  }'
```

### 指定日期区间型

```bash
curl -s --max-time 60 -X POST "${AVATAR_BASE_URL}/api/v2/avatar/workflow/flow/create/busy_period_add" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl" \
  -H "Content-Type: application/json" \
  -d '{
    "input": {
      "status": "ONLINE",
      "actionType": "CLOSE",
      "configType": "APPKEY",
      "covered": true,
      "appkey": "<appkey>",
      "periodConfig": {
        "weekTime": {},
        "startDate": "<开始时间 YYYY-MM-DD HH:mm>",
        "endDate": "<结束时间 YYYY-MM-DD HH:mm>"
      },
      "reason": "<申请原因>",
      "description": "<高峰期说明>"
    }
  }'
```

**两种方式的参数差异：**

| 参数 | 周循环型 | 指定日期区间型 |
|------|---------|--------------|
| `covered` | `false` | `true` |
| `weekTime` | 填写时间段 | `{}` 空对象 |
| `startDate` / `endDate` | `null` | `"YYYY-MM-DD HH:mm"` |

---

## 修改服务高峰期

> ⚠️ 修改前**必须先查询**获取配置项的 `id`（仅操作 `configType=APPKEY` 且 `update=true` 的条目）

### 周循环型

```bash
curl -s --max-time 60 -X POST "${AVATAR_BASE_URL}/api/v2/avatar/workflow/flow/create/busy_period_update" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl" \
  -H "Content-Type: application/json" \
  -d '{
    "input": {
      "id": <config_id>,
      "actionType": "CLOSE",
      "status": "ONLINE",
      "covered": false,
      "appkey": "<appkey>",
      "configType": "APPKEY",
      "periodConfig": {
        "weekTime": {
          "1": [{"startTime": "11:00", "endTime": "14:00"}, {"startTime": "16:00", "endTime": "19:00"}],
          "2": [{"startTime": "11:00", "endTime": "14:00"}, {"startTime": "16:00", "endTime": "19:00"}],
          "3": [{"startTime": "11:00", "endTime": "14:00"}, {"startTime": "16:00", "endTime": "19:00"}],
          "4": [{"startTime": "11:00", "endTime": "14:00"}, {"startTime": "16:00", "endTime": "19:00"}],
          "5": [{"startTime": "11:00", "endTime": "14:00"}, {"startTime": "16:00", "endTime": "19:00"}],
          "6": [{"startTime": "00:00", "endTime": "24:00"}],
          "7": [{"startTime": "00:00", "endTime": "24:00"}]
        },
        "startDate": null,
        "endDate": null
      },
      "reason": "<修改原因>",
      "description": "<高峰期说明>"
    }
  }'
```

### 指定日期区间型

```bash
curl -s --max-time 60 -X POST "${AVATAR_BASE_URL}/api/v2/avatar/workflow/flow/create/busy_period_update" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl" \
  -H "Content-Type: application/json" \
  -d '{
    "input": {
      "id": <config_id>,
      "actionType": "CLOSE",
      "status": "ONLINE",
      "covered": true,
      "appkey": "<appkey>",
      "configType": "APPKEY",
      "periodConfig": {
        "weekTime": {},
        "startDate": "<开始时间 YYYY-MM-DD HH:mm>",
        "endDate": "<结束时间 YYYY-MM-DD HH:mm>"
      },
      "reason": "<修改原因>",
      "description": "<高峰期说明>"
    }
  }'
```

### 启用 / 禁用高峰期配置

启用和禁用是修改的特殊形式，只变更 `status` 字段，其余字段照抄查询结果原值：

```bash
# 禁用（status 改为 OFFLINE，其余字段照抄）
curl -s --max-time 60 -X POST "${AVATAR_BASE_URL}/api/v2/avatar/workflow/flow/create/busy_period_update" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl" \
  -H "Content-Type: application/json" \
  -d '{"input":{"id":<config_id>,"status":"OFFLINE","actionType":"CLOSE","covered":<covered>,"appkey":"<appkey>","configType":"APPKEY","periodConfig":<原periodConfig>,"reason":"<原因>","description":"<说明>"}}'
```

| 操作 | `status` 值 |
|------|------------|
| 启用 | `"ONLINE"` |
| 禁用 | `"OFFLINE"` |

---

## 删除服务高峰期

> ⚠️ 删除前**必须先查询**获取配置项的 `id`（仅操作 `configType=APPKEY` 且 `delete=true` 的条目）

```bash
curl -s --max-time 60 -X POST "${AVATAR_BASE_URL}/api/v2/avatar/workflow/flow/create/busy_period_delete" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl" \
  -H "Content-Type: application/json" \
  -d '{
    "input": {
      "id": <config_id>,
      "configType": "APPKEY",
      "covered": <covered>,
      "status": "ONLINE",
      "appkey": "<appkey>",
      "actionType": "CLOSE",
      "reason": "<删除原因>",
      "description": "<说明>",
      "periodConfig": <原periodConfig>
    }
  }'
```

> `covered`、`periodConfig` 从查询结果中对应配置项照抄原始值，不需要修改。

---

## 操作流程

1. **确认维度**：如需操作全局/部门/应用/业务分组高峰期，告知不支持，引导至 `${AVATAR_BASE_URL}/`
2. **查询现有配置**：执行查询接口，了解当前配置；修改/删除时必须获取 `id`
3. **确认权限**：仅操作 `configType=APPKEY` 且对应操作标志（`update`/`delete`）为 `true` 的条目
4. **收集参数**：确认 appkey、时间类型（周循环/日期区间）、具体时间段、原因、说明
5. **执行命令**：运行对应 curl 命令
6. **确认结果**：检查返回 `code=0`，重新查询验证变更已生效

---

## 配置规则约束

> ⚠️ **新增前必须遵守以下规则，违反时拒绝执行并告知用户：**

| 规则 | 说明 |
|------|------|
| **周循环配置唯一性** | 一个服务（Appkey）下**只能有一条** `configType=APPKEY` 且 `periodConfig.weekTime` 非空的周循环高峰期配置。新增前查询，若已存在此类配置，**禁止再新增**，必须改为**修改（busy_period_update）**已有配置。 |
| 日期区间配置不限数量 | 指定日期区间型（`weekTime: {}`）可多条共存，不受唯一性限制。 |

**执行逻辑：**

```
用户请求新增周循环高峰期
  → 先查询 /api/v1/cf/component/busyperiod/appkey/{appkey}
  → 检查是否已有 configType=APPKEY 且 weekTime 非空的配置
    → 有：提示"已存在周循环配置（id=xxx，时间段：xxx），不能重复添加，请修改现有配置"
           并主动询问用户是否要修改该配置
    → 无：继续执行新增
```

---

## 注意事项

- `covered: true` 的配置被更高优先级规则覆盖，修改该项不影响当前实际封禁状态
- 全局高峰期始终生效，无法通过服务级配置绕过
- `reason` 和 `description` 均为必填字段
- 修改/删除必须先查询获取配置 `id`，不能凭空填写

---

## 相关 Skill

- `avatar-busy-period`：查询高峰期状态 + 发起解禁申请
