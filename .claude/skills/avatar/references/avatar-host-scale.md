---
name: avatar-host-scale
description: Avatar 平台主机扩容子 Skill。支持：给服务发起主机扩容申请、查看扩容推荐配置。当用户提到：扩容、加机器、增加主机、申请机器、推荐配置、机器规格、扩容申请等时激活。

metadata:
  skillhub.creator: "qiusiming"
  skillhub.version: "V4"

skill-dependencies:
  mtsso-skills-official:
    audience:
      - "c1e095b546"   # Avatar 接口（Cookie 鉴权）
      - "c6371f9f40" # ECS/CloudLink 接口，域名 cloudlink.sankuai.com（Cookie 鉴权，国内版）
      - "589a521e79" # ECS/CloudLink 接口，域名 cloudlink.keetapp.com（Cookie 鉴权，海外版）
---

# Avatar 主机扩容

通过 curl 直接调用 Avatar REST 接口完成主机扩容相关操作。

> **鉴权说明**：本 Skill 依赖 `mtsso-skills-official` 进行 SSO 鉴权。Token 获取方式请参考 [mtsso-skills-official](../mtsso-skills-official/SKILL.md)。

---

## 机器类型总览

扩容前需先判断目标服务使用哪种机器类型，不同类型的扩容流程有差异：

| 机器类型 | channel | channelType | templateName | 特殊说明 |
|---------|---------|-------------|-------------|---------|
| HULK 容器（普通） | `hulk` | container | `HULK-ONLINE` | 支持镜像发布；IDC 可选 |
| HULK 容器（安全容器） | `hulk-kata` | container | `HULK-ONLINE` | 支持镜像发布；IDC 可选 |
| HULK 虚拟机 | `hulk-kvm` | vserver | `HULK-KVM-ONLINE` | **不支持镜像发布**；**IDC 必填** |
| 私有云物理机 | `mt-server` | server | `MT-SERVER-ONLINE` | 发布方式仅"无需发布"；选机方式特殊 |

> **channel 类型来源**：扩容前必须调用 channel 接口获取，不得硬编码。

---

## 环境与域名

| 环境 | Avatar 域名 | CloudLink/ECS 域名 | ECS Audience |
|------|------------|-------------------|--------------|
| 国内版（默认） | `https://avatar.vip.sankuai.com` | `https://cloudlink.sankuai.com` | `c6371f9f40` |
| 海外版 | `https://avatar.vip.keetapp.com` | `https://cloudlink.keetapp.com` | `589a521e79` |

**判断规则：** 用户提问中包含以下任意关键字时使用海外版，否则默认国内版：

> 海外、境外、Keeta、Keetapp、keetapp、overseas

```bash
# 国内版（默认）
AVATAR_BASE_URL="https://avatar.vip.sankuai.com"
ECS_BASE_URL="https://cloudlink.sankuai.com"
ECS_AUDIENCE="c6371f9f40"

# 海外版
AVATAR_BASE_URL="https://avatar.vip.keetapp.com"
ECS_BASE_URL="https://cloudlink.keetapp.com"
ECS_AUDIENCE="589a521e79"

# ECS Token（国内/海外由 ECS_AUDIENCE 控制）
# Token 获取方式参考 mtsso-skills-official，audience 使用上方 ECS_AUDIENCE 变量值
# 获取失败时提示用户确认 MOA 已登录
```

---

## 通用前置步骤（所有机器类型）

### 步骤一：查询 cell 和 grouptags

扩容前通过 host/title 接口获取可选的 SET/LiteSet 单元和业务分组。

```bash
curl -s --max-time 10 -X GET "${AVATAR_BASE_URL}/api/v2/avatar/host/title?appkey={appkey}&env={env}&requireNodeStatus=true" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl"
```

从响应 `.data` 提取：

| 字段 | 说明 |
|------|------|
| `data.cell[]` | 可选 SET/LiteSet 单元，`value="-"` 表示主干道 |
| `data.grouptags[]` | 可选业务分组，`value="-"` 表示默认分组 |

- 空数组 → 该服务无对应选项，扩容时传 `""`
- 用户无特殊需求时默认不指定（传 `""`）

### 步骤二：查询供应商与机器选项（channel 接口）

