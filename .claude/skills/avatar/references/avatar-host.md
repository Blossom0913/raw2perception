---
name: avatar-host
description: 查询 Avatar 平台服务（Appkey）下的主机（机器）信息，包括：查询主机分布概览（各维度筛选项及数量）、查询主机详细列表（支持多维度过滤）。通过 curl + SSO Token 直接调用 Avatar 接口，支持国内版和海外版。当用户提到：查机器、查主机、服务下有哪些机器、机器列表、主机列表、IP 列表、机器分布、IDC 分布、机器状态、OCTO 状态、Mafka 状态、Crane 状态、机器规格、部署版本、机器上线时间等时激活。

metadata:
  skillhub.creator: "qiusiming"
  skillhub.version: "V2"

skill-dependencies:
  mtsso-skills-official:
    audience:
      - "c1e095b546"
---

# Avatar 主机查询

通过 curl 直接调用 Avatar REST 接口查询服务下的主机信息。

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
AVATAR_BASE_URL="https://avatar.vip.sankuai.com"   # 国内版（默认）
AVATAR_BASE_URL="https://avatar.vip.keetapp.com"    # 海外版
```

**回复时提示用户：** 每次回复查询结果时，在结尾附加：

> 💡 默认查询的是国内 Avatar 数据。如需查询海外版，请在提问时加上"海外"、"境外"、"Keeta"或"Keetapp"等关键字。

---

## 鉴权方式

```bash
-H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}"
-H "X-Client: agent-curl"
```



## 接口一：查询主机分布概览（筛选项）

用于获取服务下所有主机在各维度的分布情况，结果作为后续查询主机列表时的可用筛选项。

```bash
curl -s --max-time 10 -X GET "${AVATAR_BASE_URL}/api/v2/avatar/host/title" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl" \
  -G \
  --data-urlencode "appkey=<appkey>" \
  --data-urlencode "env=<prod|staging|test>" \
  --data-urlencode "requireNodeStatus=true"
```

### 参数说明

| 参数 | 必填 | 说明 |
|------|------|------|
| `appkey` | ✅ | 服务唯一标识 |
| `env` | ✅ | 环境：`prod`（生产）、`staging`（预发）、`test`（测试） |
| `requireNodeStatus` | 否 | 是否返回 OCTO/Mafka/Crane 节点状态，传 `true` 时返回 |

### 返回结构说明

每个维度返回一个数组，元素格式为 `{"text": "展示名(数量)", "value": "筛选值", "children": null/[...]}`：

| 维度字段 | 含义 | 示例 value |
|---------|------|-----------|
| `region` | 地域（大区） | `cnhl`（怀来） |
| `idcName` | IDC 机房 | `怀来_怀来东园` |
| `kindName` | 主机类型（展示名） | `HULK` |
| `kind` | 主机类型（筛选用） | `hulk` |
| `swimlane` | 泳道 | - |
| `cell` | SET 单元 | - |
| `managePlat` | 管理平台 | `-` |
| `netType` | 网络类型 | `IPv4` |
| `grouptags` | 分组标签 | - |
| `originType` | 资源池来源 | `结算单元池`、`通用资源池` |
| `config` | 机器规格 | `4_8_150`（4核/8G/150G） |
| `hostOrigin` | 机器来源 | `日常常驻-手动扩容` |
| `node` | 节点状态 | `crane_enable`、`mafka_enable`、`octo_enable` |
| `commit` | 代码版本（含占比） | `#06b1a850` |
| `platform` | 硬件架构 | `X86`、`ARM` |
| `kernel` | 内核版本 | `Linux 5.10.0-...` |
| `rack` | 机架（含子项机柜位） | `M3IT302` → `A-5` |
| `os` | 操作系统 | `CentOS 6.8` |
| `flavorName` | 容器类型 | `hulk-v6`（通用型）、`hulk-v3`（经济型） |
| `diskType` | 磁盘类型 | `local`（本地盘）、`ebs`（云盘） |

