---
name: avatar-jumper
description: Avatar 跳板机（Jumper）管理子 Skill。支持查看跳板机账号状态、解锁账号、重置账号密码、添加跳板机账号、添加跳板机权限。当用户提到跳板机、Jumper、跳板机账号状态、跳板机解锁、跳板机密码重置、添加跳板机账号、跳板机授权、跳板机权限申请等时激活。

metadata:
  skillhub.creator: ""
  skillhub.version: "V3"
  skillhub.source: "custom"
  skillhub.high_sensitive: "true"

skill-dependencies:
  mtsso-skills-official:
    audience:
      - "jumper-web"
      - "c1e095b546"
---

# Avatar 跳板机（Jumper）管理

通过 curl 直接调用 Avatar 跳板机相关接口。

> **鉴权说明**：本 Skill 依赖 `mtsso-skills-official` 进行 SSO 鉴权。Token 获取方式请参考 [mtsso-skills-official](../mtsso-skills-official/SKILL.md)。

---

## 环境与域名

本 Skill 涉及两套域名体系，需根据用户意图分别判断：

**判断规则：** 用户提问中包含"海外"、"境外"、"Keeta"、"Keetapp"等关键字时，使用海外版域名；否则默认国内版。

### 跳板机接口域名（功能一：查看账号状态）

| 环境 | 域名 |
|------|------|
| 国内版（默认） | `https://jumper-api.vip.sankuai.com` |
| 海外版 | `https://jumper-api.keetapp.com` |

```bash
# 国内版（默认）
JUMPER_BASE_URL="https://jumper-api.vip.sankuai.com"

# 海外版
JUMPER_BASE_URL="https://jumper-api.keetapp.com"
```

### Avatar workflow 接口域名（功能二～五：解锁/重置密码/添加账号/添加权限）

| 环境 | 域名 |
|------|------|
| 国内版（默认） | `https://avatar.vip.sankuai.com` |
| 海外版 | `https://avatar.vip.keetapp.com` |

```bash
# 国内版（默认）
AVATAR_BASE_URL="https://avatar.vip.sankuai.com"

# 海外版
AVATAR_BASE_URL="https://avatar.vip.keetapp.com"
```

**每次回复查询结果时，在结尾附加：**

> 💡 默认查询的是国内数据。如需操作海外版，请在提问时加上"海外"、"境外"、"Keeta"或"Keetapp"等关键字。

---



## 功能一：查看跳板机账号状态

查询当前登录用户的跳板机账号状态，无需传参，后端根据 SSO Token 自动识别用户身份。

```bash
curl -s --max-time 10 -X GET "${JUMPER_BASE_URL}/api/v2/jumper/user/state" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl" \
  -H "Content-Type: application/json"
```

**返回字段说明：**

| 字段 | 说明 |
|------|------|
| `uid` | 用户 UID |
| `name` | 姓名 |
| `loginName` | mis 账号 |
| `role` | 角色（如 rd） |
| `organization` | 所属组织 |
| `enable` | 账号状态：`1` = 正常，`0` = 禁用 |
| `registerTime` | 注册时间 |
| `loginTime` | 最近登录时间 |
| `passwordMtime` | 密码最后修改时间 |
| `publicKeyTime` | 公钥设置时间（null 表示未设置） |

**返回结果处理：**
- 向用户展示账号状态（`enable=1` 为正常，`0` 为禁用）
- 展示账号基本信息：姓名、mis 账号、角色、组织
- 展示时间信息：最近登录、密码修改时间
- 如账号处于禁用/锁定状态，提示用户可使用"解锁跳板机账号"功能进行解锁

---

## 功能二：解锁跳板机账号

解锁走 Avatar workflow 流程，域名为 `${AVATAR_BASE_URL}`（国内/海外），audience 用 `c1e095b546`。

> ⚠️ 此操作为写操作，**必须向用户确认目标账号后再执行**。

### 前置检查：先确认账号状态

执行解锁前，**必须先调用功能一查询账号状态**：
- 如果 `data.enable == 1`（账号正常）：**不执行解锁，告知用户账号状态正常，无需解锁**
- 如果 `data.enable == 0` 或接口返回异常状态：继续执行解锁流程

### 第一步：发起解锁流程（预检）