获取机器类型、供应商、集群、地域、机房选项，以及 `templateName`（余量检测和扩容接口均需要）。

```bash
curl -s --max-time 10 "${ECS_BASE_URL}/api/v2/ecs/flow/online/channel?appkey={appkey}&env={env}&schema=online_advanced&cell=&no_need_cancel=true" \
  -H "Cookie: ssoid=${ecs_token}; inf_ssoid=${ecs_token}; yun_portal_ssoid=${ecs_token}" \
  -H "X-Client: agent-curl"
```

**返回结构（`.data[]`，每项一个供应商）：**

| 字段 | 说明 |
|------|------|
| `channel` | 供应商编码（如 `hulk`） |
| `channelName` | 供应商名称（展示用） |
| `channelType` | `container` / `vserver` / `server` |
| `templateName` | 扩容和余量检测必传，**必须从接口获取，不得硬编码** |
| `clusters[].cluster` | 集群编码 |
| `clusters[].hulkResources[].hulkResourceType` | 容器套餐 ID |
| `clusters[].hulkResources[].isDefault` | `true` 为推荐套餐 |
| `regions[].region` | 地域编码（如 `cnhl`） |
| `regions[].idcs[].idc` | 机房编码（如 `hldy`） |
| `regions[].idcs[].idcName` | 机房名称（如 `怀来东园`） |

引导用户选择顺序：机器类型（`channelType`）→ 供应商（`channel`）→ 集群（`cluster`）→ 地域（`region`）→ 机房（`idc`，容器可选，虚拟机必选）

### 步骤三：查询推荐配置（容器/虚拟机）

> 物理机无推荐配置接口，跳过此步骤。

```bash
curl -s --max-time 10 "${ECS_BASE_URL}/api/v2/ecs/flow/appkey/specification?appkey={appkey}&env={env}&cell={cell}" \
  -H "Cookie: ssoid=${ecs_token}; inf_ssoid=${ecs_token}; yun_portal_ssoid=${ecs_token}" \
  -H "X-Client: agent-curl"
```

返回字段（`.data`）：

| 字段 | 扩容参数 | 说明 |
|------|---------|------|
| `cpu` | `cpu` | 推荐 CPU 核数 |
| `mem` | `mem` | 推荐内存（GB） |
| `disk` | `disk` | 推荐磁盘（GB） |
| `hulkResourceType` | `hulkResourceType` | 套餐 ID（**仅容器使用**，虚拟机不传） |
| `hulkResourceTypeName` | — | 套餐名称（展示用，仅容器） |
| `os` | `os` | 操作系统 |
| `region` | `region` | 推荐地域 |
| `text` | — | 推荐说明文本，展示给用户 |

> 优先使用推荐配置填充扩容参数；用户明确要求自定义时，调用 params 接口获取可选范围（见附录）。

### 步骤四：资源余量检测（容器/虚拟机）

> 物理机有独立的选机流程，跳过此步骤。

```bash
curl -s --max-time 60 -X POST "${ECS_BASE_URL}/api/v2/ecs/flow/online/resource/detect" \
  -H "Cookie: ssoid=${ecs_token}; inf_ssoid=${ecs_token}; yun_portal_ssoid=${ecs_token}" \
  -H "Content-Type: application/json" \
  -H "X-Client: agent-curl" \
  -d '{
    "templateName": "{templateName}",
    "channel":      "{channel}",
    "cluster":      "{cluster}",
    "hulkResourceType": {hulkResourceType},  // 仅容器传，虚拟机不传此字段
    "cpu":          {cpu},
    "mem":          {mem},
    "disk":         {disk},
    "os":           "{os}",
    "region":       "{region}",
    "arch":         "x86",
    "count":        {count},
    "cell":         "{cell}",
    "env":          "{env}",
    "appkey":       "{appkey}"
  }'
```

返回 `.data[]`，每项一个机房：

| 字段 | 说明 |
|------|------|
| `idc` / `idcName` | 机房编码 / 名称 |
| `freeCount` | 可申请台数 |
| `message` | 余量说明（含 HTML，展示时过滤标签） |

余量不足时告知用户，建议减少申请数量或调整机房。

---

## 扩容流程：HULK 容器（channel=hulk / hulk-kata）

### 发布方式

