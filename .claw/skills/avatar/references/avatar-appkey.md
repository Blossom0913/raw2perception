---
name: avatar-appkey
description: 查询 Avatar 平台的服务（Appkey）信息，包括：查询我的服务列表（支持按服务等级、SET化、容灾等级、关键字等多维度筛选）。通过 curl + SSO Token 直接调用 Avatar 接口，支持国内版和海外版。当用户提到：我的服务、查服务列表、查 Appkey、我有哪些服务、核心服务、非核心服务、SET化服务、容灾等级、服务负责人、服务主机数量等时激活。

metadata:
  skillhub.creator: "qiusiming"
  skillhub.version: "V2"

skill-dependencies:
  mtsso-skills-official:
    audience:
      - "c1e095b546"
---

# Avatar 服务（Appkey）查询

通过 curl 直接调用 Avatar REST 接口查询服务信息。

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



## 查询我的服务列表

```bash
curl -s --max-time 10 -X GET "${AVATAR_BASE_URL}/api/v2/avatar/appkey/mine" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl" \
  -G \
  --data-urlencode "page=1" \
  --data-urlencode "pageSize=20" \
  [--data-urlencode "query=<关键字>"] \
  [--data-urlencode "rank=<core|non-core>"] \
  [--data-urlencode "stateful=<true|false>"] \
  [--data-urlencode "cell=<set|liteset>"] \
  [--data-urlencode "buildingCapacity=<等级列表>"] \
  [--data-urlencode "paas=<true|false>"] \
  [--data-urlencode "sortBy=createAt"] \
  [--data-urlencode "sort=<asc|desc>"]
```

### 查询参数说明

| 参数 | 类型 | 必填 | 说明 | 可选值 |
|------|------|------|------|--------|
| `page` | int | 否 | 页码，默认 1 | - |
| `pageSize` | int | 否 | 每页条数，默认 20，建议不超过 50 | - |
| `query` | string | 否 | 按 Appkey 关键字模糊搜索 | 任意字符串 |
| `rank` | string | 否 | 服务等级筛选，不传则查所有 | `core`（核心服务）、`non-core`（非核心服务） |
| `stateful` | bool | 否 | 是否有状态服务 | `true`、`false` |
| `cell` | string | 否 | SET化类型筛选 | `set`（SET化）、`liteset`（LiteSET化） |
| `buildingCapacity` | string | 否 | 容灾等级过滤，多个用逗号分隔 | `0`、`1`、`2`、`3`、`3b`、`4`、`4b`、`5`、`5b`、`-1`（免达标） |
| `paas` | bool | 否 | 是否展示 PaaS 类服务，默认 false | `true`、`false` |
| `sortBy` | string | 否 | 排序字段，目前仅支持按上线时间排序 | `createAt` |
| `sort` | string | 否 | 排序方向 | `asc`（正序）、`desc`（倒序） |

### 示例：查询所有核心服务（第1页，每页20条）

```bash
curl -s --max-time 10 -X GET "${AVATAR_BASE_URL}/api/v2/avatar/appkey/mine" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl" \
  -G \
  --data-urlencode "page=1" \
  --data-urlencode "pageSize=20" \
  --data-urlencode "rank=core"
```

### 示例：按关键字搜索服务

```bash
curl -s --max-time 10 -X GET "${AVATAR_BASE_URL}/api/v2/avatar/appkey/mine" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl" \
  -G \
  --data-urlencode "page=1" \
  --data-urlencode "pageSize=20" \
  --data-urlencode "query=rocket"
```

### 示例：查询容灾等级为 4/4b/5/5b 的服务

```bash
curl -s --max-time 10 -X GET "${AVATAR_BASE_URL}/api/v2/avatar/appkey/mine" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl" \
  -G \
  --data-urlencode "page=1" \
  --data-urlencode "pageSize=20" \
  --data-urlencode "buildingCapacity=4,4b,5,5b"
```

---

## 返回结构说明

```json
{
  "code": 0,
  "message": "操作成功",
  "data": {
    "totalCount": 114,
    "page": 1,
    "totalPage": 23,
    "pageSize": 5,
    "items": [ ... ]
  }
}
```

### 服务条目（`items[]`）关键字段