```bash
# 注意：此接口使用 avatar_token（audience=c1e095b546），不是 jumper_token
curl -s --max-time 60 -X POST "${AVATAR_BASE_URL}/api/v2/avatar/workflow/flow/create/user_unlock" \
  -H "Cookie: ssoid=${avatar_token}; inf_ssoid=${avatar_token}; yun_portal_ssoid=${avatar_token}" \
  -H "X-Client: agent-curl" \
  -H "Content-Type: application/json" \
  -d '{"input":{"type":"user_unlock","login_name":"<mis账号>"}}'
```

**预检结果处理（`data.checkList`）：**
- `error` 类型：**中止流程**，告知用户拦截原因
- `warning` 类型：展示警告内容，**询问用户是否确认继续**
- 为空：预检通过，询问用户是否确认提交

提取 `data.id`（flowId）供下一步使用。

### 第二步：确认提交

用户确认后，调用 confirm 接口正式发起流程：

```bash
curl -s --max-time 60 -X POST "${AVATAR_BASE_URL}/api/v2/avatar/workflow/flow/check/{flowId}/confirm" \
  -H "Cookie: ssoid=${avatar_token}; inf_ssoid=${avatar_token}; yun_portal_ssoid=${avatar_token}" \
  -H "X-Client: agent-curl" \
  -H "Content-Type: application/json"
```

**confirm 成功后告知用户：**
- 解锁申请已提交，流程 UUID 为 `{uuid}`
- 流程一般需要**领导审批**，审批通过后账号恢复可用
- 可前往 Avatar 查看详情：`${AVATAR_BASE_URL}/v2/service/workflow/detail?flowId={uuid}`

---

## 功能三：重置跳板机账号密码

密码重置同样走 Avatar workflow 流程，域名为 `${AVATAR_BASE_URL}`（国内/海外），audience 用 `c1e095b546`。

> ⚠️ 此操作为写操作，**必须向用户确认目标账号后再执行**。

### 第一步：发起密码重置流程（预检）

```bash
# 注意：此接口使用 avatar_token（audience=c1e095b546）
curl -s --max-time 60 -X POST "${AVATAR_BASE_URL}/api/v2/avatar/workflow/flow/create/password_reset" \
  -H "Cookie: ssoid=${avatar_token}; inf_ssoid=${avatar_token}; yun_portal_ssoid=${avatar_token}" \
  -H "X-Client: agent-curl" \
  -H "Content-Type: application/json" \
  -d '{"input":{"type":"password_reset","login_name":"<mis账号>"}}'
```

**预检结果处理（`data.checkList`）：**
- `error` 类型：**中止流程**，告知用户拦截原因
- `warning` 类型：展示警告内容，**询问用户是否确认继续**
- 为空：预检通过，询问用户是否确认提交

提取 `data.id`（flowId）供下一步使用。

### 第二步：确认提交

用户确认后，调用 confirm 接口正式发起流程：

```bash
curl -s --max-time 60 -X POST "${AVATAR_BASE_URL}/api/v2/avatar/workflow/flow/check/{flowId}/confirm" \
  -H "Cookie: ssoid=${avatar_token}; inf_ssoid=${avatar_token}; yun_portal_ssoid=${avatar_token}" \
  -H "X-Client: agent-curl" \
  -H "Content-Type: application/json"
```

**confirm 成功后告知用户：**
- 密码重置申请已提交，流程 UUID 为 `{uuid}`
- 流程一般需要**领导审批**，审批通过后新密码将通过大象/邮件下发
- 收到新密码后请及时登录修改
- 可前往 Avatar 查看详情：`${AVATAR_BASE_URL}/v2/service/workflow/detail?flowId={uuid}`

---

## 功能四：添加跳板机账号

添加账号走 Avatar workflow 流程，域名为 `${AVATAR_BASE_URL}`（国内/海外），audience 用 `c1e095b546`。

> ⚠️ 此操作为写操作，**必须向用户确认目标账号后再执行**。

### 前置检查：先确认账号是否已存在

执行添加前，**必须先调用功能一查询账号状态**：
- 如果功能一**正常返回账号信息**（`code=0` 且 `data` 不为空）：**不执行添加，告知用户账号已存在，无需重复申请**
- 如果功能一返回账号不存在或报错：继续执行添加流程