容器扩容支持三种发布方式：

| 发布方式 | 参数设置 | 说明 |
|---------|---------|------|
| 无需发布 | `"deploy": false` | 扩容后直接上线，不做部署 |
| 代码发布 | `"deploy": true` | 扩容同时触发代码部署，需满足前置条件 |
| 镜像发布 | `"deploy": false` + `"image": "..."` | 使用指定镜像，仅限 hulk 容器 |

用户未说明时，**主动询问**并先查询可用性：

```
请选择发布方式：

1️⃣ 无需发布 — 扩容后直接上线，不做任何部署
2️⃣ 代码发布 — 使用当前稳定包部署（commit: xxxx）
3️⃣ 镜像发布 — 使用稳定镜像：xxx（commit: #xxxxxxxx，构建于 xxxx-xx-xx）

（如代码发布不可用，则不展示该选项）
```

#### 代码发布前置检查

```bash
curl -s --max-time 10 "${AVATAR_BASE_URL}/api/v2/avatar/plus/deploy/prompt?appkey={appkey}&set={cell}&env={env}" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl"
```

可用条件（三者同时满足）：`data.isPublish === true` + `data.commit` 非空 + `data.prompt` 非空。

满足时展示 `data.prompt` 内容；不满足时告知用户不可选择代码发布。

#### 镜像发布：查询可用镜像

```bash
# imageKind: stable（推荐）/ online / history
curl -s --max-time 10 "${ECS_BASE_URL}/api/v2/ecs/flow/online/image?appkey={appkey}&env={env}&groupTags={grouptags}&channel={channel}&arch=x86&imageKind={imageKind}" \
  -H "Cookie: ssoid=${ecs_token}; inf_ssoid=${ecs_token}; yun_portal_ssoid=${ecs_token}" \
  -H "X-Client: agent-curl"
```

关键返回字段（`.data[]`）：

| 字段 | 说明 |
|------|------|
| `image` | 镜像地址（扩容时传入） |
| `imageType` | 镜像类型（扩容时传入，如 `PLUS`） |
| `imageName` / `imageCommit` / `createTime` | 展示用 |
| `isStable` | 是否稳定镜像 |
| `forbidden` | 非 `0` 表示不可用，过滤掉不展示 |

优先展示 `stable` 稳定镜像；无稳定镜像再展示 `online`；历史镜像用于回滚。

镜像发布时请求体额外传：
```json
{ "deploy": false, "image": "<image字段值>" }
```

### 扩容请求体

```bash
curl -s --max-time 60 -X POST "${AVATAR_BASE_URL}/api/v2/avatar/workflow/flow/create/service_expand" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "Content-Type: application/json" \
  -H "X-Client: agent-curl" \
  -d '{
    "input": {
      "appkey":             "{appkey}",
      "env":                "{env}",
      "count":              {count},
      "comment":            "{comment}",
      "channel":            "{channel}",
      "cluster":            "{cluster}",
      "hulkResourceType":   {hulkResourceType},
      "cpu":                {cpu},
      "mem":                {mem},
      "disk":               {disk},
      "os":                 "{os}",
      "region":             "{region}",
      "arch":               "x86",
      "nicType":            "common_nic",
      "nic_type":           "common_nic",
      "disk_type":          "system",
      "cell":               "{cell}",
      "grouptags":          "{grouptags}",
      "template_name":      "{templateName}",
      "schema":             "advanced",
      "deploy":             false,
      "appointOffline":     false,
      "appointOfflineTime": "",
      "ebs_uuids":          [],
      "idcs":               []
    }
  }'
```

**参数来源说明：**

| 参数 | 来源 |
|------|------|
| `appkey` / `env` / `count` / `comment` | 用户提供 |
| `cell` / `grouptags` | 步骤一 title 接口，用户选择（默认 `""`） |
| `channel` / `cluster` / `templateName` | 步骤二 channel 接口 |
| `hulkResourceType` / `cpu` / `mem` / `disk` / `os` / `region` | 步骤三推荐配置接口（`hulkResourceType` 仅容器传，虚拟机不传） |
| `arch` / `nicType` / `nic_type` / `disk_type` / `schema` 等 | 固定值 |
| `idcs` | 默认 `[]`（不指定机房，平台自动分配）；用户需要指定机房时填入，格式见下方虚拟机章节 |

