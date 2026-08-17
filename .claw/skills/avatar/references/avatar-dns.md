---
name: avatar-dns
description: Avatar 平台域名与 DNS 查询子 Skill。支持：模糊搜索域名列表、查询单个域名详情（描述/用途/环境/内外网/负责人/团队等）、查询域名 DNS 解析记录、按解析值反查域名、查询公司管理的二级域信息（主体/注册商/备案/注册与失效日期等）。当用户提到：查域名、域名列表、域名详情、DNS解析、解析记录、反查域名、按IP查域名、域信息、二级域、备案信息、注册商、域名负责人、域名到期等时激活。

metadata:
  skillhub.creator: ""
  skillhub.version: "V2"

skill-dependencies:
  mtsso-skills-official:
    audience:
      - "c1e095b546"   # Avatar 接口（Cookie 鉴权）
---

# Avatar 域名与 DNS 查询

通过 curl 直接调用 Avatar REST 接口完成域名与 DNS 相关查询。

> **鉴权说明**：本 Skill 依赖 `mtsso-skills-official` 进行 SSO 鉴权。Token 获取方式请参考 [mtsso-skills-official](../mtsso-skills-official/SKILL.md)。

---

## 环境与域名

**本 Skill 所有接口固定使用国内版 Avatar：**

```
AVATAR_BASE_URL="https://avatar.vip.sankuai.com"
```

> ⚠️ 域名与 DNS 管理**仅在国内 Avatar 平台管理**，海外环境（Keeta/境外）的域名也统一在国内 Avatar 管理，不存在海外版对应接口。无论用户询问的是国内还是海外域名，均调用国内版接口，**不得切换为海外版域名**。

---



## 功能一：查询域名列表（模糊搜索）

```bash
curl -s --max-time 10 -X GET "${AVATAR_BASE_URL}/api/v2/avatar/domainEntry/entries" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl" \
  -G \
  --data-urlencode "page=1" \
  --data-urlencode "pageSize=20" \
  --data-urlencode "search={keyword}" \
  --data-urlencode "scope={all|mine}" \
  --data-urlencode "kind={nginx,mgw,...}" \
  --data-urlencode "net={internal|external}" \
  --data-urlencode "env={prod|test}"
```

### 参数说明

| 参数 | 必填 | 说明 | 可选值 |
|------|------|------|--------|
| `page` | 否 | 页码，默认 1 | — |
| `pageSize` | 否 | 每页条数，默认 20，建议不超过 50 | — |
| `search` | 否 | 域名模糊搜索关键字 | 任意字符串 |
| `scope` | 否 | 搜索范围 | `all`（全公司，默认）/ `mine`（仅我负责的） |
| `kind` | 否 | 按接入层过滤，**支持多选，逗号分隔** | `nginx`、`mgw`、`direct`、`cdn`、`other` |
| `net` | 否 | 按内外网过滤，单选 | `internal`（内网）/ `external`（外网） |
| `env` | 否 | 按环境过滤，单选 | `prod`（生产）/ `test`（测试） |

### 返回字段说明（`items[]` 每项）

| 字段 | 说明 | 示例 |
|------|------|------|
| `id` | 域名 ID | `352` |
| `fullname` | 完整域名 | `domain.sankuai.com` |
| `description` | 描述 | `域名管理系统` |
| `owner` | 主负责人（mis/name/org） | — |
| `opAdmin[]` | 运维负责人列表 | — |
| `kind` | 域名类型 | `nginx`、`other` 等 |
| `rank` | 重要性 | `core`（核心）/ `normal`（普通） |
| `env` | 所属环境 | `prod`、`test`、`staging` |
| `net` | 内外网 | `internal`（内网）/ `external`（外网） |
| `usage` | 用途 | `业务专用`、`test_wildcard`、`service` 等 |
| `standard` | 是否标准域名 | `true` / `false` |
| `authed` | 是否已授权 | `true` / `false` |
| `label` | 标签（逗号分隔） | `基础服务,数据端` |
| `orgPath` | 所属团队路径 | `公司/美团/.../运维平台` |
| `recordCount` | 关联解析记录数 | `1` |
| `mtime` | 最后修改时间 | `2020-04-08 01:04:38` |

