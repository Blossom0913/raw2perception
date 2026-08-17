---
name: avatar-host-reboot
description: Avatar 平台主机重启子 Skill。支持：对服务下的指定机器发起重启申请流程，支持批量重启（分批次、需人工审批）。当用户提到：重启机器、重启主机、机器重启、重启服务器、发起重启流程等时激活。

metadata:
  skillhub.creator: "qiusiming"
  skillhub.version: "V3"

skill-dependencies:
  mtsso-skills-official:
    audience:
      - "c1e095b546"   # Avatar 接口，域名 avatar.vip.sankuai.com（Cookie 鉴权）
---

# Avatar 主机重启

通过 curl 直接调用 Avatar REST 接口，对服务下的指定机器发起重启流程。

> **鉴权说明**：本 Skill 依赖 `mtsso-skills-official` 进行 SSO 鉴权。Token 获取方式请参考 [mtsso-skills-official](../mtsso-skills-official/SKILL.md)。

---

## 环境与域名

| 环境 | Avatar 域名 |
|------|------------|
| 国内版（默认） | `https://avatar.vip.sankuai.com` |
| 海外版 | `https://avatar.vip.keetapp.com` |

**判断规则：** 用户提问中包含以下任意关键字时，使用海外版域名；否则默认国内版：

> 海外、境外、Keeta、Keetapp、keetapp、overseas

```bash
AVATAR_BASE_URL="https://avatar.vip.sankuai.com"   # 国内版（默认）
# AVATAR_BASE_URL="https://avatar.vip.keetapp.com"  # 海外版
```

**鉴权 Header：**
```bash
-H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}"
-H "X-Client: agent-curl"
```

---

## 完整操作流程

### 第一步：识别 appkey

根据用户提供的信息，分两种情况处理：

**情况 A：用户提供了 appkey**

通过全量服务查询接口确认服务真实存在（参考 [avatar-appkey.md](avatar-appkey.md) 接口二）：

```bash
curl -s --max-time 10 -X GET "${AVATAR_BASE_URL}/api/v2/avatar/appkey" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl" \
  -G \
  --data-urlencode "page=1" \
  --data-urlencode "pageSize=5" \
  --data-urlencode "query=<appkey>"
```

- 若 `totalCount=0` 或无精确匹配条目，告知用户服务不存在，终止流程。

**情况 B：用户只提供了 IP 或主机名（未提供 appkey）**

通过反查接口确定 appkey（参考 [avatar-appkey.md](avatar-appkey.md) 接口三）：

```bash
curl -s --max-time 10 -X GET "${AVATAR_BASE_URL}/api/v2/avatar/appkey/query" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl" \
  -G \
  --data-urlencode "query=<IP或主机名>"
```

- 返回 `data[]` 中每项含 `appkey` 和 `env`，同时记录每台机器对应的 env，供后续使用。
- 若反查结果为空，告知用户机器不存在或无权查询，终止流程。
- 若多台机器反查出不同的 appkey，告知用户这些机器不属于同一个服务，无法在一次操作中处理，终止流程。

---

### 第二步：查询主机信息 & 补全缺失字段

重启接口需要同时提供 `ip_lan`（内网 IP）和 `name`（主机名）。本步骤分两个子步骤完成。

由于一个流程只能包含同一 env 的机器，当机器跨多个 env 时，**按 env 分组**，分别操作。

#### 子步骤 A：调 title 接口获取各维度分布（含 SET 机器数）

对每个涉及的 env，调用 title 接口：

```bash
curl -s --max-time 10 -X GET "${AVATAR_BASE_URL}/api/v2/avatar/host/title" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl" \
  -G \
  --data-urlencode "appkey=<appkey>" \
  --data-urlencode "env=<env>" \
  --data-urlencode "requireNodeStatus=false"
```

从返回中提取两项数据：

