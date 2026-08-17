---
name: avatar-busy-period
description: 查询美团服务（Appkey）的高峰期封禁信息，并在用户需要时引导发起高峰期解禁流程（临时解禁2小时或长期解禁N天）。通过 curl + SSO Token 直接调用 Avatar 接口，支持国内版和海外版。当用户提到：查询高峰期、服务高峰期、封禁期、服务被封禁、高峰期解禁、申请解禁、在高峰期发布代码、高峰期变更、BusyPeriod、avatar解禁、unlock_deploy、海外高峰期、或提供格式为 com.sankuai.xx.yy / com.keetapp.xx.yy 的 Appkey 并询问其高峰期时激活。

metadata:
  skillhub.creator: "qiusiming"
  skillhub.updater: "qiusiming"
  skillhub.version: "V6"
  skillhub.source: "FRIDAY Skillhub"
  skillhub.skill_id: "12102"
  skillhub.high_sensitive: "false"

skill-dependencies:
  mtsso-skills-official:
    audience:
      - "c1e095b546"
---

# Avatar 高峰期管理

通过 curl 直接调用 Avatar REST 接口查询高峰期，或发起解禁流程。

> **鉴权说明**：本 Skill 依赖 `mtsso-skills-official` 进行 SSO 鉴权。Token 获取方式请参考 [mtsso-skills-official](../mtsso-skills-official/SKILL.md)。

---

## 概念说明

- **高峰期/封禁期**：业务流量高峰时间段，此期间禁止代码发布、配置变更等高风险操作
- **解禁**：在高峰期内申请临时豁免，分为两种：
  - **临时解禁**：固定 2 小时，到期自动恢复封禁
  - **长期解禁**：自定义天数（N 天后到期）
- 解禁需要**申请人 Leader 或部门解禁审核人**审批后生效

---

## 环境与域名

本 Skill 支持国内版和海外版两套环境，SSO ClientId 相同，仅域名不同：

| 环境 | 域名 |
|------|------|
| 国内版（默认） | `https://avatar.vip.sankuai.com` |
| 海外版 | `https://avatar.vip.keetapp.com` |

**判断规则：** 用户提问中包含以下任意关键字时，使用海外版域名；否则默认国内版：

> 海外、境外、Keeta、Keetapp、keetapp、overseas

在执行命令前，先确定 `AVATAR_BASE_URL`：

```bash
# 国内版（默认）
AVATAR_BASE_URL="https://avatar.vip.sankuai.com"

# 海外版（用户提到"海外"、"境外"、"Keeta"、"Keetapp" 等关键字时使用）
AVATAR_BASE_URL="https://avatar.vip.keetapp.com"
```

**回复时提示用户：** 每次回复查询结果时，在结尾附加一行说明：

> 💡 默认查询的是国内 Avatar 数据。如需查询海外版，请在提问时加上"海外"、"境外"、"Keeta"或"Keetapp"等关键字。

---



## 查询服务高峰期

国内版和海外版统一使用 v1 cf 接口：

```bash
curl -s --max-time 10 -X GET "${AVATAR_BASE_URL}/api/v1/cf/component/busyperiod/appkey/{appkey}/hit" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl" \
  -H "Content-Type: application/json"
```

示例（国内）：
```bash
curl -s --max-time 10 -X GET "${AVATAR_BASE_URL}/api/v1/cf/component/busyperiod/appkey/com.sankuai.avatar.develop/hit" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl" \
  -H "Content-Type: application/json"
```

示例（海外）：
```bash
curl -s --max-time 10 -X GET "${AVATAR_BASE_URL}/api/v1/cf/component/busyperiod/appkey/com.keetapp.avatartestapp.develop/hit" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl" \
  -H "Content-Type: application/json"
```

### ⚠️ 如何判断当前是否处于高峰期

以 `data.action` 字段作为唯一权威判断依据：

| `data.action` 值 | 含义 |
|----------------|------|
| `"OPEN"` | ✅ 当前**不在**高峰期，允许发布/变更 |
| `"CLOSE"` | 🔴 当前**处于**高峰期封禁，禁止发布/变更 |

返回示例：
```json
{
  "code": 0,
  "message": "操作成功",
  "data": {
    "action": "OPEN",
    "busyPeriodTimeDisplay": "周一 09:00~20:00; 周四, 周五 18:00~23:59",
    "display": "业务高峰期是: 周一 09:00~20:00; ...",
    "auditors": null,
    "type": "info",
    "unlocked": null
  }
}
```

**查询后**，向用户总结：
1. 当前是否处于高峰期封禁（依据 `data.action`）
2. 高峰期时间段（`data.busyPeriodTimeDisplay`）
3. 如已解禁，展示解禁到期时间

---

## 发起高峰期解禁

在用户确认需要解禁后，询问：
1. **解禁类型**：临时（2小时）还是长期（几天）？
2. **解禁原因**（必填）：如"紧急故障修复"
3. **备注**（选填）

### 临时解禁（2小时）

```bash
curl -s --max-time 60 -X POST "${AVATAR_BASE_URL}/api/v2/avatar/workflow/flow/create/unlock_deploy" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl" \
  -H "Content-Type: application/json" \
  -d '{"input":{"appkey":"<appkey>","reason":"<解禁原因>","comment":"<备注>"}}'
```

### 长期解禁（N天）

```bash
curl -s --max-time 60 -X POST "${AVATAR_BASE_URL}/api/v2/avatar/workflow/flow/create/unlock_deploy" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl" \
  -H "Content-Type: application/json" \
  -d '{"input":{"appkey":"<appkey>","end_after":<天数>,"reason":"<解禁原因>","comment":"<备注>"}}'
```

> `comment` 为非必填，可省略或留空。

**发起后**，从返回结果中提取 `data.uuid`，告知用户：
- 解禁申请已提交，流程 ID 为 `{uuid}`
- 解禁流程一般需要**领导审批**，如有不便也可联系 **SRE 负责人**进行审批
- 审批通过后方可进行变更操作
- 可前往 Avatar 系统查看解禁流程详情：`https://avatar.mws.sankuai.com/v2/service/workflow/detail?flowId={uuid}（国内）或 https://avatar.mws.keetapp.com/v2/service/workflow/detail?flowId={uuid}（海外）`

---

## 操作流程

1. 用户提供 Appkey（或从上下文提取）
2. 获取 Token → 执行查询，总结当前高峰期状态
3. 如用户需要解禁 → 收集解禁类型和原因 → 执行解禁命令
4. 解禁申请提交后，提示用户等待审批

## 注意事项

- 解禁后变更操作不再受限，可能影响业务稳定性，**提醒用户谨慎操作**
- 所有高峰期（包括系统强制封禁、部门强制封禁）均支持服务解禁，解禁申请流程相同
- Appkey 格式：`com.sankuai.xx.yy`
- 所有查询基于当前 MOA 登录用户身份，无需手动指定 mis
- 如遇 MOA 未登录，引导用户在大象/MOA 上完成身份授权后重试