### 展示格式建议

```
共找到 {totalCount} 个域名（第 {page}/{totalPage} 页）：

  domain.sankuai.com
    描述：域名管理系统 | 环境：prod | 内外网：内网 | 类型：核心
    用途：业务专用 | 解析记录数：1
    负责人：刘子瑜 | 运维：王俊峰、李洁...
    团队：公司/.../运维平台
```

---

## 功能二：查询单个域名详情

```bash
curl -s --max-time 10 -X GET "${AVATAR_BASE_URL}/api/v2/avatar/domainEntry/detail/{fullname}" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl"
```

| 参数 | 位置 | 必填 | 说明 |
|------|------|------|------|
| `fullname` | path | ✅ | 完整域名，替换 URL 中的 `{fullname}`，如 `domain.sankuai.com` |

返回字段与列表接口一致，额外包含 `orgId`（所属组织 ID）。

### 展示格式建议

```
域名详情：domain.sankuai.com
  描述：域名管理系统
  环境：prod | 内外网：内网 | 类型：nginx | 重要性：核心
  用途：业务专用 | 标准域名：是 | 已授权：是
  标签：基础服务, 数据端
  解析记录数：1 | 最后修改：2020-04-08

  负责人：刘子瑜 (liuziyu11)
    团队：公司/美团/.../运维平台
  运维负责人：王俊峰、李洁、万千强、宋鹏玉、汪一平
```

---

## 功能三：查询域名的 DNS 解析记录

用于查询**某个已知域名**下关联的所有 DNS 解析记录。

```bash
curl -s --max-time 10 -X GET "${AVATAR_BASE_URL}/api/v2/avatar/dns/records/{fullname}" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl" \
  -G \
  --data-urlencode "page=1" \
  --data-urlencode "pageSize=20"
```

| 参数 | 位置 | 必填 | 说明 |
|------|------|------|------|
| `fullname` | path | ✅ | 完整域名，如 `domain.sankuai.com` |
| `page` | query | 否 | 页码，默认 1 |
| `pageSize` | query | 否 | 每页条数，默认 20 |

### 返回字段说明（`items[]` 每项）

| 字段 | 说明 | 示例 |
|------|------|------|
| `id` | 解析记录 ID | `21268` |
| `fullname` | 完整域名 | `domain.sankuai.com` |
| `domain` | 所属二级域 | `sankuai.com` |
| `name` | 子域名前缀 | `domain` |
| `type` | 解析类型 | `A`、`CNAME`、`AAAA`、`TXT`、`MX`、`NS`、`SRV` |
| `line` | 解析线路 | `default` |
| `value` | 解析值（IP 或目标域名） | `inf-sre.vip.sankuai.com.` |
| `ttl` | TTL（秒） | `180` |
| `enable` | 是否启用 | `true` / `false` |
| `net` | 内外网 | `internal` / `external` |
| `idc` | 关联机房（可为空） | `txsh` |
| `weight` | 权重 | `"0"` |
| `is_anycast` | 是否 Anycast | `false` |

返回中还包含 `filters` 字段，列出可用的筛选项（解析线路、启用状态、内外网、解析类型），供展示参考。

### 展示格式建议

```
domain.sankuai.com 的 DNS 解析记录（共 {totalCount} 条）：

  类型    解析值                      TTL   状态   内外网
  CNAME   inf-sre.vip.sankuai.com.   180s  启用   内网
```

---

## 功能四：全局搜索 DNS 解析记录（含按解析值反查）

支持两种用法：
- **按域名关键字搜索**：通过 `search` 参数模糊匹配域名
- **按解析值反查域名**：通过 `searchValue` 参数模糊/精确匹配解析目标值（IP、CNAME 目标等）

两者可单独使用，也可组合使用。

```bash
curl -s --max-time 10 -X GET "${AVATAR_BASE_URL}/api/v2/avatar/dns/records" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl" \
  -G \
  --data-urlencode "page=1" \
  --data-urlencode "pageSize=20" \
  [--data-urlencode "search={domain_keyword}"] \
  [--data-urlencode "searchValue={resolve_value}"] \
  [--data-urlencode "exact=false"]
```