1. **env 总机器数**：各维度数量之和（或取 `cell` 数组所有 value 的数量合计）。更简便的做法：随后的主机列表接口会返回 `totalCount`，以该值为准。
2. **各 SET 机器数**：读取返回中的 `cell` 数组，每项格式为 `{"text": "SET名(N台)", "value": "SET名称"}`，从 `text` 中解析出数量 N，建立 `setName → count` 的映射表。

> `cell` 数组中，`value` 为空字符串的条目代表「未分配 SET」的机器，记为 `(无SET)` 分组。

#### 子步骤 B：调主机列表接口校验 & 补全字段

```bash
curl -s --max-time 10 -X POST "${AVATAR_BASE_URL}/api/v2/avatar/host" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "Content-Type: application/json" \
  -H "X-Client: agent-curl" \
  -d '{
    "appkey": "<appkey>",
    "env": "<env>",
    "requireNodeStatus": false,
    "page": 1,
    "pageSize": 100
  }'
```

**此子步骤完成以下工作：**

1. **校验主机存在**：将用户指定的机器（`ip_lan` / `name`）与返回结果逐一比对，确认每台机器均属于该 appkey。找不到匹配的，列出来告知用户，并询问是跳过还是终止。
2. **补全字段**：
   - 用户只提供了 IP → 从返回中取对应的 `name`
   - 用户只提供了主机名 → 从返回中取对应的 `ip_lan`
3. **记录每台机器所属 SET**：从返回列表中的 `cell` 字段读取每台机器的 SET 名称（空值记为 `(无SET)`），供下一步批次规划使用。
4. **获取 env 总机器数**：记录返回的 `totalCount`（该 env 下所有机器总数）。

> ⚠️ **跨环境提示**：若用户指定的机器跨越多个 env，需明确告知用户「这些机器跨越了多个环境（如 prod/staging），将分别发起独立流程处理」，得到用户确认后再继续。

---

### 第三步：批次规划

**单批次限制（全局强制）：**
- 每个重启流程中，机器数量**同时满足**以下两个上限，取两者中的较小值：
  1. **env 维度**：不超过该 env 总机器数的 **10%**（向上取整，最少 1 台）
  2. **SET 维度**：不超过同 env 下**相同 SET** 的机器总数的 **10%**（向上取整，最少 1 台）
- 同时进行的流程数**不超过 10 个**

> 一个流程中的所有机器必须属于同一个 SET（因为 SET 维度限制是针对单个 SET 计算的）。若用户指定的机器跨越多个 SET，必须按 SET 拆分为多个流程。

**批次规划步骤：**

1. 按 env + SET 二维分组：先将机器按 env 分组，再在每个 env 内按 SET 进一步分组
2. 对每个 (env, SET) 组分别计算上限：
   - `env_limit = max(1, ceil(env_total × 10%))`（env 总机器数来自第二步 `totalCount`）
   - `set_limit = max(1, ceil(set_total × 10%))`（SET 机器数来自第二步 title 接口的 `cell` 数组）
   - `max_per_batch = min(env_limit, set_limit)`
3. 将该组机器按 `max_per_batch` 分批，每批作为一个流程
4. 汇总所有流程，若总数 > 10，按每轮 10 个拆分为多轮，每轮完成后再发起下一轮

**计算示例一（SET 维度成为瓶颈）：**
```
prod 环境共 100 台，env_limit = ceil(100 × 10%) = 10
其中 SET=waimai-north 共 8 台，set_limit = ceil(8 × 10%) = 1
max_per_batch = min(10, 1) = 1 台/流程

用户要重启 waimai-north 下的 3 台 → 分 3 个流程（1+1+1）
```

**计算示例二（env 维度成为瓶颈）：**
```
prod 环境共 50 台，env_limit = ceil(50 × 10%) = 5
其中 SET=waimai-south 共 30 台，set_limit = ceil(30 × 10%) = 3
max_per_batch = min(5, 3) = 3 台/流程

用户要重启 waimai-south 下的 9 台 → 分 3 个流程（3+3+3）
```

