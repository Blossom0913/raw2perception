---
name: avatar-set-group
description: Avatar 平台 SET/LiteSet 与业务分组管理子 Skill。支持：全局查询 SET 列表、全局查询 LiteSet 列表、查询业务分组列表、新增 SET/LiteSet、新增业务分组、私有业务分组追加绑定服务。触发词：查 SET、查 LiteSet、查灰度单元、查业务分组、列出 SET、新增 SET、创建 SET、新建灰度单元、新增分组、追加服务、绑定服务、grouptags 等。

metadata:
  skillhub.creator: ""
  skillhub.version: "V5"

skill-dependencies:
  mtsso-skills-official:
    audience:
      - "c1e095b546"   # Avatar 接口，域名 avatar.vip.sankuai.com（Cookie 鉴权）
---

# Avatar SET/LiteSet 与业务分组管理

通过 curl 直接调用 Avatar REST 接口，查询和管理 SET/LiteSet 及业务分组。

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

## 术语说明

| 术语 | 说明 |
|------|------|
| **SET** | 隔离彻底的流量分流单元，底层数据库、PaaS 均有隔离，适用于强隔离场景 |
| **LiteSet** | 轻量化灰度测试单元，仅服务器层面分流，命名固定前缀 `gray-release-` |
| **业务分组（grouptags）** | 与 SET/LiteSet 正交的另一种流量分流维度，格式为 `La:xxx` |

---

## 功能一：查询 SET 列表（全局）

SET 查询为**全局搜索**，不区分服务，支持按关键字模糊匹配。

```bash
curl -s --max-time 10 -X GET "${AVATAR_BASE_URL}/api/v2/avatar/cell" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl" \
  -G \
  --data-urlencode "type=set" \
  --data-urlencode "query=<关键字>" \
  --data-urlencode "page=1" \
  --data-urlencode "pageSize=10"
```

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `type` | string | ✅ | 固定值 `set` |
| `query` | string | 否 | 模糊搜索关键字，匹配 SET 名称；为空时返回全量（分页） |
| `page` | int | 否 | 页码，默认 1 |
| `pageSize` | int | 否 | 每页条数，默认 10，建议不超过 50 |

### 返回字段说明

返回在 `.data` 下：

| 字段 | 说明 |
|------|------|
| `totalCount` | 符合条件的 SET 总数 |
| `page` / `totalPage` / `pageSize` | 分页信息 |
| `items[]` | SET 列表 |
| `items[].name` | SET 名称（唯一标识） |
| `items[].description` | 描述 |
| `items[].owts` | 所属 OWT 列表（组织/业务线标识） |
| `items[].owtNames` | 所属 OWT 中文名列表，与 `owts` 一一对应 |
| `items[].createdAt` | 创建时间（ISO 8601） |
| `items[].createdBy` | 创建人 |

### 展示格式示例

```
共找到 24 个 SET（关键字：waimai），当前显示第 1-3 条：

1. waimai-north
   描述：医药SET
   所属业务线：外卖研发、闪购、交易系统平台、医药、到家搜索推荐
   创建时间：2018-06-29  创建人：puxiaoxiao

2. waimai-south
   ...

（共 8 页，如需查看更多请告知页码）
```

---

## 功能二：查询 LiteSet 列表（全局）

LiteSet 查询与 SET 完全一致，仅 `type` 参数不同。LiteSet 名称固定以 `gray-release-` 开头。

```bash
curl -s --max-time 10 -X GET "${AVATAR_BASE_URL}/api/v2/avatar/cell" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl" \
  -G \
  --data-urlencode "type=liteset" \
  --data-urlencode "query=<关键字>" \
  --data-urlencode "page=1" \
  --data-urlencode "pageSize=10"
```

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `type` | string | ✅ | 固定值 `liteset` |
| `query` | string | 否 | 模糊搜索关键字；不含 `gray-release-` 前缀也能匹配 |
| `page` / `pageSize` | int | 否 | 分页，同上 |