### 参数说明

| 参数 | 必填 | 说明 | 示例 |
|------|------|------|------|
| `page` | 否 | 页码，默认 1 | — |
| `pageSize` | 否 | 每页条数，默认 20 | — |
| `search` | 否 | 对域名本身的模糊搜索关键字 | `avatar` |
| `searchValue` | 否 | 对解析值的搜索（IP、CNAME 目标等） | `inf-sre.vip.sankuai.com` |
| `exact` | 否 | 是否精确匹配 `searchValue`，默认 `false`（模糊） | `true` / `false` |

> - `search` 和 `searchValue` 均为可选，但至少提供一个才有意义
> - 数据量庞大（全公司），**必须配合关键字使用**，禁止无条件全量翻页

### 返回字段

与功能三（单域名解析记录查询）的 `items[]` 字段完全一致。

### 典型场景

**场景一：查某关键字相关的所有解析记录**
```bash
--data-urlencode "search=avatar"
```

**场景二：反查哪些域名解析到某个 VIP/IP**
```bash
--data-urlencode "searchValue=inf-sre.vip.sankuai.com"
--data-urlencode "exact=false"
```

**场景三：精确反查某个 IP 对应的所有域名**
```bash
--data-urlencode "searchValue=<内网IP地址>"
--data-urlencode "exact=true"
```

### 展示格式建议

```
共找到 {totalCount} 条解析记录（第 {page}/{totalPage} 页）：

  域名                      类型    解析值                       TTL   状态   内外网
  avatar.sankuai.com        CNAME   inf.vip.sankuai.com.        180s  启用   内网
  *.avatar.mobike.io        CNAME   avatar.mobike.io.           600s  禁用   内网
  avatar.mobike.io          A       <内网IP地址>                  600s  禁用   内网
```

---

## 功能五：查询二级域信息

查询公司管理的二级域（如 `sankuai.com`、`meituan.com`）的注册主体、注册商、备案、有效期等信息。

```bash
curl -s --max-time 10 -X GET "${AVATAR_BASE_URL}/api/v2/avatar/base/domain/info/list" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl" \
  -G \
  --data-urlencode "page=1" \
  --data-urlencode "pageSize=20" \
  [--data-urlencode "keyword={keyword}"] \
  [--data-urlencode "state={state}"] \
  [--data-urlencode "needDns={true|false}"]
```

### 参数说明

| 参数 | 必填 | 说明 | 可选值 |
|------|------|------|--------|
| `page` | 否 | 页码，默认 1 | — |
| `pageSize` | 否 | 每页条数，默认 20 | — |
| `keyword` | 否 | 域名模糊搜索关键字 | 任意字符串 |
| `state` | 否 | 状态筛选 | `ENABLED`（启用中）/ `EXPIRED`（已过期）/ `FILING`（待备案）/ `INTEGRATING`（待接入） |
| `needDns` | 否 | 是否已接入解析 | `true` / `false` |

### 返回字段说明（`items[]` 每项）

| 字段 | 说明 | 示例 |
|------|------|------|
| `id` | 域 ID | `155` |
| `domain` | 二级域名 | `sankuai.com` |
| `company` | 注册主体（英文） | `Beijing Sankuai Technology Co.,Ltd` |
| `registerCompany` | 注册人/公司 | 同上 |
| `provider` | 内部管理责任方 | `Sankuaiadmin` |
| `register` | 注册商 | `MarkMonitor Inc.` |
| `rtime` | 注册日期 | `2009-12-04` |
| `etime` | 失效日期 | `2026-12-04` |
| `needIcp` | 是否需要 ICP 备案 | `true` / `false` |
| `icpId` | ICP 备案号 | `蜀ICP备2024050226号-3` |
| `icpName` | 备案名称 | `成都三快科技有限公司` |
| `icpCompany` | 备案主体 | `成都三快科技有限公司` |
| `state` | 状态码 | `ENABLED` |
| `stateDesc` | 状态描述 | `启用中` |
| `recordCount` | 关联解析记录数 | `2` |
| `domainManager` | 负责人 mis | `zhangnan78` |
| `domainManagerList[]` | 负责人详细列表（mis/name/org） | — |
| `needDns` | 是否已接入 DNS 解析 | `true` / `false` |
| `orgPath` | 所属团队路径（`-` 分隔） | `公司-美团-...-运维平台` |
| `dnsSystem` | DNS 系统 | `dnspod`、`""` |
| `description` | 域名用途说明 | — |
| `useInChina` | 是否在中国大陆使用 | `true` / `false` |
| `price` | 域名价格（`-1` 表示未知） | `-1` |

