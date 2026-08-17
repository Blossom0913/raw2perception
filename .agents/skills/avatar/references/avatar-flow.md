---
name: avatar-flow
description: 查询美团 Avatar 申请流程及 MCM 变更追溯。支持：(1) 查询当前用户自己发起的申请流程列表；(2) 查询待自己审批的流程列表；(3) 查看某条具体流程的详情信息；(4) 查询主机相关流程涉及的机器列表，并展示新旧机器 diff；(5) 查询指定 IP 地址的变更流程/操作记录——默认查 Avatar 流程（最近10条），用户明确要求"全公司变更"/"MCM"/"所有系统"/"变更追溯"时才查 MCM；(6) 查询指定 IP/机器名的 MCM 全公司变更操作记录（支持自定义时间范围，默认最近24小时）。通过 curl + SSO Token 直接调用 Avatar 接口，支持国内版和海外版。当用户提到：查询申请流程、我发起的流程、我的申请、待审批流程、待我审批、审批列表、流程详情、流程状态、Avatar 流程、flow 审批、审批记录、海外 Avatar、流程涉及的机器、迁移了哪些机器、扩缩容了哪些机器、机器重启流程、上下线机器、查询某个 IP 的变更记录、这台机器做了什么变更、IP 变更历史、操作记录、MCM 变更、变更追溯、全公司变更 时激活。

metadata:
  skillhub.creator: "qiusiming"
  skillhub.updater: "qiusiming"
  skillhub.version: "V4"
  skillhub.source: "FRIDAY Skillhub"
  skillhub.skill_id: "16544"
  skillhub.high_sensitive: "false"

skill-dependencies:
  mtsso-skills-official:
    audience:
      - "c1e095b546"
---

# Avatar 申请流程查询

通过 curl 直接调用 Avatar REST 接口查询申请流程。

> **鉴权说明**：本 Skill 依赖 `mtsso-skills-official` 进行 SSO 鉴权。Token 获取方式请参考 [mtsso-skills-official](../mtsso-skills-official/SKILL.md)。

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

**回复时提示用户：** 每次回复流程查询结果时，在结尾附加一行说明：

> 💡 默认查询的是国内 Avatar 数据。如需查询海外版，请在提问时加上"海外"、"境外"、"Keeta"或"Keetapp"等关键字。

---

## SSO 认证

Token 获取方式请参考 [mtsso-skills-official](../mtsso-skills-official/SKILL.md)。

同一会话内 token 可复用，无需每步重新获取。
---

## 查询指定 IP 的流程列表/操作记录

适用于查询某台机器（IP）在 Avatar 系统中相关的变更流程，默认返回最近 **10 条**。

```bash
curl -s --max-time 10 -X POST "${AVATAR_BASE_URL}/api/v2/avatar/workflow/flow" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl" \
  -H "Content-Type: application/json" \
  -d '{"page":1,"pageSize":10,"templateName":"","env":"","status":"","fuzzy":"<IP地址>","showChildFlow":0}'
```

**用户指定时间范围时**（如"过去一周"、"最近3天"、"2026-04-01 到 2026-04-10"），将对应时间填入 `startTimeGt` / `startTimeLt`：

```bash
curl -s --max-time 10 -X POST "${AVATAR_BASE_URL}/api/v2/avatar/workflow/flow" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl" \
  -H "Content-Type: application/json" \
  -d '{"page":1,"pageSize":10,"templateName":"","env":"","status":"","startTimeGt":"2026-04-17 00:00:00","startTimeLt":"2026-04-24 23:59:59","fuzzy":"10.7.108.61","showChildFlow":0}'
```

**参数说明：**

| 参数 | 说明 |
|------|------|
| `fuzzy` | 机器 IP 地址（支持模糊匹配） |
| `startTimeGt` | 开始时间，可选（格式：`YYYY-MM-DD HH:MM:SS`） |
| `startTimeLt` | 结束时间，可选（格式：`YYYY-MM-DD HH:MM:SS`） |
| `showChildFlow` | 是否展示子流程，默认 0（不展示） |
| `page` / `pageSize` | 分页，默认第 1 页每页 10 条 |