---

## 扩容流程：HULK 虚拟机（channel=hulk-kvm）

虚拟机与容器扩容接口相同，但有两点**强制差异**：

### 差异一：IDC 机房必填

虚拟机不支持仅传地域，**必须在 `idcs` 字段指定具体机房及台数**：

- 从步骤二 channel 接口的 `regions[].idcs[]` 获取该地域下可用机房
- 引导用户选择机房和各机房台数
- **多个机房必须属于同一地域**（`region` 单选）
- 外层 `count` 可不传，以各 IDC 内 `count` 之和为准

`idcs` 字段格式：
```json
"idcs": [
  {"idc": "hlsc", "idc_name": "怀来沙城", "count": 2},
  {"idc": "hldy", "idc_name": "怀来东园", "count": 1}
]
```

### 差异二：不支持镜像发布

虚拟机仅支持**无需发布**和**代码发布**，询问时不展示镜像发布选项：

```
请选择发布方式：

1️⃣ 无需发布 — 扩容后直接上线，不做任何部署
2️⃣ 代码发布 — 使用当前稳定包部署（commit: xxxx）

（虚拟机不支持镜像发布；如代码发布不可用，则不展示该选项）
```

### 扩容请求体示例

```bash
curl -s --max-time 60 -X POST "${AVATAR_BASE_URL}/api/v2/avatar/workflow/flow/create/service_expand" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "Content-Type: application/json" \
  -H "X-Client: agent-curl" \
  -d '{
    "input": {
      "appkey":             "com.sankuai.avatar.develop",
      "env":                "prod",
      "comment":            "扩容原因",
      "channel":            "hulk-kvm",
      "cluster":            "hulk_common",
      "cpu":                2,
      "mem":                2,
      "disk":               60,
      "os":                 "centos7",
      "region":             "cnhl",
      "arch":               "x86",
      "nicType":            "common_nic",
      "nic_type":           "common_nic",
      "disk_type":          "system",
      "cell":               "",
      "grouptags":          "",
      "template_name":      "HULK-KVM-ONLINE",
      "schema":             "advanced",
      "deploy":             false,
      "appointOffline":     false,
      "appointOfflineTime": "",
      "ebs_uuids":          [],
      "idcs": [
        {"idc": "hlsc", "idc_name": "怀来沙城", "count": 2},
        {"idc": "hldy", "idc_name": "怀来东园", "count": 1}
      ]
    }
  }'
```

---

## 扩容流程：私有云物理机（channel=mt-server）

物理机扩容流程与容器/虚拟机完全不同：**无推荐配置接口、无余量检测接口、不支持发布**，选机方式分两种。

### 选机方式

若用户未明确说明，主动询问：

> 您希望通过哪种方式扩容物理机？
> 1. **指定机房**：系统列出可用机型，选择后操作
> 2. **指定 SN 序列号**：直接提供机器序列号

#### 方式一：指定机房，选择机型

先引导用户从 channel 接口返回的 `regions[].idcs[]` 选择机房，再调用此接口查询该机房下可用机型：

```bash
curl -s --max-time 10 "${ECS_BASE_URL}/api/v2/ecs/flow/online/servers?appkey={appkey}&env={env}&netType=ipv4&idc={idc}" \
  -H "Cookie: ssoid=${ecs_token}; inf_ssoid=${ecs_token}; yun_portal_ssoid=${ecs_token}" \
  -H "X-Client: agent-curl"
```

返回 `.data[]`，每项一种机型：

| 字段 | 说明 |
|------|------|
| `flavorName` | 机型名称（如 `B7-M2-25`） |
| `servers[]` | 该机型下所有可用机器的 SN 列表 |
| `cpu` / `mem` / `disk` | 规格（展示用） |
| `idcName` | 机房名称 |

用户选定机型后，将该机型下**所有 SN 全部**传入扩容请求的 `sn` 字段（`install_type=flavor`），平台从中选取 `count` 台。

#### 方式二：指定 SN 序列号

用户直接提供 SN，先调用此接口预检确认机器信息：