> `etime` 为失效日期，查询结果中如有即将到期（如 90 天内）的域名，可主动提示用户注意续费。

### 展示格式建议

```
共找到 {totalCount} 个二级域（第 {page}/{totalPage} 页）：

  sankuai.com
    注册主体：Beijing Sankuai Technology Co.,Ltd
    注册商：MarkMonitor Inc.
    注册日期：2009-12-04 | 失效日期：2026-12-04
    ICP 备案：无 | 在中国大陆使用：否
    DNS 系统：— | 解析记录数：0 | 状态：启用中
    负责人：张楠 (zhangnan78)
    团队：公司/美团/.../到店SRE

  cdsankuai.com
    注册主体：成都三快科技有限公司
    注册商：MarkMonitor Inc.
    注册日期：2024-05-28 | 失效日期：2026-05-28 ⚠️（即将到期）
    ICP 备案：蜀ICP备2024050226号-3（成都三快科技有限公司）
    DNS 系统：dnspod | 解析记录数：2 | 状态：启用中
    负责人：朱辜超 (zhuguchao)
    团队：公司/美团/.../收单业务部
```

---

## 操作流程参考

### 场景一：用户查询某个关键字相关的域名

1. 调用功能一（域名列表）传入 `search` 关键字
2. 列表展示，引导用户选择感兴趣的域名
3. 用户指定后，调用功能二（域名详情）展示完整信息

### 场景二：查询某个域名的解析情况

1. 调用功能三（单域名 DNS 记录）传入完整域名
2. 展示解析记录列表（类型、解析值、TTL、状态等）

### 场景三：反查哪些域名指向某个 IP / VIP

1. 调用功能四（全局 DNS 搜索）传入 `searchValue`（IP 或 CNAME 目标）
2. 展示所有命中的解析记录

### 场景四：查询某个二级域的注册/备案信息

1. 调用功能五（二级域信息）传入 `keyword`
2. 展示注册主体、注册商、备案号、有效期等

### 场景五：查询某个 Oceanus 域名的负载均衡配置

1. 调用功能二（域名详情）确认 `kind=nginx`
2. 并行调用功能六（Oceanus 7层配置）和功能七（MGW 4层配置）
3. 展示 Oceanus 集群、HTTPS/WAF 选项、关联 Appkey，以及 VIP 列表、端口、可用区、RS 数等

### 场景六：查询直连域名对应的机器

1. 调用功能二（域名详情）确认 `kind=direct`
2. 调用功能八（直连机器配置）
3. 展示主机名、IP、机房、规格、所属服务及负责人

---

## 功能六：查询域名的 7 层负载均衡（Oceanus）配置

**仅适用于接入层为 Oceanus 的域名（`kind=nginx`）。** 查询前应先调用域名详情接口确认 `kind` 字段。

```bash
curl -s --max-time 10 -X GET "${AVATAR_BASE_URL}/api/v2/avatar/domainEntry/nginxConfig/{fullname}" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl" \
  -G \
  --data-urlencode "page=1" \
  --data-urlencode "pageSize=20"
```

| 参数 | 位置 | 必填 | 说明 |
|------|------|------|------|
| `fullname` | path | ✅ | 完整域名，如 `oceanus.sankuai.com` |
| `page` | query | 否 | 页码，默认 1 |
| `pageSize` | query | 否 | 每页条数，默认 20 |

### 返回关键字段说明