**展示建议：** 以表格形式展示，每条包含：流程名称（Markdown 链接，地址为 `https://avatar.mws.sankuai.com/v2/service/workflow?flowId={applyId}`）、服务 Appkey、操作人（`applyUser` 字段中 `/` 前的中文名，无中文则取完整值）、状态（带 emoji）、申请时间、变更原因（`reason` 字段，为空则显示 `-`）、来源（`source` 字段）。

> 如需查看流程详情或涉及的机器变更，可进一步调用"查看流程详情"或"查询流程涉及的机器"接口。

---

## 查询指定 IP/机器名的全公司系统的变更记录

适用于查询某台机器在**全公司所有变更系统**中的操作记录（非仅 Avatar），数据来源为 MCM 变更追溯平台。

### IP 转机器名

**如果用户输入的是 IP 地址，必须先用 `host` 命令转换为机器名：**

```bash
host <IP地址>
# 示例：host 10.4.233.146
# 输出类似：146.233.4.10.in-addr.arpa domain name pointer set-hldy-giant-dsp-recall146.
# 取最后的主机名（去掉末尾的点）：set-hldy-giant-dsp-recall146
```

### 构造查询参数

MCM 接口的 `params` 字段为 Base64 编码的 JSON，结构如下：

```json
{
  "begin": <开始时间戳毫秒>,
  "end": <结束时间戳毫秒>,
  "host": ["<机器名>"],
  "excludeChildEvent": false
}
```

**时间范围：** 默认查询最近 **24 小时**。用户指定时间范围时按需调整。

用 Python 动态生成编码后的 params：

```bash
python3 -c "
import json, base64, time
now = int(time.time() * 1000)
begin = now - 24 * 3600 * 1000  # 默认最近24小时
end = now
hostname = '<机器名>'  # 替换为实际机器名
params = json.dumps({'begin': begin, 'end': end, 'host': [hostname], 'excludeChildEvent': False}, separators=(',', ':'))
print(base64.b64encode(params.encode()).decode())
"
```

### 发起查询

```bash
MCM_PARAMS=$(python3 -c "
import json, base64, time
now = int(time.time() * 1000)
begin = now - 24 * 3600 * 1000
end = now
hostname = '<机器名>'
params = json.dumps({'begin': begin, 'end': end, 'host': [hostname], 'excludeChildEvent': False}, separators=(',', ':'))
print(base64.b64encode(params.encode()).decode())
")

curl -s -L --max-time 15 \
  "https://mcm.mws.sankuai.com/api/v1/ct/event/listByParams?page=1&pageSize=10&params=${MCM_PARAMS}" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl"
```

**鉴权：** 与 Avatar 接口相同，使用同一 SSO Token（`user_access_token`）。

**参数说明：**

| 参数 | 说明 |
|------|------|
| `begin` / `end` | 时间范围（毫秒时间戳） |
| `host` | 机器名数组（非 IP，需先转换） |
| `excludeChildEvent` | 是否排除子事件，默认 `false` |
| `page` / `pageSize` | 分页，默认第 1 页每页 10 条 |

**展示建议：** 以表格形式展示，每条包含：事件名称/类型、变更系统（来源）、操作人、机器名、开始时间、结束时间、状态。如字段缺失则显示 `-`。

> MCM 变更追溯覆盖全公司所有变更系统，包括 Avatar、发布系统、运维平台等。

---

## 查询我发起的申请流程

```bash
curl -s --max-time 10 -X GET "${AVATAR_BASE_URL}/api/v2/avatar/workflow/flow/apply" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl" \
  -H "Content-Type: application/json"
```

返回最近 **10 条**我发起的申请流程，包含流程 uuid、名称、状态、创建时间等信息。

> ⚠️ 仅返回最近 10 条。如需查看更多，请引导用户前往界面：
> https://avatar.mws.sankuai.com/v2/home/audit