### 返回字段

与 SET 完全一致，参见「功能一：返回字段说明」。

### 展示格式示例

```
共找到 3 个 LiteSet（关键字：avatar）：

1. gray-release-avatar-test
   描述：我是用来测试灰度链路的
   所属业务线：阿凡达（meituan.avatar）
   创建时间：2020-05-11  创建人：token.avatar

2. gray-release-avatartest
   描述：avatartest
   所属业务线：阿凡达（meituan.avatar）
   创建时间：2019-05-06  创建人：token.avatar

3. gray-release-tbd-change-avatar
   描述：Avatar内部线上容灾演练使用
   所属业务线：服务运维部（dianping.tbd）
   创建时间：2025-01-20  创建人：octoAuth:com.sankuai.avatar.workflow.worker
```

---

## 功能三：查询业务分组列表（全局）

业务分组查询为**全局查询**，不区分服务，支持按关键字、负责人、类型筛选。

```bash
curl -s --max-time 10 -X GET "${AVATAR_BASE_URL}/api/v2/avatar/grouptags" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl" \
  -G \
  --data-urlencode "query=<关键字>" \
  --data-urlencode "admin=<mis>" \
  --data-urlencode "type=<private|public>" \
  --data-urlencode "page=1" \
  --data-urlencode "pageSize=10"
```

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `query` | string | 否 | 关键字模糊搜索，匹配分组名；为空时不过滤 |
| `admin` | string | 否 | 按负责人 mis 筛选，如 `zhangsan`；为空时不过滤 |
| `type` | string | 否 | 分组类型：`private`（限制分组，仅部分服务可用）/ `public`（公共分组，全局所有服务可用）；为空时返回全部类型 |
| `page` | int | 否 | 页码，默认 1 |
| `pageSize` | int | 否 | 每页条数，默认 10，建议不超过 50 |

### 返回字段说明

返回在 `.data` 下：

| 字段 | 说明 |
|------|------|
| `totalCount` | 符合条件的分组总数 |
| `page` / `totalPage` / `pageSize` | 分页信息 |
| `items[]` | 业务分组列表 |
| `items[].groupTags` | 分组标识，格式固定为 `La:xxx` |
| `items[].scene` | 场景标签（如 `burst`、`business`、`rights` 等，业务自定义） |
| `items[].type` | 类型：`private`（限制分组）/ `public`（公共分组） |
| `items[].description` | 分组描述 |
| `items[].admins[]` | 负责人列表，每项含 `loginName`（mis）、`name`（中文名）、`organization`（组织架构） |
| `items[].creator` | 创建人，结构同 `admins` 单项 |
| `items[].scopeCount` | 该分组关联的服务数量（仅 `private` 类型有意义） |
| `items[].createTime` | 创建时间，格式 `yyyy-MM-dd HH:mm:ss` |
| `items[].updateTime` | 最后更新时间 |

### 展示格式示例

```
共找到 125 个业务分组（类型：限制分组），当前显示第 1-3 条：

1. La:burst-rights-seckill  [限制分组]
   描述：权益会场尖刺流量
   场景：burst
   负责人：夏现宾、蒙杰、申海洋
   关联服务数：2
   创建时间：2026-04-16

2. La:business-search-region-route  [限制分组]
   描述：隔离耗时要求高的链路
   场景：business
   负责人：李仝、曲全民
   关联服务数：1
   创建时间：2026-04-14

（共 41 页，如需查看更多请告知页码或缩小筛选条件）
```

---

## 前置：查询可选 OWT（新增 SET/LiteSet 时使用）

新增 SET/LiteSet 时需关联一个或多个 OWT（服务树部门节点）。通过以下两步引导用户选择：

### 第一步：查询用户所在 BG 列表