| 字段 | 说明 |
|------|------|
| `appkey` | 服务唯一标识，如 `com.sankuai.xxx.yyy` |
| `name` | 服务中文名（可能为空） |
| `comment` | 服务描述 |
| `rank` | 服务等级：`核心服务` / `非核心服务` |
| `hostCount` | 总主机数量（含非生产） |
| `prodHostCount` | 生产环境主机数量 |
| `buildingCapacity` | 容灾等级：`0`~`5b`，`-1` 表示免达标 |
| `isCapacityStandard` | 是否达到容灾标准 |
| `stateful` | 是否有状态服务 |
| `isSet` | 是否 SET 化 |
| `isLiteset` | 是否 LiteSET 化 |
| `cellName` | SET/LiteSET 单元名（逗号分隔） |
| `utilization` | 资源利用率，如 `35.9%` |
| `serviceType` | 服务语言类型，如 `Code: Java` |
| `orgName` | 所属组织架构（BU/部门/组） |
| `applicationName` | 所属平台系统（如 OPS、OCTO） |
| `admin` | 服务 Owner（`loginName`、`name`） |
| `rdAdmin[]` | RD 负责人列表 |
| `opAdmin[]` | OP 负责人列表 |
| `epAdmin[]` | EP（测试）负责人列表 |
| `createAt` | 服务创建时间 |
| `top` | 是否置顶 |

---

## 分页处理

- 默认 `pageSize=20`，用户未特别说明时不超过 20 条
- 如果 `totalCount` 较大，告知用户总数，并询问是否需要翻页或缩小筛选条件
- 如果用户要查全部，可适当增大 `pageSize`（建议不超过 50）

---

## 展示格式建议

向用户展示服务列表时，推荐使用表格或列表格式，核心字段优先展示：

```
共 {totalCount} 个服务，当前显示第 {page}/{totalPage} 页：

1. com.sankuai.xxx.yyy — 主机实例管理系统
   等级：核心服务 | 容灾：5 ✅ | 主机：88台（生产87台）
   SET化：否 | 利用率：35.9% | 语言：Java
   Owner：赵志凡 | 组织：服务运维/运维平台

2. ...
```

## 操作流程

1. 获取用户 Token
2. 根据用户意图构建查询参数（筛选条件、分页）
3. 调用接口，解析返回
4. 以清晰格式展示服务列表，包含总数和分页信息
5. 如结果较多，引导用户使用筛选条件缩小范围

---

## 接口二：查询全量服务列表（全公司所有服务）

与「查询我的服务」不同，此接口可查询**全公司所有服务**（约 20 万个），适用于查询任意服务的信息，不限于自己负责的服务。

```bash
curl -s --max-time 10 -X GET "${AVATAR_BASE_URL}/api/v2/avatar/appkey" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl" \
  -G \
  --data-urlencode "page=1" \
  --data-urlencode "pageSize=20" \
  [--data-urlencode "query=<关键字>"] \
  [--data-urlencode "rank=<core|non-core>"] \
  [--data-urlencode "stateful=<true|false>"] \
  [--data-urlencode "cell=<set|liteset>"] \
  [--data-urlencode "cellName=<SET单元名>"] \
  [--data-urlencode "buildingCapacity=<等级>"] \
  [--data-urlencode "paas=<true|false>"] \
  [--data-urlencode "existHost=<true|false>"] \
  [--data-urlencode "orgId=<组织ID>"] \
  [--data-urlencode "grouptags=<标签>"] \
  [--data-urlencode "application=<应用名>"] \
  [--data-urlencode "sortBy=createAt"] \
  [--data-urlencode "sort=<asc|desc>"]
```

### 查询参数说明

与「我的服务」接口参数基本一致，额外支持以下参数：

| 参数 | 类型 | 必填 | 说明 | 示例 |
|------|------|------|------|------|
| `existHost` | bool | 否 | 是否只查有机器的服务 | `true`（只看有机器的）、`false`（默认，查全部） |
| `orgId` | string | 否 | 按组织 ID 筛选，多个用逗号分隔 | `88888,100046,1573` |
| `cellName` | string | 否 | SET 单元名称筛选 | - |
| `grouptags` | string | 否 | 分组标签筛选 | `运维工具` |
| `application` | string | 否 | 按应用名筛选 | `Avatar`、`OCTO` |

其余参数（`query`、`rank`、`stateful`、`cell`、`buildingCapacity`、`paas`、`page`、`pageSize`、`sortBy`、`sort`）含义与「我的服务」接口相同。

### 与「我的服务」接口的区别

| 对比项 | 我的服务（`/mine`） | 全量服务（`/appkey`） |
|--------|---------------------|----------------------|
| 数据范围 | 仅自己负责/关注的服务 | 全公司所有服务（~20万） |
| 额外筛选参数 | 无 | `existHost`、`orgId`、`grouptags`、`application`、`cellName` |
| 适用场景 | 日常管理自己的服务 | 查询任意服务、跨团队服务信息查询 |

### 返回结构

与「我的服务」接口完全相同，参见上方「服务条目关键字段」。

> ⚠️ **注意**：全量接口数据量巨大（约 20 万条），**必须配合 `query` 或其他筛选参数使用**，禁止无条件全量遍历。建议 `pageSize` 不超过 20。