**展示建议：** 以表格形式展示，每条包含：流程名称（以 Markdown 链接形式展示，链接地址为 `https://avatar.mws.sankuai.com/v2/service/workflow?flowId={applyId}`，其中 `{applyId}` 取该条记录的 `applyId` 字段值（即 UUID），显示文本保持原流程名称不变）、服务 Appkey、状态（带 emoji）、申请时间。

---

## 查询待我审批的流程

```bash
curl -s --max-time 10 -X GET "${AVATAR_BASE_URL}/api/v2/avatar/workflow/flow/approve" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl" \
  -H "Content-Type: application/json"
```

返回最近 **10 条**待当前用户审批的流程。

> ⚠️ 仅返回最近 10 条。如需查看更多，请引导用户前往界面：
> https://avatar.mws.sankuai.com/v2/home/audit

**展示建议：** 以表格形式展示，每条包含：流程名称（以 Markdown 链接形式展示，链接地址为 `https://avatar.mws.sankuai.com/v2/service/workflow?flowId={applyId}`）、发起人、服务 Appkey、状态（带 emoji）、申请时间。

---

## 查看流程详情

uuid 来自上面两个查询命令返回结果中的 `applyId` 字段。

```bash
curl -s --max-time 10 -X GET "${AVATAR_BASE_URL}/api/v2/avatar/workflow/flow/{uuid}/detail" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl" \
  -H "Content-Type: application/json"
```

示例：
```bash
curl -s --max-time 10 -X GET "${AVATAR_BASE_URL}/api/v2/avatar/workflow/flow/e86f006f-ec6f-4cc9-a2ce-9fca7abc70b2/detail" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl" \
  -H "Content-Type: application/json"
```

返回该流程的完整信息，包括：流程节点、审批人、当前状态、操作历史等。

> 如需在浏览器中查看完整详情页，可前往：
> https://avatar.mws.sankuai.com/v2/service/workflow?flowId=<uuid>

---

## 查询流程涉及的机器

适用于**机器迁移**（`service_transfer`）等涉及机器变更的流程类型。通过流程的数字 ID（`data.id` 字段，非 uuid）查询本次流程上线/下线的机器列表。

```bash
# type=online  → 本次流程新上线的机器
# type=offline → 本次流程下线（迁出）的旧机器
curl -s --max-time 10 -X GET "${AVATAR_BASE_URL}/api/v2/avatar/workflow/flow/display/host/{id}?type=online&page=1&pageSize=20&orderBy=name&asc=false" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl" \
  -H "Content-Type: application/json"
```

**参数说明：**

| 参数 | 说明 |
|------|------|
| `{id}` | 流程数字 ID，来自流程详情 `data.id` 字段（非 uuid） |
| `type` | `online`（新上线机器）或 `offline`（下线旧机器） |
| `page` | 页码，从 1 开始 |
| `pageSize` | 每页数量，建议 20，不超过 50 |
| `orderBy` | 排序字段，如 `name` |
| `asc` | `true` 升序 / `false` 降序 |

**返回结构：**

```json
{
  "data": {
    "totalCount": 43,
    "page": 1,
    "totalPage": 5,
    "pageSize": 10,
    "items": [
      {
        "name": "set-yg-deliverystaff-dms175",
        "ipv4": "<内网IP地址>",
        "appkey": "com.sankuai.deliverystaff.dms",
        "cell": "",
        "idc": "yg",
        "idcName": "云谷",
        "region": "beijing",
        "config": "4核/8G/150G",
        "kind": "hulk",
        "originType": "结算单元池",
        "env": "prod",
        "status": "SUCCESS"
      }
    ]
  }
}
```

**使用时机：**
- 用户询问"这个流程迁移了哪些机器"、"上线/下线了哪些机器"、"新旧机器对比"
- 先通过 `/flow/{uuid}/detail` 获取流程详情，拿到 `data.id`（数字）和 `data.templateName`，再调本接口
- **支持查询主机信息的流程类型（`templateName`）：**

