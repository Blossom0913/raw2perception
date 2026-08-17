---
name: avatar-application
description: 查询 Avatar 平台的应用（Application）信息，支持：查询我的应用列表、查询全部应用列表（支持按应用负责人/成员筛选）、查询指定应用下的服务（Appkey）列表。均支持关键字模糊查询和分页。当用户提到：我的应用、全部应用、应用列表、查应用、应用下的服务、应用管理、应用成员、应用负责人、application 时激活。

metadata:
  skillhub.creator: "qiusiming"
  skillhub.version: "V1"

skill-dependencies:
  mtsso-skills-official:
    audience:
      - "c1e095b546"
---

# Avatar 应用（Application）查询

通过 curl 直接调用 Avatar REST 接口查询应用及其下服务信息。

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

**回复时提示用户：** 每次回复查询结果时，在结尾附加：

> 💡 默认查询的是国内 Avatar 数据。如需查询海外版，请在提问时加上"海外"、"境外"、"Keeta"或"Keetapp"等关键字。

---

## SSO 认证

Token 获取方式请参考 [mtsso-skills-official](../mtsso-skills-official/SKILL.md)。

同一会话内 token 可复用，无需每步重新获取。

**请求头**（所有接口统一）：
```
Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}
X-Client: agent-curl
```

同一会话内 token 可复用，无需每步重新获取。

---

## 接口一：查询我的应用列表

查询当前登录用户所属/负责的应用列表，支持关键字模糊查询和分页。

```bash
curl -s --max-time 10 -X GET "${AVATAR_BASE_URL}/api/v2/avatar/application" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl" \
  -G \
  --data-urlencode "type=mine" \
  --data-urlencode "page=1" \
  --data-urlencode "pageSize=10" \
  [--data-urlencode "query=<关键字>"]
```

### 查询参数说明

| 参数 | 类型 | 必填 | 说明 | 示例 |
|------|------|------|------|------|
| `type` | string | ✅ | 固定值 `mine`，表示查询我的应用 | `mine` |
| `page` | int | 否 | 页码，默认 1 | `1` |
| `pageSize` | int | 否 | 每页条数，默认 10 | `10` |
| `query` | string | 否 | 应用名称关键字模糊搜索 | `avatar`、`octo` |

### 示例：查询我的应用（含关键字过滤）

```bash
curl -s --max-time 10 -X GET "${AVATAR_BASE_URL}/api/v2/avatar/application" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl" \
  -G \
  --data-urlencode "type=mine" \
  --data-urlencode "page=1" \
  --data-urlencode "pageSize=10" \
  --data-urlencode "query=avatar"
```

---

## 接口二：查询全部应用列表

查询公司全量应用列表，支持关键字模糊查询、按应用负责人/成员筛选、分页。

```bash
curl -s --max-time 10 -X GET "${AVATAR_BASE_URL}/api/v2/avatar/application" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl" \
  -G \
  --data-urlencode "page=1" \
  --data-urlencode "pageSize=10" \
  [--data-urlencode "query=<关键字>"] \
  [--data-urlencode "admin=<负责人loginName>"] \
  [--data-urlencode "member=<成员loginName>"]
```

### 查询参数说明

| 参数 | 类型 | 必填 | 说明 | 示例 |
|------|------|------|------|------|
| `page` | int | 否 | 页码，默认 1 | `1` |
| `pageSize` | int | 否 | 每页条数，默认 10 | `10` |
| `query` | string | 否 | 应用名称关键字模糊搜索 | `avatar`、`octo` |
| `admin` | string | 否 | 按应用负责人 loginName 筛选 | `zhaozhifan02` |
| `member` | string | 否 | 按应用成员 loginName 筛选 | `qiusiming` |

> ⚠️ **注意**：全量接口数据量较大，建议配合 `query`、`admin` 或 `member` 参数缩小范围。

### 与「我的应用」的区别

| 对比项 | 我的应用 | 全部应用 |
|--------|----------|----------|
| 请求参数 | 需传 `type=mine` | 不传 `type` 参数 |
| 数据范围 | 仅自己所属/负责的应用 | 全公司所有应用 |
| 额外筛选 | 无 | `admin`（负责人）、`member`（成员） |

### 示例：按负责人查询全部应用

```bash
curl -s --max-time 10 -X GET "${AVATAR_BASE_URL}/api/v2/avatar/application" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl" \
  -G \
  --data-urlencode "page=1" \
  --data-urlencode "pageSize=10" \
  --data-urlencode "admin=zhaozhifan02"
```

---

## 接口三：查询应用下的服务（Appkey）列表

查询指定应用下的所有服务，支持多维度筛选和分页。URL 中的 `{app}` 为应用名称（英文标识，如 `Avatar`、`OCTO`）。