```bash
curl -s --max-time 10 -X GET "${AVATAR_BASE_URL}/api/v2/avatar/appkeyTree/user/bg" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl"
```

- 返回 `.data`：字符串数组，每项为一个 BG 名称（如 `"服务运维部"`、`"外卖事业部"`）
- 将列表展示给用户，让其选择目标 BG

### 第二步：查询 BG 下的 OWT 列表

```bash
curl -s --max-time 10 -X GET "${AVATAR_BASE_URL}/api/v2/avatar/appkeyTree/owt" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl" \
  -G \
  --data-urlencode "bg=<BG名称>" \
  --data-urlencode "keyword=<关键字>"
```

| 参数 | 必填 | 说明 |
|------|------|------|
| `bg` | ✅ | 第一步用户选择的 BG 名称，需 URL 编码 |
| `keyword` | 否 | 关键字过滤 OWT，为空时返回该 BG 下全量 OWT |

返回 `.data[]` 每项：

| 字段 | 说明 | 示例 |
|------|------|------|
| `key` | OWT 唯一标识（新增接口使用此值） | `meituan.avatar` |
| `name` | OWT 中文名 | `阿凡达` |

**展示示例：**
```
服务运维部下的 OWT（共 17 个，关键字：avatar）：

  1. meituan.avatar — 阿凡达
  2. meituan.avatartestcy — 服务运维部
  3. keetapp.avatartest — 阿凡达国际化测试
  4. keetapp.avatar — 阿凡达白板环境

请选择要关联的 OWT（可多选，输入序号）：
```

> 若用户已知 OWT key（如 `meituan.avatar`），可跳过上述两步直接使用。

---

## 功能四：新增 SET

> ⚠️ **此操作为写操作**，执行前必须向用户二次确认所有参数。

### SET 命名规范

在收集名称时，**必须先在本地校验**，不通过时直接提示用户修正，不发起接口请求：

| 规则 | 说明 |
|------|------|
| 字符集 | 只允许**小写字母**和 `-`，不允许数字、大写字母、下划线等 |
| 长度 | 不超过 **63 个字符** |
| 全局唯一 | 名称全局唯一，后端有强校验，无需提前查重 |

### 操作流程

1. 询问用户：SET 名称、描述（`comment`）
2. **本地校验名称**（字符集 + 长度），不通过立即提示修正
3. 询问用户是否需要**容灾加白**（默认不加白）：
   - 不加白：`is_white: false`，无需其他参数
   - 加白：`is_white: true`，需进一步询问：
     - `white_days`：加白时长（天数）
     - `white_reason`：加白原因
4. 引导用户选择关联 OWT（执行「前置：查询可选 OWT」两步流程）
5. 汇总参数展示给用户，**等待明确确认后**调用创建接口

### 创建接口

```bash
curl -s --max-time 60 -X POST "${AVATAR_BASE_URL}/api/v2/avatar/workflow/flow/create/apply_cell" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "Content-Type: application/json" \
  -H "X-Client: agent-curl" \
  -d '{
    "input": {
      "owt": "<owt_key>",
      "set_name": "<set_name>",
      "comment": "<描述>",
      "is_white": <true|false>,
      "white_days": <加白天数，is_white=false时可省略>,
      "white_reason": "<加白原因，is_white=false时可省略>"
    }
  }'
```

### 请求参数说明

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `owt` | string | ✅ | 关联 OWT 的唯一标识（如 `meituan.avatar`） |
| `set_name` | string | ✅ | SET 名称 |
| `comment` | string | ✅ | SET 描述信息 |
| `is_white` | bool | ✅ | 是否容灾加白，默认 `false` |
| `white_days` | int | 仅 `is_white=true` 时必填 | 加白时长（天数） |
| `white_reason` | string | 仅 `is_white=true` 时必填 | 加白原因 |

> 注：`owt` 目前只支持单个值；若用户选择多个 OWT，需询问以哪个为主，或分多次创建。