| templateName | 流程含义 | Diff 类型 |
|---|---|---|
| `service_transfer` | 机器迁移 | online vs offline（迁入/迁出对比） |
| `hosts_exchange` | 机器置换 | online vs offline（新旧对比） |
| `reduced_service` | 服务缩容 | offline（下线机器） |
| `reduced_service_child` | 服务缩容（子流程） | offline（下线机器） |
| `cross_service_reduce` | 跨服务缩容 | offline（下线机器） |
| `activity_host_expand` | 活动扩容 | online（新增机器） |
| `hosts_reboot` | 机器重启 | online/offline（涉及机器） |
| `enable_host` | 机器上线 | online（上线机器） |
| `disable_host` | 机器下线 | offline（下线机器） |
| `disable_host_child` | 机器下线（子流程） | offline（下线机器） |
| `host_util_improve` | 资源利用率治理 | online vs offline（迁入/迁出对比） |

- **其他流程类型**（不在上表中）：不涉及主机变更，跳过机器查询，无需调用本接口
- 当 `templateName` 为 `service_transfer` 或 `hosts_exchange` 或 `host_util_improve` 时，**必须同时查询 `type=online` 和 `type=offline`，展示完整 diff**

### 迁移类流程 Diff 展示规范

当流程类型为 `service_transfer`（机器迁移）或 `host_exchange`（机器置换）时，按以下格式展示新旧机器的变化对比：

**步骤：**
1. 分别拉取 `type=online` 和 `type=offline` 的全量数据（翻页直到 `page >= totalPage`，pageSize 建议 50）
2. 对以下维度分别做汇总对比：IDC、机器配置（config）、SET（cell）、资源池来源（originType）
3. 以对比表格形式展示

**展示格式示例：**

```
📊 机器迁移 Diff（共 43 台）

┌─────────────┬──────────────────────┬──────────────────────────────────┐
│ 维度        │ 迁出（旧）           │ 迁入（新）                       │
├─────────────┼──────────────────────┼──────────────────────────────────┤
│ IDC         │ 兆丰 ×43            │ 云谷 ×14 / 汇海 ×15 / 铭泰 ×14  │
│ 配置        │ 4核/8G/300G ×42     │ 4核/8G/150G ×43                  │
│             │ 4核/8G/384G ×1      │                                  │
│ SET         │ banma-west ×43      │ -（主干道）×43                   │
│ 资源池      │ 结算单元池 ×35      │ 结算单元池 ×39 / - ×4            │
│             │ 通用资源池 ×8       │                                  │
└─────────────┴──────────────────────┴──────────────────────────────────┘

📤 迁出机器（旧，前5条）：
  主机名                        IP               IDC    配置          SET
  set-zf-deliverystaff-dms99   <内网IP地址>   兆丰   4核/8G/300G   banma-west
  ...（共43台，如需完整列表请翻页）

📥 迁入机器（新，前5条）：
  主机名                         IP               IDC    配置          SET
  set-yg-deliverystaff-dms166   <内网IP地址>   云谷   4核/8G/150G   -
  ...（共43台，如需完整列表请翻页）
```

**注意：**
- Diff 汇总表格始终展示，机器明细默认展示前 5 条，如用户需要完整列表再展示全部
- 若 `totalCount` 为 0，说明该流程不涉及机器变更，跳过机器 diff 展示

### 流程未完成时的降级 Diff（input vs offline）

**场景：** 流程处于审批中/执行中等未完成状态（`status` 不为 `SUCCESS`/`FINISHED`），此时 `type=online` 返回为空，无法获取新机器明细。

**降级策略：**
- 旧机器：仍调用 `type=offline` 接口获取（旧机器在流程创建时已确定，始终可用）
- 新机器：改用流程 `input` 字段中的申请参数作为"预期配置"进行对比

**`input` 中可用于对比的关键字段：**