---

## 接口三：模糊查询 Appkey（通过主机名/IP/Appkey关键字）

通过主机 IP、主机名或 Appkey 部分字段反查关联的服务列表。

```bash
curl -s --max-time 10 -X GET "${AVATAR_BASE_URL}/api/v2/avatar/appkey/query" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl" \
  -G \
  --data-urlencode "query=<主机IP/主机名/Appkey关键字>"
```

### 参数说明

| 参数 | 位置 | 必填 | 说明 | 示例 |
|------|------|------|------|------|
| `query` | query | ✅ | 主机 IP、主机名或 Appkey 的部分字段 | `<内网IP地址>`、`avatar-web`、`set-hldy` |

### 返回结构

```json
{
  "code": 0,
  "message": "操作成功",
  "data": [
    {
      "appkey": "com.sankuai.avatar.workflow.server",
      "resourceType": "HOST",
      "env": "prod"
    }
  ]
}
```

### 返回字段说明

| 字段 | 说明 | 可能值 |
|------|------|--------|
| `appkey` | 匹配到的服务唯一标识 | `com.sankuai.xxx.yyy` |
| `resourceType` | 匹配来源类型 | `HOST`（通过主机匹配）、`APPKEY`（通过服务名匹配） |
| `env` | 该主机/服务所在环境 | `prod`、`staging`、`test` |

### 使用场景

- 用户提供一个 IP，想知道这台机器属于哪个服务 → 直接用此接口反查
- 用户只记得部分主机名或 Appkey 片段，想找到完整的 Appkey
- 查到 Appkey 后，可继续调用服务详情接口或主机列表接口获取更多信息

### 展示格式建议

```
IP <内网IP地址> 属于以下服务：
  • com.sankuai.avatar.workflow.server（生产环境，通过主机匹配）
```

---

## 接口四：查询单个服务详情

> 查到 Appkey 后（无论来自服务列表还是模糊查询），可用此接口获取完整元信息。

```bash
curl -s --max-time 10 -X GET "${AVATAR_BASE_URL}/api/v2/avatar/appkey/{appkey}/detail" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl"
```

### 参数说明

| 参数 | 位置 | 必填 | 说明 |
|------|------|------|------|
| `appkey` | path | ✅ | 服务唯一标识，替换 URL 中的 `{appkey}` |

### 返回字段说明

| 字段 | 说明 | 示例 |
|------|------|------|
| `appkey` | 服务唯一标识 | `com.sankuai.avatar.web` |
| `key` | 服务全路径 key | `dianping.tbd.change.avatar-web` |
| `name` | 服务名称（可能为空） | `阿凡达 web 服务` |
| `comment` | 服务描述 | `avatar使用的java服务...` |
| `soaapp` / `soamod` / `soasrv` | SOA 路径三段 | `avatar` / `` / `web` |
| `hostCount` | 全部机器数（含非生产） | `16` |
| `rank` | 服务等级 | `核心服务`、`非核心服务` |
| `serviceType` | 服务类型 | `Code: Java` |
| `serviceCnType` | 服务中文类型 | `后端服务` |
| `containerType` | 容器类型 | `mt-oracle-jdk8` |
| `stateful` | 是否有状态 | `false` |
| `isSet` / `isLiteset` | 是否 SET 化 / LiteSet | `false` / `false` |
| `riskLevel` | 数据风险等级 | `C4`、`C3`、`C2` |
| `tags` | 服务标签 | `["运维工具"]` |
| `categories` | 服务分类 | `["运营端"]` |
| `frameworks` | 使用框架 | `[]` |
| `gitRepository` | Git 仓库地址 | `ssh://git@git.dianpingoa.com/...` |
| `createAt` | 创建时间 | `2019-12-09 20:48:39` |
| `applicationId` / `applicationName` / `applicationChName` | 所属应用 | `5386` / `Avatar` / `阿凡达服务运维平台` |
| `billingUnitId` / `billingUnitName` | 结算单元 | `31` / `物理机` |
| `tree.owt` | 事业部 | `{key: "dianping.tbd", name: "服务运维部"}` |
| `tree.pdl` | 产品线 | `{key: "dianping.tbd.change", name: "变更管理工具"}` |
| `tree.bg` | 大部门 | `服务运维部` |
| `team.orgName` | 所属团队组织路径 | `核心本地商业/.../运维平台` |
| `admin` | 主 Owner（单人） | `{loginName, name, orgName, avatarUrl}` |
| `rdAdmin` | 研发负责人列表 | `[{loginName, name, orgName, ...}]` |
| `epAdmin` | 测试负责人列表 | 同上 |
| `opAdmin` | 运维负责人列表 | 同上 |
| `compatibleIpv6` | 是否兼容 IPv6 | `true` |
| `isBoughtExternal` | 是否外购 | `FALSE` |
| `tenant` | 租户 | 可能为空 |
| `frontendType` | 前端类型 | 可能为空 |