**计算示例三（跨 SET，需拆分）：**
```
prod 环境共 60 台，env_limit = 6
用户要重启 8 台，其中：
  - SET=waimai-north（20台）→ set_limit=2，max=min(6,2)=2 → 4台分2个流程
  - SET=waimai-south（40台）→ set_limit=4，max=min(6,4)=4 → 4台分1个流程
共 3 个流程，3 ≤ 10，一次性发起
```

**计算示例四（无 SET 的机器）：**
```
机器未分配 SET（cell 为空）时，仅受 env 维度约束：
prod 环境共 30 台，env_limit = 3，max_per_batch = 3
```

---

### 第四步：二次确认

将批次规划结果完整展示给用户，**等待用户明确确认后**再发起流程。

展示格式示例（多流程场景）：

```
即将发起主机重启，请确认以下信息：

服务：com.sankuai.avatar.develop
重启原因：功能测试

共 2 台机器，拆为 2 个流程：
  prod 环境共 6 台（env 上限 1 台/流程）
  SET=set-hlsc 共 6 台（SET 上限 1 台/流程）
  → 单流程上限取两者较小值：1 台/流程

流程 1（prod · SET: set-hlsc，1 台）：
  • set-hlsc-avatar-develop12（<内网IP地址>）

流程 2（prod · SET: set-hlsc，1 台）：
  • set-hlsc-avatar-develop08（<内网IP地址>）

⚠️ 注意：每个流程均需人工审批后才会执行重启，请在 Avatar 平台跟进审批进度。

确认逐个发起？
```

> 用户确认后再调用发起接口；如用户修改了机器列表或原因，重新规划批次后再次确认。

---

### 第五步：发起重启流程（create）

> ⚠️ **此操作会在 Avatar 平台创建真实重启工单**，用户确认后才能调用。

```bash
curl -s --max-time 60 -X POST "${AVATAR_BASE_URL}/api/v2/avatar/workflow/flow/create/hosts_reboot" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "Content-Type: application/json" \
  -H "X-Client: agent-curl" \
  -d '{
    "input": {
      "env": "<env>",
      "reason": "<重启原因>",
      "appkey": "<appkey>",
      "hosts": [
        {"ip_lan": "<内网IP>", "name": "<主机名>"},
        ...
      ]
    }
  }'
```

### 请求参数说明

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `input.env` | string | ✅ | 环境：`prod` / `staging` / `test` / `dev`；一个流程只能包含同一环境的机器 |
| `input.reason` | string | ✅ | 重启原因，显示在工单上 |
| `input.appkey` | string | ✅ | 目标服务唯一标识 |
| `input.hosts` | array | ✅ | 待重启机器列表，每项必须同时包含 `ip_lan` 和 `name` |
| `input.hosts[].ip_lan` | string | ✅ | 机器内网 IP |
| `input.hosts[].name` | string | ✅ | 主机名 |

### 返回字段说明

返回在 `.data` 下：

| 字段 | 说明 | 示例 |
|------|------|------|
| `id` | 工单 ID（数字，confirm 接口使用） | `10608985` |
| `uuid` | 工单 UUID（详情链接使用） | `0783b8b7-...` |
| `state` | 当前状态码 | `3`（预检拦截）/ `4`（预检预警）等 |
| `stateName` | 当前状态名 | `预检拦截` / `预检预警` 等 |
| `checkList` | 预检结果列表 | — |

**`checkList` 每项结构：**

| 字段 | 说明 | 值 |
|------|------|-----|
| `type` | 级别 | `warning` / `error` |
| `msg` | 内容（可能含 HTML 标签，展示时过滤） | `"当前服务处于高峰期，禁止操作！"` |

---

### 第六步：展示预检结果 & 用户确认

流程 create 接口调用成功后，**不代表重启已真正发起**，需展示预检结果并等待用户确认，再调用 confirm 接口实际提交。

**预检结果处理规则：**