```bash
curl -s --max-time 60 -X POST "${ECS_BASE_URL}/api/v2/ecs/flow/online/servers/precheck" \
  -H "Cookie: ssoid=${ecs_token}; inf_ssoid=${ecs_token}; yun_portal_ssoid=${ecs_token}" \
  -H "Content-Type: application/json" \
  -H "X-Client: agent-curl" \
  -d '{
    "appkey":  "{appkey}",
    "env":     "{env}",
    "netType": "ipv4",
    "snList":  ["{SN1}", "{SN2}"]
  }'
```

确认机器信息无误后，使用 `install_type=sn` 发起扩容。

### 扩容专属参数

物理机扩容**不传** `hulkResourceType`、`cpu`、`mem`、`disk`、`nicType`、`nic_type`、`disk_type`、`appointOffline`、`appointOfflineTime`、`ebs_uuids` 等容器专属字段，改用以下字段：

| 参数 | 类型 | 说明 |
|------|------|------|
| `install_type` | string | `flavor`（按机型）/ `sn`（按SN） |
| `idc_name` | string | 机房名称（`install_type=flavor` 时传，来自 channel 接口 `idcName`） |
| `flavor_name` | string | 机型名称（`install_type=flavor` 时传，来自 servers 接口 `flavorName`） |
| `sn` | List\<String\> | SN 列表；按机型时传该机型下**所有可用 SN**；按SN时传用户指定 SN |
| `os` | string | 操作系统（来自 params 接口 `os[].value`，取 `isDefault=true`） |
| `usage` | string | 磁盘挂载方式（来自 params 接口 `serverDiskMount[].value`，取 `isDefault=true`） |

> `os` 和 `usage` 需调用 params 接口获取（见附录），取默认值即可。

### 扩容请求体示例

**按机型：**
```json
{
  "input": {
    "appkey":        "com.sankuai.avatar.develop",
    "env":           "prod",
    "count":         1,
    "comment":       "扩容原因",
    "channel":       "mt-server",
    "region":        "cnhl",
    "cell":          "",
    "grouptags":     "",
    "template_name": "MT-SERVER-ONLINE",
    "schema":        "advanced",
    "deploy":        false,
    "install_type":  "flavor",
    "idc_name":      "怀来东园",
    "flavor_name":   "B7-M2-25",
    "sn":            ["SN1", "SN2", "SN3"],
    "os":            "北京Centos6",
    "usage":         "通用"
  }
}
```

**按SN：**
```json
{
  "input": {
    "appkey":        "com.sankuai.avatar.develop",
    "env":           "prod",
    "count":         1,
    "comment":       "扩容原因",
    "channel":       "mt-server",
    "region":        "cnhl",
    "cell":          "",
    "grouptags":     "",
    "template_name": "MT-SERVER-ONLINE",
    "schema":        "advanced",
    "deploy":        false,
    "install_type":  "sn",
    "sn":            ["MTLJ62344000"],
    "os":            "北京Centos6",
    "usage":         "通用"
  }
}
```

---

## 提交工单通用流程

以上三种机器类型的扩容请求接口相同，提交后的处理流程也相同。

### 第一步：创建工单

接口：`POST /api/v2/avatar/workflow/flow/create/service_expand`（见各类型章节）

> ⚠️ 调用前必须将所有参数完整展示给用户确认，用户明确同意后才能发起。

确认示例：
```
即将发起扩容，请确认：

服务：com.sankuai.avatar.develop（prod 环境）
扩容原因：发生故障，紧急扩容
机器类型：HULK 容器 / 2核 2GB 60GB / 怀来
发布方式：无需发布

确认发起扩容？
```

返回字段（`.data`）：

| 字段 | 说明 |
|------|------|
| `id` | 工单 ID（数字，用于后续接口） |
| `uuid` | 工单 UUID（用于构造详情页链接） |
| `state` / `stateName` | 当前状态，通常为 `4` / `预检预警` |
| `checkList[]` | 预检警告列表，每项含 `type`（warning/error）和 `msg` |

### 第二步：查询机器分布（容器/虚拟机）

> ⚠️ **物理机不支持此接口**（返回 `data: null`），跳过，直接进入确认步骤。

```bash
curl -s --max-time 10 "${AVATAR_BASE_URL}/api/v2/avatar/workflow/flow/display/hostDistribution/{flowId}" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl"
```