### 展示格式建议

```
服务详情：com.sankuai.avatar.web
  名称：avatar使用的java服务，目前提供阿凡达web接口使用
  等级：核心服务 | 类型：后端服务（Java）| 容器：mt-oracle-jdk8
  机器数：16台 | 有状态：否 | SET化：否
  风险等级：C4 | IPv6兼容：✅
  Git：ssh://git@git.dianpingoa.com/dpop-app/avatar.git

  所属：服务运维部 > 变更管理工具
  团队：核心本地商业/基础研发平台/.../运维平台
  创建时间：2019-12-09

  Owner：赵志凡 (zhaozhifan02)
  研发负责人：赵志凡、裘思明、曹阳、王俊峰、李政霖...（共10人）
  运维负责人：万千强、李政霖、裘思明、赵志凡
  测试负责人：刘晓、秦伟、裘思明...（共7人）
```

## 接口五：查询服务推荐配置

根据 Appkey 和环境查询服务的推荐资源配置（CPU、内存、磁盘、套餐等）。

```bash
curl -s --max-time 10 -X GET "${AVATAR_BASE_URL}/api/v2/ecs/flow/appkey/specification" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl" \
  -G \
  --data-urlencode "appkey=<服务标识>" \
  --data-urlencode "env=<环境>"
```

### 参数说明

| 参数 | 位置 | 必填 | 说明 | 示例 |
|------|------|------|------|------|
| `appkey` | query | ✅ | 服务唯一标识 | `com.sankuai.ecs.abc` |
| `env` | query | ✅ | 环境标识 | `prod`、`staging`、`test` |

### 返回结构

```json
{
  "code": 0,
  "message": "操作成功",
  "data": {
    "appkey": "com.sankuai.ecs.abc",
    "env": "prod",
    "cpu": 2,
    "mem": 4,
    "disk": 60,
    "type": "mixed",
    "hulkResourceType": 6,
    "hulkResourceTypeName": "通用型容器",
    "os": "centos7",
    "region": "beijing,cnhk",
    "text": "本服务推荐配置（适用于混布）：CPU: 2核 内存: 4G 磁盘: 60G 机器套餐: 通用型容器 <a href=\"https://km.sankuai.com/collabpage/295800840\" target=\"__blank\" class=\"href-link\">推荐逻辑</a>"
  }
}
```

### 返回字段说明

| 字段 | 说明 | 示例 |
|------|------|------|
| `appkey` | 服务唯一标识 | `com.sankuai.ecs.abc` |
| `env` | 环境标识 | `prod` |
| `cpu` | 推荐 CPU 核数 | `2` |
| `mem` | 推荐内存大小（GB） | `4` |
| `disk` | 推荐磁盘大小（GB） | `60` |
| `type` | 部署类型 | `mixed`（混布）、`dedicated`（独占） |
| `hulkResourceType` | Hulk 资源套餐类型 ID | `6` |
| `hulkResourceTypeName` | Hulk 资源套餐类型名称 | `通用型容器` |
| `os` | 推荐操作系统 | `centos7` |
| `region` | 推荐部署地域（逗号分隔） | `beijing,cnhk` |
| `text` | 推荐配置说明文本（HTML 格式） | 包含配置详情和推荐逻辑链接 |

### 使用场景

- 用户想知道某个服务应该用什么配置的机器
- 创建云主机时，根据 Appkey 自动填充推荐配置
- 服务扩容时，参考推荐的资源配置

### 示例：查询生产环境服务推荐配置

```bash
curl -s --max-time 10 -X GET "${AVATAR_BASE_URL}/api/v2/ecs/flow/appkey/specification" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl" \
  -G \
  --data-urlencode "appkey=com.sankuai.ecs.abc" \
  --data-urlencode "env=prod"
```

### 展示格式建议

```
服务 com.sankuai.ecs.abc（prod 环境）推荐配置：
  CPU: 2核
  内存: 4G
  磁盘: 60G
  套餐: 通用型容器
  系统: centos7
  地域: beijing, cnhk

  💡 本服务推荐配置（适用于混布）：CPU: 2核 内存: 4G 磁盘: 60G 机器套餐: 通用型容器
```


### 使用建议

- 用于查询某个具体服务的完整元信息，包括负责人、组织归属、Git 仓库、风险等级等
- 与服务列表接口配合使用：先用列表接口找到 appkey，再用详情接口查完整信息
- 负责人列表（rdAdmin/epAdmin/opAdmin）可能较长，展示时可适当折叠，只显示前几位