### 第一步：发起添加账号流程（预检）

```bash
# 注意：此接口使用 avatar_token（audience=c1e095b546）
curl -s --max-time 60 -X POST "${AVATAR_BASE_URL}/api/v2/avatar/workflow/flow/create/jumper_add_user" \
  -H "Cookie: ssoid=${avatar_token}; inf_ssoid=${avatar_token}; yun_portal_ssoid=${avatar_token}" \
  -H "X-Client: agent-curl" \
  -H "Content-Type: application/json" \
  -d '{"input":{"login_name":"<mis账号>"}}'
```

**预检结果处理（`data.checkList`）：**
- `error` 类型（如"账号已存在"）：**中止流程**，告知用户拦截原因
- `warning` 类型：展示警告内容，**询问用户是否确认继续**
- 为空：预检通过，询问用户是否确认提交

提取 `data.id`（flowId）供下一步使用。

### 第二步：确认提交

用户确认后，调用 confirm 接口正式发起流程：

```bash
curl -s --max-time 60 -X POST "${AVATAR_BASE_URL}/api/v2/avatar/workflow/flow/check/{flowId}/confirm" \
  -H "Cookie: ssoid=${avatar_token}; inf_ssoid=${avatar_token}; yun_portal_ssoid=${avatar_token}" \
  -H "X-Client: agent-curl" \
  -H "Content-Type: application/json"
```

**confirm 成功后告知用户：**
- 添加账号申请已提交，流程 UUID 为 `{uuid}`
- 流程一般需要**领导审批**，审批通过后账号创建完成
- 可前往 Avatar 查看详情：`${AVATAR_BASE_URL}/v2/service/workflow/detail?flowId={uuid}`

---

## 功能五：添加跳板机权限

添加权限走 Avatar workflow 流程，域名为 `${AVATAR_BASE_URL}`（国内/海外），audience 用 `c1e095b546`。支持两种授权范围：**指定 Appkey 下所有机器** 或 **指定特定机器**。

> ⚠️ 此操作为写操作，**必须向用户确认所有参数后再执行**。

### 参数说明

| 参数 | 说明 | 可选值 |
|------|------|--------|
| `reason` | 申请原因（必填） | 任意字符串 |
| `auth_type` | 权限类型 | `login`（登录权限）/ `root`（Root 权限） |
| `role_type` | 授权对象类型 | `user`（按 mis 账号） |
| `role_value` | 授权对象列表 | mis 账号数组，如 `["zhangsan"]` |
| `scope_type` | 授权范围类型 | `appkey`（服务下所有机器）/ `host`（特定机器） |
| `scope_value` | 授权范围值 | Appkey 或机器名 |
| `expire_days` | 有效期（天） | 如 `7`、`30` 等 |

### 收集必要信息

执行前询问用户：
1. **授权对象**：哪个 mis 账号需要申请权限？
2. **权限类型**：登录权限（login）还是 Root 权限（root）？
3. **授权范围**：指定 Appkey（服务下所有机器）还是特定机器？
4. **具体值**：Appkey 或机器名/IP
5. **有效期**：多少天？
6. **申请原因**

### 前置步骤：IP → 主机名转换（scope_type=host 时必须执行）

> ⚠️ 按主机维度申请权限时，`scope_value` 必须是**主机名**（如 `set-hldy-avatar-web02`），不能是 IP 地址。
> 如果用户提供的是 IP，必须先通过以下两步查询对应主机名，再发起申请。

**第一步：通过 IP 反查 Appkey（avatar-appkey 接口三）**

```bash
curl -s --max-time 10 -X GET "${AVATAR_BASE_URL}/api/v2/avatar/appkey/query" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl" \
  -G \
  --data-urlencode "query=<用户提供的IP>"
```

- 若返回空数组：告知用户该 IP 未找到关联服务，请确认 IP 是否正确
- 若返回一个或多个 Appkey：取第一个 `appkey` 和 `env` 进入下一步（若有多个，优先取 `env=prod` 的）

**第二步：通过 Appkey + IP 关键字查主机名（avatar-host 接口二）**