### 二次确认示例（无容灾加白）

```
即将新增 SET，请确认以下信息：

  SET 名称：avatar-test
  描述：Avatar测试SET
  关联 OWT：dianping.tbd（服务运维部）
  容灾加白：否

确认创建？
```

### 二次确认示例（有容灾加白）

```
即将新增 SET，请确认以下信息：

  SET 名称：avatar-test
  描述：Avatar测试SET
  关联 OWT：dianping.tbd（服务运维部）
  容灾加白：是
    加白时长：90 天
    加白原因：无需容灾-测试/离线/内部服务或链路，机房宕机影响可控

确认创建？
```

### 返回与预检处理

接口返回结构（`.data`）：

| 字段 | 说明 |
|------|------|
| `id` | 流程 ID（数字） |
| `uuid` | 流程 UUID（用于详情链接） |
| `state` | 流程状态 |
| `checkList` | 预检结果列表，每项含 `level`（`error`/`warning`）和 `message` |

**处理逻辑：**

| 情况 | 处理方式 |
|------|---------|
| `checkList` 为空，或只有 `warning` 级别，**且 state 表示预检通过** | 直接展示成功，**无需**调用 confirm 接口 |
| `checkList` 含 `warning`，**且 state 表示需要确认** | 展示警告内容，询问用户是否继续，用户确认后调用 confirm 接口 |
| `checkList` 含 `error` | 告知用户创建被拦截，展示 error 原因，**不可提交** |

```bash
# confirm 接口（仅在预检有 warning 且需要确认时调用）
curl -s --max-time 60 -X POST "${AVATAR_BASE_URL}/api/v2/avatar/workflow/flow/check/{flowId}/confirm" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl"
```

成功后展示：
```
✅ SET 创建申请已提交！
流程详情：https://avatar.mws.sankuai.com/v2/service/workflow/detail?flowId=<uuid>
```

---

## 功能五：新增 LiteSet

> ⚠️ **此操作为写操作**，执行前必须向用户二次确认所有参数。

### LiteSet 命名规范

在收集名称时，**必须先在本地校验**，不通过时直接提示用户修正，不发起接口请求：

| 规则 | 说明 |
|------|------|
| 前缀 ⚠️ 强制 | 必须以 `gray-release-` 开头；用户未加时**自动补全**并告知 |
| 字符集 ⚠️ 强制 | 只允许**小写字母、数字、`-`**，不允许大写字母、下划线及其他字符 |
| 长度 ⚠️ 强制 | 不超过 **128 个字符**（含前缀） |
| 格式建议 | 推荐按 OWT 命名：`gray-release-{owt_org}-{应用或模块名}`，如 `gray-release-inf-octo`；用户提供合法名称时直接使用，无需强制 |
| 全局唯一 | 名称全局唯一，后端有强校验，无需提前查重 |

### 操作流程

1. 引导用户选择关联 OWT（执行「前置：查询可选 OWT」两步流程）
2. 询问用户：LiteSet 名称（基于 OWT 给出命名建议）、描述（`comment`）
3. **本地校验名称**（前缀 + 字符集 + 长度），不通过立即提示修正；缺少前缀则自动补全
4. 询问用户是否需要**容灾加白**（默认不加白），逻辑同新增 SET
5. 汇总参数展示给用户，**等待明确确认后**调用创建接口

### 创建接口

```bash
curl -s --max-time 60 -X POST "${AVATAR_BASE_URL}/api/v2/avatar/workflow/flow/create/apply_gray_cell" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "Content-Type: application/json" \
  -H "X-Client: agent-curl" \
  -d '{
    "input": {
      "owt": "<owt_key>",
      "set_name": "<gray-release-xxx>",
      "comment": "<描述>",
      "is_white": <true|false>,
      "white_days": <加白天数，is_white=false时可省略>,
      "white_reason": "<加白原因，is_white=false时可省略>"
    }
  }'
```