| `input` 字段 | 含义 | 对应 offline 字段 |
|-------------|------|-----------------|
| `count` | 迁入数量 | 对比 offline 的 `totalCount` |
| `cpu` / `mem` / `disk` | 新机器规格 | 对比 offline 的 `config`（格式：`{cpu}核/{mem}G/{disk}G`） |
| `region` | 目标地域 | 对比 offline 的 `region` |
| `cell` | 目标 SET | 对比 offline 的 `cell` |
| `os` | 操作系统 | 对比 offline 的操作系统 |
| `image` | Hulk 镜像 | - |
| `cluster` / `channel` | 资源池类型 | 对比 offline 的 `originType` |

**降级 Diff 展示格式：**

```
📊 机器迁移 Diff（流程执行中，新机器配置来自申请参数）

| 维度     | 迁出（旧，offline 实际值）           | 迁入（新，input 申请参数）         |
|----------|-------------------------------------|-----------------------------------|
| 数量     | 43 台                               | 43 台                             |
| IDC      | 兆丰 ×43                           | 北京（未指定具体IDC，系统分配）    |
| 配置     | 4核/8G/300G ×42 / 4核/8G/384G ×1  | 4核/8G/150G ×43（申请目标）       |
| SET      | banma-west ×43                     | 主干道（cell 为空）               |
| 资源池   | 结算单元池 ×35 / 通用资源池 ×8     | 结算单元池（hulk_common）         |
| 操作系统 | centos6                             | centos6（以 Hulk 镜像为准）       |
| 镜像     | -                                   | 3c07c38_...（Hulk 镜像）         |

⚠️ 新机器配置为申请参数，实际上线后以 type=online 查询结果为准。

📤 迁出机器（旧，前5条）：
  ...（同正常格式）
```

**判断逻辑（伪代码）：**
```
if flow.status in [SUCCESS, FINISHED] and online.totalCount > 0:
    使用完整 Diff（online vs offline）
else:
    使用降级 Diff（input vs offline），并在表格下方注明 ⚠️ 提示
```

---

## 操作流程

1. 用户询问"我的申请" → 获取 Token → 调用 `/flow/apply`，列表展示结果
2. 用户询问"待审批" → 获取 Token → 调用 `/flow/approve`，列表展示结果
3. 用户询问某 IP 的变更记录/流程/操作记录（无特别说明）→ 获取 Token → 调用 `POST /flow`（带 `fuzzy=<IP>`），默认最近 10 条，支持用户指定时间范围
4. 用户明确提到"全公司变更"、"MCM"、"所有系统"、"变更追溯" → 获取 Token → IP 先用 `host` 命令转机器名 → 构造 Base64 params → 调用 MCM 接口
5. 用户想查看某条流程详情 → 从列表中取出 `applyId`，调用 `/flow/{uuid}/detail`
6. 用户询问流程涉及的机器 → 先取详情拿到数字 `id`，调用 `/flow/display/host/{id}?type=online` 和 `type=offline`
7. 用户需要更多记录 → 引导至 https://avatar.mws.sankuai.com/v2/home/audit

**变更记录查询 Avatar vs MCM 选择逻辑：**
- 默认（无特别说明，包括"变更记录"、"操作记录"、"流程"等）→ 查 Avatar 流程
- 用户明确提到"MCM"、"变更追溯"、"全公司变更"、"所有系统" → 查 MCM

## 注意事项

- 所有查询基于当前 MOA 登录用户身份，无需手动指定 mis
- 如遇 MOA 未登录，引导用户在大象/MOA 上完成身份授权后重试
- Token 在当前会话内可复用，无需每次调用都重新换取
- **不支持 AI 直接审批**：如果用户要求直接帮助审批某条流程，须明确告知：目前不支持通过 AI 渠道执行审批操作，请前往系统界面处理。同时提供该流程的详情页地址（如已知 uuid）：
  https://avatar.mws.sankuai.com/v2/service/workflow?flowId=<uuid>

## 风险提示等级说明

流程详情中 `display.text` 数组包含风险提示，每条有 `type` 字段，展示时按等级区分：

| type | 展示方式 |
|------|---------|
| `error` | 🔴 **错误：** {content} |
| `warning` | ⚠️ **警告：** {content} |
| `info` | ℹ️ **提示：** {content} |

如果 `display.text` 为空或不存在，则不展示风险提示区块。