```bash
curl -s --max-time 10 -X POST "${AVATAR_BASE_URL}/api/v2/avatar/host" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl" \
  -H "Content-Type: application/json" \
  -d '{"appkey":"<第一步查到的appkey>","env":"<第一步查到的env>","q":"<用户提供的IP>","page":1,"pageSize":10}'
```

**处理结果：**
- 若返回唯一一条记录：提取 `data.items[0].name` 作为主机名，继续申请流程
- 若返回多条记录：展示列表（主机名 + IP），让用户确认目标机器
- 若返回 0 条：告知用户该 IP 未找到对应主机，请确认 IP 是否正确

### 第一步：发起添加权限流程（预检）

**方式一：指定 Appkey（服务下所有机器）**

```bash
curl -s --max-time 60 -X POST "${AVATAR_BASE_URL}/api/v2/avatar/workflow/flow/create/jumper_add_perm" \
  -H "Cookie: ssoid=${avatar_token}; inf_ssoid=${avatar_token}; yun_portal_ssoid=${avatar_token}" \
  -H "X-Client: agent-curl" \
  -H "Content-Type: application/json" \
  -d '{"input":{"reason":"<申请原因>","auth_type":"<login|root>","role_type":"user","role_value":["<mis账号>"],"scope_type":"appkey","scope_value":"<appkey>","expire_days":<天数>}}'
```

**方式二：指定特定机器（scope_value 必须为主机名，不能为 IP）**

```bash
curl -s --max-time 60 -X POST "${AVATAR_BASE_URL}/api/v2/avatar/workflow/flow/create/jumper_add_perm" \
  -H "Cookie: ssoid=${avatar_token}; inf_ssoid=${avatar_token}; yun_portal_ssoid=${avatar_token}" \
  -H "X-Client: agent-curl" \
  -H "Content-Type: application/json" \
  -d '{"input":{"reason":"<申请原因>","auth_type":"<login|root>","role_type":"user","role_value":["<mis账号>"],"scope_type":"host","scope_value":"<主机名>","expire_days":<天数>}}'
```

**预检结果处理（`data.checkList`）：**
- `error` 类型：**中止流程**，告知用户拦截原因
- `warning` 类型：展示警告内容，**询问用户是否确认继续**
- 为空：预检通过，询问用户是否确认提交

提取 `data.id`（flowId）供下一步使用。

### 第二步：确认提交

用户确认后，调用 confirm 接口正式发起流程：

```bash
curl -s --max-time 60 -X POST "${AVATAR_BASE_URL}/api/v2/avatar/workflow/flow/check/{flowId}/confirm" \
  -H "Cookie: ssoid=${avatar_token}; inf_ssoid=${avatar_token}; yun_portal_ssoid=${avatar_token}" \
  -H "X-Client: agent-curl" \
  -H "Content-Type: application/json"
```

**confirm 成功后告知用户：**
- 权限申请已提交，流程 UUID 为 `{uuid}`
- 流程一般需要**领导审批**，审批通过后权限生效
- 可前往 Avatar 查看详情：`${AVATAR_BASE_URL}/v2/service/workflow/detail?flowId={uuid}`

---

## 操作流程（通用）

1. 识别用户意图（查状态 / 解锁 / 重置密码 / 添加账号 / 添加权限）
2. 获取 Token（本会话内可复用）
3. 收集所需参数（如未提供则询问用户）
4. 向用户展示完整操作参数，**确认后再执行**（写操作必须确认）
5. 执行接口调用，展示预检结果
6. 用户确认后调用 confirm 接口正式提交
7. **告知用户：所有流程均需相关负责人审批后才会生效**，并提供流程详情链接供跟进

## 注意事项

- 跳板机操作属于高敏操作，**写操作（解锁、重置密码、添加账号、添加权限）必须在用户明确确认后再执行**
- **所有发起的流程（解锁/重置密码/添加账号/添加权限）均需审批后才会生效**，confirm 成功仅代表申请已提交进入审批流，不代表操作已执行
- 每次 confirm 成功后，必须向用户提供流程详情链接：`${AVATAR_BASE_URL}/v2/service/workflow/detail?flowId={uuid}`，方便用户跟进审批进度
- 所有操作基于当前 MOA 登录用户身份
- 如遇 MOA 未登录，引导用户在大象/MOA 上完成身份授权后重试