### 请求参数说明

参数与新增 SET 完全一致，差异点：
- 接口路径不同：`apply_gray_cell`（LiteSet）vs `apply_cell`（SET）
- `set_name` 必须以 `gray-release-` 开头

### 二次确认示例

```
即将新增 LiteSet，请确认以下信息：

  LiteSet 名称：gray-release-tbd-avatar-ai-test（已自动补充 gray-release- 前缀）
  描述：Avatar测试链路
  关联 OWT：dianping.tbd（服务运维部）
  容灾加白：是
    加白时长：99999 天
    加白原因：不适用当前容灾判定-服务或链路自有容灾部署设计

确认创建？
```

### 返回与预检处理

与新增 SET 完全一致，参见「功能四：返回与预检处理」。成功后展示：
```
✅ LiteSet 创建申请已提交！
流程详情：https://avatar.mws.sankuai.com/v2/service/workflow/detail?flowId=<uuid>
```

---

## 功能六：新增业务分组

> ⚠️ **此操作为写操作**，执行前必须向用户二次确认所有参数。

### 业务分组命名规范

`groupTags` 格式固定为 `La:{scene}-{用户标识}`：

| 部分 | 规则 |
|------|------|
| 前缀 | 固定 `La:`，**自动拼接**，无需用户手动输入 |
| `{scene}` | 自动从用户选择的 scene 填入（见下方 scene 说明） |
| `{用户标识}` ⚠️ 强制 | 只允许**小写字母、数字、`-`**；长度 **1~30 个字符** |
| 全局唯一 | 后端有强校验，无需提前查重 |

完整示例：scene=`business`，用户标识=`avatar-ai-group` → `La:business-avatar-ai-group`

### 可选 scene 列表

| scene | 含义 |
|-------|------|
| `tenant` | 租户流量隔离 |
| `channel` | 渠道流量隔离 |
| `business` | 业务线链路隔离 |
| `region` | 地域流量隔离 |
| `burst` | 突增流量隔离 |
| `version` | 版本流量隔离 |

只能选其中**一项**。

### 操作流程

1. 询问用户：分组类型（`private` 限制分组 / `public` 公共分组）
2. 询问用户：
   - scene（从上方列表选择一项）
   - 业务分组标识（用户提供部分，拼接为 `La:{scene}-{标识}`）
   - 描述（`description`）
   - 申请原因（`reason`）——若用户已提供原因直接使用；若未提供，建议按四段格式引导填写（业务目的 / 核心场景 / 预期流量 / 其他补充），但不强求
3. 询问管理员（`admins`）：
   - **至少 2 位**，默认将当前申请人加入
   - 可由用户额外指定，输入 mis 账号
4. 若类型为 `private`：询问要绑定的服务列表（`appkeys`），可多个，格式如 `com.sankuai.xxx`
5. **本地校验** groupTags 标识部分（字符集 + 长度）
6. 汇总参数展示，**等待用户明确确认后**调用创建接口

### 创建接口

```bash
curl -s --max-time 60 -X POST "${AVATAR_BASE_URL}/api/v2/avatar/workflow/flow/create/grouptag_add" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "Content-Type: application/json" \
  -H "X-Client: agent-curl" \
  -d '{
    "input": {
      "type": "<private|public>",
      "admins": ["<mis1>", "<mis2>"],
      "description": "<描述>",
      "groupTags": "La:<scene>-<标识>",
      "scene": "<scene>",
      "reason": "业务目的：<xxx>\n核心场景：<xxx>\n预期流量：<xxx>\n其它：<xxx>",
      "appkeys": ["<appkey1>", "<appkey2>"]
    }
  }'
```

> `appkeys`：`private` 类型传服务列表；`public` 类型传 `null`。