| 字段 | 说明 | 示例 |
|------|------|------|
| `totalCount` | 关联的 Appkey 总数 | `4` |
| `oceanusNginxCluster` | 关联的 Oceanus 集群（逗号分隔） | `ng-inf,ng-inf-lion` |
| `oceanusSiteName` | Oceanus 站点名 | `oceanus.sankuai.com` |
| `oceanusSiteUrl` | Oceanus 站点详情页链接 | `https://oceanus.mws.sankuai.com/...` |
| `oceanusOptionHTTPS` | 是否开启 HTTPS | `true` / `false` |
| `oceanusOptionWAF` | 是否开启 WAF | `true` / `false` |
| `oceanusOptionMTSI` | 是否开启 MTSI | `true` / `false` |
| `oceanusOptionUFE` | 是否开启 UFE | `true` / `false` |
| `relatedAppkeys[]` | 关联的后端服务列表 | — |
| `relatedAppkeys[].appkey` | 后端服务 Appkey | `com.sankuai.oceanus.tethys` |
| `relatedAppkeys[].description` | 服务描述 | — |
| `relatedAppkeys[].rank` | 服务等级 | `核心服务` |
| `relatedAppkeys[].hostCount` | 服务机器数 | `31` |
| `relatedAppkeys[].owner` | 服务负责人（mis/name/org） | — |
| `relatedAppkeys[].rdAdmin[]` | 研发负责人列表 | — |

### 展示格式建议

```
oceanus.sankuai.com — Oceanus（7层）配置

  Oceanus 集群：ng-inf, ng-inf-lion, ng-inf-sre, ng-inf-console
  站点名：oceanus.sankuai.com
  站点详情：https://oceanus.mws.sankuai.com/...
  HTTPS：✅ | WAF：❌ | MTSI：❌ | UFE：❌

  关联后端服务（共 4 个）：
  1. com.sankuai.apigw.fetc.default — 美团统一网关(Shepherd)前端技术中心默认集群
     等级：核心服务 | 机器数：22 | Owner：陈超 (chenchao31)
  2. com.sankuai.oceanus.tethys — 负载均衡配置管理服务
     等级：核心服务 | 机器数：31 | Owner：李嘉文 (lijiawen11)
  ...
```

---

## 功能七：查询域名的 4 层负载均衡（MGW）配置

**仅适用于接入层为 Oceanus 的域名（`kind=nginx`）。** 查询前应先调用域名详情接口确认 `kind` 字段。

```bash
curl -s --max-time 10 -X GET "${AVATAR_BASE_URL}/api/v2/avatar/domainEntry/mgwConfig/{fullname}" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl" \
  -G \
  --data-urlencode "page=1" \
  --data-urlencode "pageSize=20"
```

| 参数 | 位置 | 必填 | 说明 |
|------|------|------|------|
| `fullname` | path | ✅ | 完整域名，如 `oceanus.sankuai.com` |
| `page` | query | 否 | 页码，默认 1 |
| `pageSize` | query | 否 | 每页条数，默认 20 |

### 返回关键字段说明（`vipItems[]` 每项）

| 字段 | 说明 | 示例 |
|------|------|------|
| `totalCount` | VIP 条目总数 | `12` |
| `appkey` | 关联的 Appkey | `com.sankuai.oceanus.inf.sre` |
| `vip` | VIP 地址 | `<VIP地址1>` |
| `vport` | VIP 端口 | `443` / `80` |
| `protocol` | 协议 | `TCP` |
| `cluster` | MGW 集群名 | `zf-sys-imgwcluster` |
| `isAnycast` | 是否 Anycast | `true` / `false` |
| `az` | 所在可用区（逗号分隔） | `ZF,HH` |
| `description` | 描述 | `普通` |
| `env` | 环境 | `prod` |
| `tag` | 路由标签 | `corp=meituan&owt=nginx&...` |
| `rsCount` | RS（后端实例）数量 | `37` |
| `createTime` | 创建时间 | `2022-09-14 14:33:27` |
| `updateTime` | 更新时间 | `2022-09-14 14:33:27` |

### 展示格式建议