| checkList 情况 | 处理方式 |
|--------------|---------|
| 为空 / 仅含 `warning` | 展示警告内容，询问用户是否确认提交 |
| 含 `error` | 告知用户流程已被预检拦截（过滤 HTML 标签后展示 msg），**此流程无法提交**，询问用户：① 跳过这台/这批，继续下一个流程；② 中止整批操作 |

展示格式示例（warning 场景）：

```
流程 1 预检结果（set-hlsc-avatar-develop12）：

  ⚠️ 请注意：...

确认提交此流程？
```

展示格式示例（error 场景）：

```
流程 1 预检被拦截（set-hlsc-avatar-develop12）：

  ❌ 当前服务处于高峰期，禁止操作！

此流程无法提交。请选择：
  1. 跳过这台，继续发起后续流程
  2. 中止整批操作
```

用户选择确认（warning 场景）后，调用 confirm 接口：

```bash
curl -s --max-time 60 -X POST "${AVATAR_BASE_URL}/api/v2/avatar/workflow/flow/check/{flowId}/confirm" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl"
```

| 参数 | 位置 | 说明 |
|------|------|------|
| `flowId` | path | create 接口返回的 `.data.id`（数字） |

> 无需 Body。

confirm 成功后，展示：

```
✅ 流程 1 已提交！
流程详情：https://avatar.mws.sankuai.com/v2/service/workflow/detail?flowId=<uuid>
```

> 详情链接中的 `flowId` 使用 create 接口返回的 `.data.uuid`（非数字 id）。

用户选择跳过或取消时，展示：

```
流程 1 已跳过（预创建工单 ID：10608985 未提交）。
如需后续处理，请前往 Avatar 平台：
https://avatar.mws.sankuai.com/v2/service/workflow/detail?flowId=<uuid>
```

---

### 第七步：多流程 / 多批次处理

**同一批次内有多个流程（≤ 10 个）：**

对每个流程**依次**执行 create → 展示预检 → 用户确认 → confirm 的完整流程。

- 某个流程被跳过（用户选择跳过）→ 记录跳过，继续下一个流程
- 某个流程用户选择「中止整批」→ 停止后续所有流程，汇总展示已完成和未发起的情况
- 所有流程处理完毕后，汇总展示本批次结果：

```
本批次处理完毕：

  ✅ 流程 1（set-hlsc-avatar-develop12）已提交
     https://avatar.mws.sankuai.com/v2/service/workflow/detail?flowId=<uuid1>

  ⏭️ 流程 2（set-hlsc-avatar-develop08）已跳过（预检 error）

⏳ 已提交的流程需人工审批后才会执行重启，请前往 Avatar 平台跟进。
如需查询审批进度，可使用流程查询功能（avatar-flow.md）。
```

**需要多轮（流程总数 > 10）：**

发起第一轮（10 个流程）后，告知用户：

```
第一轮 10 个流程已全部处理完毕，请在 Avatar 平台确认这批机器重启执行成功后，
告诉我继续发起下一轮（剩余 X 个流程）。
```

等用户确认第一轮完成后，再发起第二轮，依此类推。

---

## 注意事项

- 重启属于高风险操作，执行前**必须向用户二次确认**所有参数
- **单流程只能包含同一环境的机器**，跨环境时需拆分为多个流程
- **单流程机器数量受双重 10% 限制**（均向上取整，最少 1 台，取两者较小值）：① 不超过该 env 总机器数的 10%；② 不超过同 env 下相同 SET 机器总数的 10%。此规则全局强制生效
- **跨 SET 的机器必须拆分为独立流程**，不能混在同一个流程里
- **同时发起的流程数不超过 10 个**，避免对后端系统造成压力
- 多批次场景下，需等用户确认前一批次的所有流程执行成功后，再发起下一批次
- 重启流程需人工审批，不支持自动轮询状态；审批进度查询请使用 avatar-flow.md
- 工单的审批、驳回、催审等操作，建议引导用户直接前往 Avatar 平台流程详情页处理