### 请求参数说明

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `type` | string | ✅ | `private`（限制分组）/ `public`（公共分组） |
| `admins` | array | ✅ | 管理员 mis 列表，**至少 2 位**，默认含申请人自身 |
| `description` | string | ✅ | 分组描述 |
| `groupTags` | string | ✅ | 完整分组名，格式 `La:{scene}-{标识}` |
| `scene` | string | ✅ | 使用场景，从固定列表中选一项 |
| `reason` | string | ✅ | 申请原因；用户已提供则直接使用，未提供时建议按四段格式引导（业务目的/核心场景/预期流量/其他） |
| `appkeys` | array\|null | ✅ | `private` 时传绑定服务列表；`public` 时传 `null` |

### 二次确认示例（限制分组）

```
即将新增业务分组，请确认以下信息：

  类型：限制分组（private）
  分组名：La:business-avatar-ai-group
  场景：business（业务线链路隔离）
  描述：Avatar AI测试业务分组
  管理员：qiusiming、zhaozhifan02
  绑定服务：com.sankuai.avatar.develop
  申请原因：
    业务目的：申请的业务目的说明
    核心场景：核心使用场景说明
    预期流量：预期流量情况说明
    其它：其它需要补充的信息

确认创建？
```

### 返回与预检处理

与新增 SET 完全一致，参见「功能四：返回与预检处理」。成功后展示：
```
✅ 业务分组创建申请已提交！
流程详情：https://avatar.mws.sankuai.com/v2/service/workflow/detail?flowId=<uuid>
```

---

## 功能七：私有业务分组追加绑定服务

> ⚠️ **此操作为写操作**，执行前必须向用户二次确认所有参数。

仅适用于 `private`（限制分组）类型，支持在已有绑定服务的基础上**追加**新服务。

### 操作流程

1. 询问用户：目标业务分组名（`groupTags`，格式 `La:xxx`）
2. 询问用户：要追加绑定的服务列表（`appkeys`，可多个）
3. 询问用户：申请原因（`reason`，用户提供即可，无格式要求）
4. 汇总参数展示，**等待用户明确确认后**调用创建接口

### 创建接口

```bash
curl -s --max-time 60 -X POST "${AVATAR_BASE_URL}/api/v2/avatar/workflow/flow/create/grouptag_associate_appkey" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "Content-Type: application/json" \
  -H "X-Client: agent-curl" \
  -d '{
    "input": {
      "groupTags": "La:<xxx>",
      "appkeys": ["<appkey1>", "<appkey2>"],
      "reason": "<申请原因>"
    }
  }'
```

### 请求参数说明

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `groupTags` | string | ✅ | 目标业务分组名，格式 `La:xxx` |
| `appkeys` | array | ✅ | 要追加绑定的服务 appkey 列表，至少 1 个 |
| `reason` | string | ✅ | 申请原因 |

### 二次确认示例

```
即将为业务分组追加绑定服务，请确认以下信息：

  业务分组：La:avatar-develop
  追加服务：com.sankuai.ecs.abc
  申请原因：测试绑定

确认提交？
```

### 返回与预检处理

与新增 SET 完全一致，参见「功能四：返回与预检处理」。成功后展示：
```
✅ 业务分组绑定服务申请已提交！
流程详情：https://avatar.mws.sankuai.com/v2/service/workflow/detail?flowId=<uuid>
```

---

## 注意事项

- **名称全局唯一**：SET、LiteSet、业务分组的名称在平台内全局唯一，后端有强校验，无需提前查重
- **SET/LiteSet 查询为全局查询**，不绑定具体服务；业务分组查询也是全局的
- **命名校验在本地进行**，不通过直接提示用户修正，不发起创建请求
- **confirm 接口仅在预检返回 warning 且需要确认时调用**；预检直接通过时无需调用
- 新增操作均为写操作，**必须在用户明确确认后才能发起请求**
- 功能七仅适用于 `private` 类型业务分组，`public` 类型无需绑定服务