```bash
curl -s --max-time 10 -X GET "${AVATAR_BASE_URL}/api/v2/avatar/application/{app}/appkeys" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl" \
  -G \
  --data-urlencode "app={app}" \
  --data-urlencode "page=1" \
  --data-urlencode "pageSize=10" \
  [--data-urlencode "query=<关键字>"] \
  [--data-urlencode "rank=<core|non-core>"] \
  [--data-urlencode "stateful=<true|false>"] \
  [--data-urlencode "cell=<set|liteset>"] \
  [--data-urlencode "buildingCapacity=<等级>"] \
  [--data-urlencode "sortBy=<字段>"] \
  [--data-urlencode "sort=<asc|desc>"]
```

### 查询参数说明

| 参数 | 类型 | 必填 | 说明 | 示例 |
|------|------|------|------|------|
| `app` | string | ✅ | 应用名称（英文），同时填在 URL path 和 query 中 | `Avatar`、`OCTO` |
| `page` | int | 否 | 页码，默认 1 | `1` |
| `pageSize` | int | 否 | 每页条数，默认 10 | `10` |
| `query` | string | 否 | Appkey 关键字模糊搜索 | `web`、`server` |
| `rank` | string | 否 | 服务等级筛选 | `core`（核心服务）、`non-core`（非核心服务） |
| `stateful` | bool | 否 | 是否有状态服务 | `true`、`false` |
| `cell` | string | 否 | SET 化类型筛选 | `set`、`liteset` |
| `buildingCapacity` | string | 否 | 容灾等级过滤，多个用逗号分隔 | `4,4b,5,5b` |
| `sortBy` | string | 否 | 排序字段 | `createAt` |
| `sort` | string | 否 | 排序方向 | `asc`、`desc` |

> **注意**：URL 路径中的 `{app}` 和 query 参数中的 `app` 需保持一致。

### 示例：查询 Avatar 应用下的核心服务

```bash
curl -s --max-time 10 -X GET "${AVATAR_BASE_URL}/api/v2/avatar/application/Avatar/appkeys" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl" \
  -G \
  --data-urlencode "app=Avatar" \
  --data-urlencode "page=1" \
  --data-urlencode "pageSize=10" \
  --data-urlencode "rank=core"
```

---

## 返回结构说明

三个接口的返回结构一致：

```json
{
  "code": 0,
  "message": "操作成功",
  "data": {
    "totalCount": 50,
    "page": 1,
    "totalPage": 5,
    "pageSize": 10,
    "items": [ ... ]
  }
}
```

### 应用条目（接口一/二，`items[]`）关键字段

| 字段 | 说明 |
|------|------|
| `id` | 应用唯一 ID |
| `name` | 应用英文名称（如 `Avatar`） |
| `chName` | 应用中文名称（如 `阿凡达服务运维平台`） |
| `description` | 应用描述 |
| `admin` | 应用负责人（loginName、name） |
| `members` | 应用成员列表 |
| `appkeyCount` | 应用下的服务数量 |

### 服务条目（接口三，`items[]`）关键字段

| 字段 | 说明 |
|------|------|
| `appkey` | 服务唯一标识，如 `com.sankuai.avatar.web` |
| `name` | 服务中文名 |
| `rank` | 服务等级：`核心服务` / `非核心服务` |
| `hostCount` | 总主机数量 |
| `prodHostCount` | 生产环境主机数量 |
| `buildingCapacity` | 容灾等级 |
| `stateful` | 是否有状态服务 |
| `isSet` / `isLiteset` | 是否 SET 化 / LiteSET 化 |
| `admin` | 服务 Owner |

---

## 分页处理

- 默认 `pageSize=10`，用户未特别说明时使用默认值
- 如果 `totalCount` 较大，告知用户总数，并询问是否翻页或缩小筛选条件
- 建议 `pageSize` 不超过 50

---

## 展示格式建议

### 应用列表

```
共 {totalCount} 个应用，当前第 {page}/{totalPage} 页：

1. Avatar（阿凡达服务运维平台）
   负责人：赵志凡 | 服务数：25
   描述：美团内网一站式技术资源管理运维平台

2. ...
```

### 应用下服务列表

```
应用「Avatar」下共 {totalCount} 个服务，当前第 {page}/{totalPage} 页：

1. com.sankuai.avatar.web — avatar web 服务
   等级：核心服务 | 容灾：5 ✅ | 主机：16台（生产15台）
   Owner：赵志凡

2. ...
```

---

## 操作流程

1. 获取用户 Token
2. 判断用户意图：
   - 「我的应用」→ 接口一（带 `type=mine`）
   - 「全部应用」/「查某个应用」→ 接口二（可带 `admin`/`member` 筛选）
   - 「应用下的服务」→ 接口三（需先确定应用名称）
3. 构建查询参数（筛选条件、分页）
4. 调用接口，解析返回
5. 以清晰格式展示结果，包含总数和分页信息