返回数组（`.data[]`），每项含 `before` / `after` 分布快照：

| 字段 | 说明 |
|------|------|
| `before.hostCount` / `after.hostCount` | 变更前后总机器数 |
| `before.cpuCount` / `after.cpuCount` | 总 CPU 核数 |
| `before.memCount` / `after.memCount` | 总内存（GB） |
| `idcDistribution[]` | 各机房分布（idc/idcName/hostCount/ratio） |
| `regionDistribution[].balance` | 均衡状态，`"N+1不均衡"` 需提示用户 |

展示示例：
```
📊 变更前后机器分布对比：

                变更前    变更后
总机器数          5        6
CPU 核数         10       12
内存（GB）        10       12

机房分布：
  怀来沙城(hlsc)：4台(80%) → 4台(67%)
  怀来东园(hldy)：1台(20%) → 2台(33%)

路由策略：同地优先，近地亲和
```

### 第三步：用户确认并提交

将 `checkList` 预检警告 + 机器分布对比（容器/虚拟机）一并展示给用户，**再次询问是否确认提交**。

```bash
curl -s --max-time 60 -X POST "${AVATAR_BASE_URL}/api/v2/avatar/workflow/flow/check/{flowId}/confirm" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl"
```

> 无需 body。`flowId` 取 create 接口返回的 `.data.id`（数字）。

**用户确认后：** 告知工单已提交，仍需人工审批才会执行扩容，并展示详情链接：
`https://avatar.mws.sankuai.com/v2/service/workflow/detail?flowId={flow_uuid}`
（`flow_uuid` 取 create 接口返回的 `.data.uuid`）

**用户取消后：** 告知工单已创建但未提交，可前往 Avatar 平台处理（链接同上）。

审批进度查询、审批/驳回/催审等操作，参考 **avatar-flow.md** 子 Skill，或引导用户直接在 Avatar 平台流程详情页处理。

---

## 附录：查询机器参数可选项（params 接口）

仅在以下场景调用：
- 用户需要自定义容器/虚拟机的 CPU/内存/磁盘/OS/网卡等参数
- 物理机扩容时获取 `os` 和 `usage` 默认值

```bash
curl -s --max-time 10 "${ECS_BASE_URL}/api/v2/ecs/flow/online/params?appkey={appkey}&env={env}&channel={channel}&region={region}&cluster={cluster}&cell={cell}" \
  -H "Cookie: ssoid=${ecs_token}; inf_ssoid=${ecs_token}; yun_portal_ssoid=${ecs_token}" \
  -H "X-Client: agent-curl"
```

**返回字段（`.data` 下）：**

枚举型（每项含 `value`、`text`、`isDefault`，取 `isDefault=true` 的 `value` 作默认值）：

| 字段 | 扩容参数 | 说明 |
|------|---------|------|
| `arch[]` | `arch` | 架构：`x86`（默认）/ `arm` |
| `os[]` | `os` | 操作系统：`centos7`（默认）等 |
| `nicType[]` | `nicType` / `nic_type` | 网卡类型：`common_nic`（默认）等 |
| `diskType[]` | `disk_type` | 磁盘类型：`system`（默认）/ `ebs` |
| `serverDiskMount[]` | `usage` | 磁盘挂载方式（**物理机专用**） |

数值型：

| 字段 | 扩容参数 | 说明 |
|------|---------|------|
| `cpu.values[]` / `cpu.index` | `cpu` | 可选核数列表，`index` 为推荐下标 |
| `mem.values[]` / `mem.index` | `mem` | 可选内存列表，`index` 为推荐下标 |
| `disk.defaultSize` / `disk.minSize` / `disk.maxSize` / `disk.step` | `disk` | 磁盘范围与步长 |

---

## 注意事项

- 扩容属于写操作，**执行前必须向用户确认**服务、数量、配置等关键参数
- 涉及生产环境（`env=prod`）需特别提示用户确认，`env` 不得默认填 `prod`
- 工单提交后审批进度查询，使用 **avatar-flow.md** 子 Skill
- 审批/驳回/催审/取消等操作，建议引导用户前往 Avatar 平台流程详情页处理：
  `https://avatar.mws.sankuai.com/v2/service/workflow/detail?flowId={flow_uuid}`