```
oceanus.sankuai.com — MGW（4层）配置（共 12 条，第 1/2 页）

  VIP              端口   协议  集群                   AZ          Anycast  RS数
  <VIP地址1>    443    TCP   zf-sys-imgwcluster     ZF,HH       ✅       37
  <VIP地址1>    80     TCP   zf-sys-imgwcluster     ZF,HH       ✅       37
  <VIP地址2>     443    TCP   mt-sys-imgwcluster     MT,YG       ✅       37
  <VIP地址2>     80     TCP   mt-sys-imgwcluster     MT,YG       ✅       37
  <VIP地址3>      443    TCP   pj-sys-imgwcluster     PJ,JD       ✅       9
  ...

  关联 Appkey：com.sankuai.oceanus.inf.sre
```

---

## 功能八：查询域名的直连机器配置（direct）

**仅适用于 `kind=direct` 的域名**，即域名直接解析到特定机器，无负载均衡层。

```bash
curl -s --max-time 10 -X GET "${AVATAR_BASE_URL}/api/v2/avatar/domainEntry/directConfig/{fullname}" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl" \
  -G \
  --data-urlencode "page=1" \
  --data-urlencode "pageSize=20"
```

| 参数 | 位置 | 必填 | 说明 |
|------|------|------|------|
| `fullname` | path | ✅ | 完整域名，如 `zwmad.vip.sankuai.com` |
| `page` | query | 否 | 页码，默认 1 |
| `pageSize` | query | 否 | 每页条数，默认 20 |

### 返回关键字段说明（`relatedHosts[]` 每项）

| 字段 | 说明 | 示例 |
|------|------|------|
| `totalCount` | 关联主机总数 | `1` |
| `appkey` | 所属服务 Appkey | `com.sankuai.s3plus.zwmad.pub01proxy` |
| `hostname` | 主机名 | `set-zwyd-s3plus-zwmad-pub01proxy-st26` |
| `ip` | 主机 IP | `<内网IP地址>` |
| `idc` | 所在机房 | `zwyd` |
| `swimlane` | 泳道（可为空） | — |
| `cellName` | SET 单元名（可为空） | — |
| `grouptags` | 分组标签（可为空） | — |
| `cpuCount` | CPU 核数 | `16` |
| `memSize` | 内存（GB） | `32` |
| `diskSize` | 磁盘（GB） | `150` |
| `owner` | 服务负责人（mis/name/org） | — |
| `rdAdmin[]` | 研发负责人列表 | — |

### 展示格式建议

```
zwmad.vip.sankuai.com — 直连机器配置（共 1 台）

  主机名：set-zwyd-s3plus-zwmad-pub01proxy-st26
  IP：<内网IP地址> | 机房：zwyd
  配置：16核 / 32GB / 150GB
  所属服务：com.sankuai.s3plus.zwmad.pub01proxy
  负责人：焦龙 (jiaolong02) — 存储技术/对象存储
  研发负责人：焦龙、沈前进、罗松华、祝长振、宣宇
```

---

## 注意事项

- 功能四（全局 DNS 搜索）数据量庞大，**必须提供 `search` 或 `searchValue` 至少一个**，禁止无条件全量翻页
- `etime` 失效日期如距今 90 天内，主动提示用户注意域名续费
- 域名详情和 DNS 记录均为只读查询，无写操作风险
- **功能六（Oceanus 7层）和功能七（MGW 4层）的适用范围**，调用前需先通过功能二（域名详情）确认 `kind` 字段：

  | `kind` 值 | 7层（Oceanus，功能六） | 4层（MGW，功能七） | 直连机器（功能八） |
  |-----------|----------------------|--------------------|-------------------|
  | `nginx`   | ✅ 支持               | ✅ 支持             | ❌ 不支持          |
  | `cdn`     | ✅ 支持               | ✅ 支持             | ❌ 不支持          |
  | `mgw`     | ❌ 不支持             | ✅ 支持             | ❌ 不支持          |
  | `direct`  | ❌ 不支持             | ❌ 不支持           | ✅ 支持            |
  | 其他      | ❌ 不支持             | ❌ 不支持           | ❌ 不支持          |

💡 域名与 DNS 管理统一在国内 Avatar 平台，包括海外环境的域名也在此管理。所有查询均使用 `https://avatar.vip.sankuai.com`，无海外版切换。