**使用建议：** 当用户需要了解服务机器分布概况，或想进一步按某个维度筛选机器列表时，先调此接口展示分布情况，再引导用户选择筛选条件后查详细列表。

---

## 接口二：查询主机详细列表

```bash
curl -s --max-time 10 -X POST "${AVATAR_BASE_URL}/api/v2/avatar/host" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl" \
  -H "Content-Type: application/json" \
  -d '{
    "appkey": "<appkey>",
    "env": "<prod|staging|test>",
    "requireNodeStatus": true,
    "page": 1,
    "pageSize": 20,
    "sortby": "ctime",
    "sort": "desc",
    "q": "",
    "swimlane": "",
    "_manage_plat": "",
    "_origin_type": "",
    "net_type": "",
    "grouptags": "",
    "commit": [],
    "nodeStatus": "",
    "platform": "",
    "set": "",
    "commitId": ""
  }'
```

### 请求 Body 参数说明

| 参数 | 类型 | 必填 | 说明 | 可选值/示例 |
|------|------|------|------|------------|
| `appkey` | string | ✅ | 服务唯一标识 | `com.sankuai.avatar.web` |
| `env` | string | ✅ | 环境 | `prod`、`staging`、`test` |
| `requireNodeStatus` | bool | 否 | 是否返回节点状态 | `true`（默认）、`false` |
| `page` | int | 否 | 页码 | 默认 1 |
| `pageSize` | int | 否 | 每页条数 | 默认 20，建议不超过 50 |
| `sortby` | string | 否 | 排序字段 | `ctime`（上线时间） |
| `sort` | string | 否 | 排序方向 | `desc`（倒序）、`asc`（正序） |
| `q` | string | 否 | 关键字搜索（主机名/IP） | 任意字符串 |
| `swimlane` | string | 否 | 泳道筛选 | 来自 title 接口的 swimlane.value |
| `_manage_plat` | string | 否 | 管理平台筛选 | 来自 title 接口的 managePlat.value |
| `_origin_type` | string | 否 | 资源池来源筛选 | `结算单元池`、`通用资源池` |
| `net_type` | string | 否 | 网络类型筛选 | `IPv4` |
| `grouptags` | string | 否 | 分组标签筛选 | 来自 title 接口的 grouptags.value |
| `commit` | array | 否 | 代码版本筛选（多选） | `["#06b1a850"]` |
| `nodeStatus` | string | 否 | 节点状态筛选 | `crane_enable`、`mafka_enable`、`octo_enable` |
| `platform` | string | 否 | 硬件架构筛选 | `X86`、`ARM` |
| `set` | string | 否 | SET 单元筛选 | 来自 title 接口的 cell.value |
| `commitId` | string | 否 | 完整 commit hash 筛选 | `06b1a8505cc3c509bccc3dbcd04c665a2b6ae79e` |

### 返回结构说明

```json
{
  "code": 0,
  "message": "操作成功",
  "data": {
    "totalCount": 12,
    "page": 1,
    "totalPage": 4,
    "pageSize": 3,
    "items": [...]
  }
}
```

### 主机条目（`items[]`）关键字段

| 字段 | 说明 | 示例 |
|------|------|------|
| `name` | 主机名 | `set-hldy-avatar-web02` |
| `fqdn` | 完全限定域名 | `set-hldy-avatar-web02.mt` |
| `ip_lan` | 内网 IP | `<内网IP1>` |
| `ip_lan_v6` | 内网 IPv6（可能为空） | - |
| `status` | 主机状态 | `在线`、`下线` |
| `env` | 所在环境 | `prod` |
| `kind` | 主机类型 | `hulk` |
| `os` | 操作系统 | `CentOS 6.8` |
| `kernel` | 内核版本 | `Linux 5.10.0-...` |
| `platform` | 硬件架构 | `X86` |
| `cpu_count` | CPU 核数 | `4` |
| `mem_size` | 内存（GB） | `8` |
| `disk_size` | 磁盘大小（GB） | `150` |
| `disk_type` | 磁盘类型 | `本地盘`、`ebs` |
| `flavor_name` | 容器规格 | `hulk-v6`（通用型）、`hulk-v3`（经济型） |
| `region` | 地域 | `cnhl`（怀来） |
| `idc` | IDC 机房代号 | `hldy`（怀来东园）、`hlsc`（沙城） |
| `_idc_name` | IDC 机房全名 | `怀来_怀来东园` |
| `_city_name` | 城市 | `怀来` |
| `_origin_type` | 资源池来源 | `结算单元池`、`通用资源池` |
| `hostOrigin` | 机器来源 | `日常常驻-手动扩容` |
| `swimlane` | 泳道 | 可能为空 |
| `cell` | SET 单元 | 可能为空 |
| `grouptags` | 分组标签 | 可能为空 |
| `ctime` | 机器上线时间 | `2026-03-16 01:09:16` |
| `uptime` | 运行时长（秒，可能为 0） | - |
| `parent` | 宿主机名 | `hldy-hulk-k8s-node1193` |
| `comment` | 备注 | `unit_31` |
| `deploy.simpleCommit` | 当前部署版本（短 hash） | `#06b1a850` |
| `deploy.deployCnStatus` | 部署状态 | `部署成功` |
| `deploy.deployUser` | 最后部署人 | `lizhenglin02` |
| `deploy.deployEndTime` | 最后部署时间 | `2026-03-30 10:51:08` |
| `deploy.codeLink` | 代码 commit 链接 | `https://dev.sankuai.com/...` |
| `node.octo.status` | OCTO 节点状态 | `Octo正常` |
| `node.mafka.status` | Mafka 节点状态 | `Mafka正常` |
| `node.crane.status` | Crane 节点状态 | `Crane正常` |
| `iaasInfo.building` | 楼栋 | `HLDY-M3` |
| `iaasInfo.rackRoom` | 机房 | `M3IT302` |
| `ctLink` | 变更事件链接（MCM） | `https://mcm.mws.sankuai.com/...` |

---

## 推荐操作流程

### 场景一：用户只问"服务 X 有哪些机器"

1. 获取 Token
2. 直接调用主机列表接口（`POST /api/v2/avatar/host`），`env=prod`，默认分页
3. 以表格展示机器名、IP、IDC、状态、规格、部署版本

### 场景二：用户想按维度筛选（如"只看怀来东园的机器"）

1. 先调分布概览接口（`GET /api/v2/avatar/host/title`），展示各维度分布
2. 用户确认筛选条件后，带对应参数调主机列表接口
3. `value` 字段对应列表接口的参数值（如 `idcName` 的 value `怀来_怀来东园` → 无直接对应参数，改用 `q` 搜索；`nodeStatus` 的 value `crane_enable` → 对应 `nodeStatus` 参数）

### 场景三：分页处理

- 默认 `pageSize=20`，用户未特别说明时不超过 20 条
- 如果 `totalCount` 较大，告知总数并询问是否需要翻页或增加筛选条件

---

## 展示格式建议

```
com.sankuai.avatar.web 生产环境共 12 台机器（第 1/2 页）：

  主机名                      IP              IDC       状态  规格        部署版本
  set-hldy-avatar-web02      <内网IP1>    怀来东园  在线  4核/8G/150G  #06b1a850 ✅
  set-hlsc-avatar-web02      <内网IP2>  怀来沙城  在线  4核/8G/150G  #06b1a850 ✅
  ...

节点状态：OCTO 正常 / Mafka 正常 / Crane 正常
```

## 注意事项

- `env` 参数建议优先使用 `prod`（生产环境），除非用户明确指定其他环境
- `requireNodeStatus=true` 会额外返回 OCTO/Mafka/Crane 状态，略微增加响应时间，但信息更完整，建议默认开启
- 主机名中通常包含 IDC 代号（如 `hldy`=怀来东园，`hlsc`=沙城），可作为快速判断机房的依据
