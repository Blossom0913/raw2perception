---
name: avatar-appkey-load-balance
description: 查询/新增美团服务（Appkey）的负载均衡规则，支持查询 Oceanus（流量网关，七层，域名路由）和 MGW（四层网关）规则，以及新增 MGW VS（Virtual Server）、RS（Real Server）和 MGW 域名。支持按环境（prod/staging/test/dev）查询，若用户只提供 Appkey 未指定环境则自动查询全部环境并汇总规则数量。若用户询问负载均衡策略或域名规则但未指定具体类型，则同时查询 Oceanus 和 MGW。通过 curl + SSO Token 直接调用 Avatar 接口。当用户提到：Oceanus 规则、MGW 规则、流量网关、四层网关、负载均衡规则、负载均衡策略、查询路由规则、服务流量配置、oceanus配置、mgw配置、负载均衡查询、服务域名规则、域名配置、流量策略、服务接入域名、新增VS、新增RS、新增MGW、添加VS、创建VS、添加MGW规则、给VS挂RS、挂载RS、添加RS、新增MGW域名、添加域名、创建MGW域名、绑定域名、域名绑定VIP 时激活。

metadata:
  skillhub.creator: "auto-generated"
  skillhub.version: "V1"

skill-dependencies:
  mtsso-skills-official:
    audience:
      - "c1e095b546"
---

# Avatar 负载均衡规则查询

查询服务的 Oceanus 和 MGW 负载均衡规则配置。

> **鉴权说明**：本 Skill 依赖 `mtsso-skills-official` 进行 SSO 鉴权。Token 获取方式请参考 [mtsso-skills-official](../mtsso-skills-official/SKILL.md)。

---

## 环境与域名

| 环境 | 域名 | audience |
|------|------|---------|
| 国内版（默认） | `https://avatar.vip.sankuai.com` | `c1e095b546` |
| 海外版 | `https://avatar.vip.keetapp.com` | `c1e095b546` |

> **Oceanus 七层规则查询例外**：Oceanus 接口仅国内部署，使用不同域名和 audience，详见下方"Oceanus 规则查询"章节。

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

---

## 环境枚举

`env` 参数的有效值：`prod` / `staging` / `test` / `dev`

**全环境列表**：`["prod", "staging", "test", "dev"]`

---

## 查询策略

### 查哪个系统？

| 用户意图 | 查询范围 |
|---------|---------|
| 明确说"Oceanus"或"域名规则"、"域名配置"、"七层规则" | 只查 Oceanus（海外不可用，直接告知） |
| 明确说"MGW"或"四层规则"、"VIP" | 只查 MGW（国内/海外均支持） |
| 说"负载均衡"、"负载均衡策略"、"流量策略"、"服务接入规则"，未指定具体系统 | **国内：同时查 Oceanus + MGW；海外：仅查 MGW** |

### 查哪些环境？

| 用户输入 | 处理方式 |
|---------|---------|
| 提供 appkey + 指定环境 | 直接查询该环境 |
| 只提供 appkey，未指定环境 | 循环查询全部 4 个环境，汇总每个环境的规则数量 |

---

## Oceanus 规则查询

> ⚠️ **海外环境不支持 Oceanus**：Oceanus 七层网关规则查询接口**仅在国内环境部署**，海外（`keetapp.com`）域名下无对应后端路由。
> 如用户请求查询海外服务的 Oceanus 规则，直接告知"海外 Avatar 不支持 Oceanus 七层规则查询，仅支持 MGW 四层规则查询"。

**Oceanus 专用域名与 audience（与其他接口不同）：**

| 参数 | 值 |
|------|---|
| 域名 | `https://avatar.mws.sankuai.com` |
| audience | `60921859` |

```bash
OCEANUS_BASE_URL="https://avatar.mws.sankuai.com"
oceanus_token=$(npx mtsso-moa-local-exchange --audience "60921859" | jq -r '.access_token')
```

### 接口

```
GET /api/v1/avatar/workflow/oceanus/{appkey}/site?appkey={appkey}&env={env}
```

### curl 示例

```bash
# 查询单个环境（注意使用 OCEANUS_BASE_URL 和 oceanus_token）
curl -s --max-time 10 -X GET \
  "${OCEANUS_BASE_URL}/api/v1/avatar/workflow/oceanus/${APPKEY}/site?appkey=${APPKEY}&env=${ENV}" \
  -H "Cookie: ssoid=${oceanus_token}; inf_ssoid=${oceanus_token}; yun_portal_ssoid=${oceanus_token}" \
  -H "X-Client: agent-curl" \
  -H "Content-Type: application/json"
```

### 全环境汇总示例

```bash
APPKEY="com.sankuai.avatar.web"
OCEANUS_BASE_URL="https://avatar.mws.sankuai.com"
oceanus_token=$(npx mtsso-moa-local-exchange --audience "60921859" | jq -r '.access_token')

for ENV in prod staging test dev; do
  RESULT=$(curl -s --max-time 10 -X GET \
    "${OCEANUS_BASE_URL}/api/v1/avatar/workflow/oceanus/${APPKEY}/site?appkey=${APPKEY}&env=${ENV}" \
    -H "Cookie: ssoid=${oceanus_token}; inf_ssoid=${oceanus_token}; yun_portal_ssoid=${oceanus_token}" \
    -H "X-Client: agent-curl" \
    -H "Content-Type: application/json")
  echo "=== ${ENV} ==="
  echo "$RESULT" | python3 -c "
import json,sys
d=json.load(sys.stdin)
rules=d.get('data',[])
print(f'规则数量: {len(rules) if isinstance(rules, list) else 0}')
"
done
```

### 返回字段说明

| 字段 | 说明 |
|------|------|
| `data` | 规则列表（数组） |
| `data[].site_name` | 站点名称 |
| `data[].domains` | 绑定的域名列表 |
| `data[].locations` | 路径列表 |
| `data[].env` | 环境 |
| `data[].status` | 规则状态（1=启用，2=禁用） |
| `data[].protocol_type` | 协议类型 |
| `data[].site_url` | Oceanus 控制台链接 |
| `code` | 0 表示成功 |

---

## MGW 规则查询

### 接口

```
GET /api/v2/avatar/mgw/vs?appkey={appkey}&env={env}&idcName=&az=&clusterName=&query=&page=1&pageSize=10
```

> `pageSize` 默认 10，如需查看更多规则可增大该值（如 100）。

### curl 示例

```bash
# 查询单个环境
curl -s --max-time 10 -X GET \
  "${AVATAR_BASE_URL}/api/v2/avatar/mgw/vs?appkey=${APPKEY}&env=${ENV}&idcName=&az=&clusterName=&query=&page=1&pageSize=10" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl" \
  -H "Content-Type: application/json"
```

### 全环境汇总示例

```bash
APPKEY="com.sankuai.avatar.develop"
for ENV in prod staging test dev; do
  RESULT=$(curl -s --max-time 10 -X GET \
    "${AVATAR_BASE_URL}/api/v2/avatar/mgw/vs?appkey=${APPKEY}&env=${ENV}&idcName=&az=&clusterName=&query=&page=1&pageSize=100" \
    -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
    -H "X-Client: agent-curl" \
    -H "Content-Type: application/json")
  echo "=== ${ENV} ==="
  echo "$RESULT" | python3 -c "
import json,sys
d=json.load(sys.stdin)
data=d.get('data',{})
total=data.get('totalCount',0) if isinstance(data,dict) else 0
items=data.get('items',[]) if isinstance(data,dict) else []
print(f'规则总数: {total}，本页: {len(items)}')
"
done
```

### 返回字段说明

| 字段 | 说明 |
|------|------|
| `data.totalCount` | 规则总数 |
| `data.totalPage` | 总页数 |
| `data.items` | 规则列表（注意是 `items`，不是 `list`） |
| `data.items[].vsName` | Virtual Server 名称 |
| `data.items[].vsEnv` | 环境 |
| `data.items[].clusterName` | 集群名称 |
| `data.items[].cluster.az` | 可用区 |
| `data.items[].cluster.idcName` | IDC 名称 |
| `data.items[].vip` | VIP 地址 |
| `data.items[].vport` | VIP 端口 |
| `data.items[].protocol` | 协议（TCP/UDP） |
| `data.items[].rsCount` | 后端 RS 数量 |
| `code` | 0 表示成功 |

---

## 结果展示规范

### 仅查询 appkey（全环境汇总）

```
📊 Appkey: com.sankuai.xxx.yyy  负载均衡规则汇总

【Oceanus 规则】
  prod:    X 条
  staging: X 条
  test:    X 条
  dev:     X 条
  合计:    X 条

【MGW 规则】
  prod:    X 条
  staging: X 条
  test:    X 条
  dev:     X 条
  合计:    X 条
```

### 查询指定环境

展示该环境下的规则列表，包含关键字段（站点/VS名称、状态、集群、IDC 等）。

---

## 错误处理

| 情况 | 处理方式 |
|------|---------|
| `code != 0` | 展示 `message` 字段内容 |
| 网络超时 | 提示用户重试，或检查网络连通性 |
| `data` 为空数组/null | 提示"该环境下暂无规则" |
| SSO Token 失效（401/403） | 提示用户重新获取 Token |

---

## 新增 MGW VS

### 查询可用机房/集群

新增 VS 前，先查询可用集群列表：

```
GET /api/v2/avatar/mgw/cluster?ipv6={ipv6}&network={network}&env={env}&appkey={appkey}
```

参数说明：
- `ipv6`：`no`（IPv4）或 `yes`（IPv6）
- `network`：`int`（内网）或 `ext`（外网）
- `env`：`prod` / `staging` / `test` / `dev`

> 若返回结果为空，提示用户无法继续，需调整参数后重试。

### 新增 VS 接口

```
POST /api/v2/avatar/workflow/flow/create/mgw_vs_add
Content-Type: application/json
```

### 请求参数

收集用户填写以下信息后组装 `input` 字段提交：

| 参数名 | 字段 | 必填 | 说明 |
|-------|------|------|------|
| 环境 | `env` | 是 | `prod` / `staging` / `test` / `dev` |
| vip 类型 | `vip` | 否 | 自动分配不传；指定 VIP 时传 `vip` 字段值 |
| VS IP 版本 | `version` | 否 | `4`（IPv4）或 `6`（IPv6）；指定 VIP 时无需填 |
| RS IP 版本 | `local_addr_gname` | 否 | VS IP 版本为 IPv6 时填：`laddr_group`（RS IPv4）或 `laddr6_group`（RS IPv6）；指定 VIP 时无需填 |
| 网络类型 | `net` | 是 | `int`（内网）或 `ext`（外网） |
| 选择 anycast 集群 | idc_clusters[].anycast | 是 | `yes` 或 `no`，影响集群查询接口筛选 |
| 机房/集群 | `idc_clusters` | 是 | 列表，每项含 `idc`、`cluster`、`anycast` |
| vport | `vports` | 是 | 端口列表（数组） |
| 协议类型 | `protocol` | 是 | `TCP` 或 `UDP` |
| 负载均衡算法 | `schedule` | 是 | `rr` / `wr` / `wlc` / `sh` |
| synproxy | `synproxy` | 是 | `enable` 或 `disable` |
| 连接闲置超时时间 | `establish_timeout` | 是 | TCP 默认 `3500`，UDP 默认 `90` |
| 健康检查周期 | `delay_loop` | 是 | 默认 `6` |
| 访问限制 | `default_acl_action` | 否 | `deny`（开启）或 `pass`（关闭） |
| VS 描述 | `service_name` | 否 | 默认空字符串 |
| 新增原因 | `reason` | 是 | 格式模板见下方 |

**reason**：直接使用用户填写的内容，无需强制格式。

### curl 示例

```bash
curl -s --max-time 30 -X POST \
  "${AVATAR_BASE_URL}/api/v2/avatar/workflow/flow/create/mgw_vs_add" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl" \
  -H "Content-Type: application/json" \
  -d '{
    "input": {
      "appkey": "'"${APPKEY}"'",
      "env": "'"${ENV}"'",
      "service_name": "",
      "reason": "【协议】：TCP\n【用途】：xxx\n【不能使用Oceanus的原因】xxx",
      "protocol": "TCP",
      "schedule": "rr",
      "synproxy": "disable",
      "establish_timeout": 3500,
      "delay_loop": 6,
      "vports": [8080],
      "rs": null,
      "version": 4,
      "net": "int",
      "idc_clusters": [
        {"idc": "HH", "cluster": "bj-ep-imgwcluster01", "anycast": "yes"}
      ]
    }
  }'
```

### 完整参数示例

**示例 1：自动分配、IPv4、内网、anycast 集群、TCP、rr 算法**
```json
{
  "input": {
    "appkey": "com.sankuai.xxx",
    "env": "test",
    "service_name": "",
    "reason": "【协议】：TCP\n【用途】：...\n【不能使用Oceanus的原因】...",
    "protocol": "TCP",
    "schedule": "rr",
    "synproxy": "disable",
    "establish_timeout": 3500,
    "delay_loop": 6,
    "vports": [2333],
    "rs": null,
    "version": 4,
    "net": "int",
    "idc_clusters": [{"idc": "HH", "cluster": "bj-ep-imgwcluster01", "anycast": "yes"}]
  }
}
```

**示例 2：自动分配、IPv6、RS IPv6、内网、anycast 集群、TCP、sh 算法**
```json
{
  "input": {
    "appkey": "com.sankuai.xxx",
    "env": "test",
    "service_name": "",
    "reason": "【协议】：TCP\n【用途】：...\n【不能使用Oceanus的原因】...",
    "protocol": "TCP",
    "schedule": "sh",
    "synproxy": "enable",
    "establish_timeout": 3500,
    "delay_loop": 6,
    "vports": [233, 2334],
    "rs": null,
    "version": 6,
    "net": "int",
    "idc_clusters": [{"idc": "HH", "cluster": "hh-ep-v6-imgwcluster", "anycast": "no"}],
    "local_addr_gname": "laddr6_group"
  }
}
```

**示例 3：指定 VIP**
```json
{
  "input": {
    "appkey": "com.sankuai.xxx",
    "env": "prod",
    "service_name": "",
    "reason": "【协议】：UDP\n【用途】：...\n【不能使用Oceanus的原因】...",
    "protocol": "UDP",
    "schedule": "wrr",
    "establish_timeout": 90,
    "delay_loop": 6,
    "vports": [2333],
    "default_acl_action": "deny",
    "rs": null,
    "vip": "1.1.1.1"
  }
}
```

### 返回说明

成功时 `code=0`，`data` 包含新建 VS 的信息。失败时展示 `message` 字段。

---

## 单独新增 RS（已有 VS）

在已有 VS 的情况下，向 VS 挂载新的 RS。

### 操作流程

**第一步：收集 RS 参数**

向用户收集以下信息：
- `appkey`（必填）
- `env`（必填）：prod / staging / test / dev
- 机器端口 `rport`（必填）
- 权重 `weight`（必填，默认 100）
- 协议 `protocol`（必填）：TCP / UDP
- 健康检查方式 `check_type`（必填）：TCP / ICMP / HTTP，默认 TCP
- 健康检查端口 `connect_port`（必填）
- sorry rs `is_sorry_rs`（必填）：默认 false
- 健康检查间隔 `delay_before_retry`（默认 3）
- 健康检查阈值 `ht_get_retry`（默认 3）
- 健康检查重试次数 `nb_get_retry`（默认 5）
- 健康检查超时 `connect_timeout`（默认 3）

> 参数收齐后，再查询 VS 列表和主机列表。

**第二步：确认目标 VS**

有两种方式，优先使用用户直接提供的 VS 信息：

- **用户已提供 VS**（如直接给出 vip+vport+protocol）：直接使用，跳过查询
- **用户未提供 VS**：调用 MGW VS 查询接口，展示列表供用户选择（支持多选）

```bash
curl -s --max-time 10 -X GET \
  "${AVATAR_BASE_URL}/api/v2/avatar/mgw/vs?appkey=${APPKEY}&env=${ENV}&page=1&pageSize=100" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl"
```

展示关键字段：`vsName`、`vip`、`vport`、`protocol`，由用户选择。

**第三步：查询主机列表**

调用主机查询接口，展示机器列表，由用户选择要挂载为 RS 的机器：

```bash
# POST /api/v2/avatar/host
{"appkey":"${APPKEY}","env":"${ENV}","requireNodeStatus":true,"page":1,"pageSize":20,"sortby":"ctime","sort":"desc"}
```

**第四步：提交新增 RS**

```
POST /api/v2/avatar/workflow/flow/create/mgw_rs_add
Content-Type: application/json
```

```bash
curl -s --max-time 30 -X POST \
  "${AVATAR_BASE_URL}/api/v2/avatar/workflow/flow/create/mgw_rs_add" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl" \
  -H "Content-Type: application/json" \
  -d '{...}'
```

### 完整请求参数示例

```json
{
  "input": {
    "appkey": "com.sankuai.avatar.develop",
    "env": "test",
    "rport": 8888,
    "weight": 100,
    "delay_before_retry": 3,
    "nb_get_retry": 5,
    "ht_get_retry": 3,
    "connect_timeout": 3,
    "is_sorry_rs": false,
    "protocol": "TCP",
    "check_type": "TCP",
    "connect_port": 8888,
    "rips": [
      {"ip": "10.101.189.17", "idc": "hlsc", "net_type": "IPv4", "env": "test"}
    ],
    "vs_list": [
      {"vip": "10.101.64.56", "vport": 1444, "protocol": "TCP"}
    ]
  }
}
```

字段说明：
- `rips`：从主机查询接口获取，每项含 `ip`、`idc`、`net_type`、`env`
- `vs_list`：从 VS 查询接口获取，每项含 `vip`、`vport`、`protocol`

### 返回与预警处理

成功时 `code=0`，返回 `data.id`（flowId）。若 `state=4`（预检预警），将警告内容展示给用户，**等用户确认后**再调用：

```bash
POST /api/v2/avatar/workflow/flow/check/{flowId}/confirm
```

---

## 新增 VS 同时新增 RS

新增 VS 时可在 `rs` 字段同时挂载 RS，需先查询主机列表获取机器信息。

### 查询主机列表

```
POST /api/v2/avatar/host
Content-Type: application/json
```

```json
{
  "appkey": "${APPKEY}",
  "env": "${ENV}",
  "requireNodeStatus": true,
  "page": 1,
  "pageSize": 10,
  "sortby": "ctime",
  "sort": "desc"
}
```

### RS 字段说明

| 参数名 | 字段 | 必填 | 说明 |
|-------|------|------|------|
| 机器端口 | `rport` | 是 | 1-65535 |
| 权重 | `weight` | 是 | 用户填写 |
| sorry rs | `is_sorry_rs` | 是 | `true` 或 `false` |
| 四层协议 | `protocol` | 是 | `TCP` 或 `UDP` |
| 健康检查方式 | `check_type` | 是 | `TCP` / `ICMP` / `HTTP` |
| 健康检查间隔时间 | `delay_before_retry` | 是 | 默认 `3` |
| 健康检查阈值 | `ht_get_retry` | 是 | 默认 `3` |
| 健康检查重试次数 | `nb_get_retry` | 是 | 默认 `5` |
| 健康检查超时时间 | `connect_timeout` | 是 | 默认 `3` |
| 健康检查端口 | `connect_port` | 是 | 用户填写 |
| 机器列表 | `rips` | 是 | 从主机查询接口获取，每项含 `ip`、`idc`、`net_type`、`env` |

### 新增 VS+RS 完整示例

```json
{
  "input": {
    "appkey": "com.sankuai.xxx",
    "env": "test",
    "service_name": "",
    "reason": "【协议】：TCP\n【用途】：...\n【不能使用Oceanus的原因】...",
    "protocol": "TCP",
    "schedule": "rr",
    "synproxy": "disable",
    "establish_timeout": 3500,
    "delay_loop": 6,
    "vports": [222],
    "version": 4,
    "net": "int",
    "idc_clusters": [{"idc": "HH", "cluster": "bj-ep-imgwcluster01", "anycast": "yes"}],
    "rs": {
      "rport": 222,
      "weight": 100,
      "delay_before_retry": 3,
      "nb_get_retry": 5,
      "ht_get_retry": 3,
      "connect_timeout": 3,
      "is_sorry_rs": false,
      "protocol": "TCP",
      "check_type": "TCP",
      "connect_port": 222,
      "rips": [
        {"ip": "10.101.189.17", "idc": "hlsc", "net_type": "IPv4", "env": "test"}
      ]
    }
  }
}
```

### 新增 VS 操作流程

**第一步：收集基本参数（对话询问用户）**

向用户收集以下信息，未提供则逐一询问：
- `appkey`（必填）
- `env`（必填）：prod / staging / test / dev
- 网络类型（必填）：内网（int）或 外网（ext）
- vport（必填）：端口列表
- 协议（必填）：TCP 或 UDP
- 负载均衡算法（必填）：rr / wr / wlc / sh，默认 rr
- synproxy（必填）：enable 或 disable，默认 disable
- VS IP 版本（可选）：IPv4 / IPv6 / 指定VIP
- VS 描述（可选）：默认空
- 新增原因（必填）：按模板填写

> 以上参数收齐后，再进行后续步骤，不要提前查询集群。

**第二步：查询可用机房/集群**

有了 appkey、env、网络类型、IP 版本后，调用集群查询接口：

```bash
curl -s --max-time 10 -X GET \
  "${AVATAR_BASE_URL}/api/v2/avatar/mgw/cluster?ipv6=${IPV6}&network=${NETWORK}&env=${ENV}&appkey=${APPKEY}" \
  -H "Cookie: ssoid=${user_access_token}; ..." \
  -H "X-Client: agent-curl"
```

将查询结果展示给用户，由用户选择机房/集群（支持多选）。若结果为空，提示调整参数后重试。

**第三步（可选）：查询主机列表**

若用户希望同时挂载 RS，调用主机查询接口获取 rips 列表（见"新增 VS 同时新增 RS"章节）。

**第四步：组装并提交**

组装请求体，调用 `POST /api/v2/avatar/workflow/flow/create/mgw_vs_add` 提交。

返回字段说明：
- `data.id`：流程 ID（flowId）
- `data.state`：流程状态，4 = 预检预警
- `data.checkList`：预检警告信息列表

**第五步：处理预检预警**

若返回 `state=4`（预检预警），将 `checkList` 中的警告信息展示给用户，**等待用户确认后**再调用确认接口：

```bash
curl -s --max-time 10 -X POST \
  "${AVATAR_BASE_URL}/api/v2/avatar/workflow/flow/check/${FLOW_ID}/confirm" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl" \
  -H "Content-Type: application/json"
```

> ⚠️ **禁止自动调用确认接口**，必须将预警内容告知用户并得到明确确认后才能执行。

确认成功后流程进入审核阶段，可通过流程查询接口跟踪进度。

---

## 新增 MGW 域名

### 操作流程

**第一步：收集基本参数**

向用户收集以下信息：
- `appkey`（必填）
- `env`（必填）：prod / staging / test / dev
- 网络类型 `net`（必填）：内网（`0`）或外网（`1`）
- 域名前缀（必填）：用户输入域名前缀，后缀根据 env + net 动态查询获取
- 线路 `line`（可选）：默认 `default`；自定义时填 `custom`，需配合 `lines` 字段
- 负责人 `owner`（必填）：格式 `姓名/mis`，如 `赵志凡/zhaozhifan02`。**默认自动从 SSO Token 中解析当前登录用户**，无需询问用户，解析方法见下方「自动获取当前用户」说明
- 功能描述 `description`（必填）
- 域名等级 `rank`（可选）：`core`（核心）或 `normal`（非核心）。**默认为 `core`（核心），用户未指定时直接使用默认值，无需询问**
- 上线时间 `onlinetime`（必填）：Unix 毫秒时间戳。用户若提供日期字符串（如 `2025-05-15` 或 `2025年5月15日`），需自动转换为毫秒时间戳（当天 00:00:00 UTC+8 对应的 Unix ms）
- 业务描述 `comment`（必填）：参考模板格式
- 安全描述链接 `selfexamlink`（必填）：必须是学城链接

**自动获取当前用户（owner 默认值）**

获取 SSO Token 后，Token 中第 3 个 `**` 分隔段（`Part[3]`）经 Base64 解码后为逗号分隔的用户信息，格式为：`empId,mis,中文名,邮箱,...`，从中提取 mis（第 2 列）和中文名（第 3 列），拼成 `中文名/mis` 格式作为 owner 默认值：

```bash
# 从 SSO Token 自动解析当前用户
tok=$(npx mtsso-moa-local-exchange --audience "c1e095b546" 2>/dev/null | jq -r '.access_token')
user_info=$(echo "$tok" | python3 -c "import sys,base64; tok=sys.stdin.read().strip(); parts=tok.split('**'); p=parts[3]+'='*(4-len(parts[3])%4); print(base64.urlsafe_b64decode(p).decode('utf-8','replace'))" 2>/dev/null)
# user_info 格式: empId,mis,中文名,邮箱,...
current_mis=$(echo "$user_info" | cut -d',' -f2)
current_name=$(echo "$user_info" | cut -d',' -f3)
current_owner="${current_name}/${current_mis}"
# 例: 赵志凡/zhaozhifan02
```

> 若解析失败（Token 格式异常），则回退到询问用户。

**第二步：查询可用域名后缀**

根据 env 和 net 查询可用的域名后缀列表（`net` 此接口用数字：内网=0，外网=1）：

```bash
curl -s --max-time 10 -X GET \
  "${AVATAR_BASE_URL}/api/v2/avatar/mgw/domain/allField?env=${ENV}&net=${NET_NUM}" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl" \
  -H "Content-Type: application/json"
```

将返回的后缀列表展示给用户，让用户选择所需后缀，拼成完整域名（如 `myservice.test.vip.sankuai.com`）。

**第三步：查询可用 VIP 列表**

> ⚠️ **VIP 不可跨会话复用**：每次新增域名都必须重新查询 VIP。以下任一情况变更时必须重新查询：appkey 变更、env 变更、内外网（net）变更。

根据 appkey、env、net 查询可绑定的 VIP 列表（`net` 此接口用字符串：内网=`int`，外网=`ext`）：

```bash
curl -s --max-time 10 -X GET \
  "${AVATAR_BASE_URL}/api/v2/avatar/mgw/domain/${APPKEY}/vs?net=${NET_STR}&env=${ENV}&appkey=${APPKEY}" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl" \
  -H "Content-Type: application/json"
```

> **注意**：`net` 参数在不同接口的格式不同：
> - `allField` 接口（查后缀）：`net=0`（内网）/ `net=1`（外网）
> - `domain/{appkey}/vs` 接口（查VIP）：`net=int`（内网）/ `net=ext`（外网）
> - 提交接口请求体：`net=0`（内网）/ `net=1`（外网）
>
> **prod 环境要求至少指定 2 个 VIP**（保证域名机房容灾能力）。

将 VIP 列表展示给用户，由用户选择要绑定的 VIP（支持多选）。

**第四步：展示完整参数清单并等待用户确认**

将所有参数以表格形式展示给用户，**等待用户明确确认后**再继续。格式如下：

| 参数 | 值 |
|------|-----|
| appkey | ... |
| env | ... |
| 网络类型 net | `0`（内网）/ `1`（外网） |
| 域名 | ... |
| 绑定 VIP | ... |
| 线路 line | ... |
| 负责人 owner | ... |
| 功能描述 description | ... |
| 域名等级 rank | ... |
| 上线时间 onlinetime | `{时间戳}`（{日期}） |
| 业务描述 comment | ... |
| 安全描述链接 selfexamlink | ... |

> ⚠️ **禁止在用户确认前执行任何提交或校验操作。**

**第六步：校验域名**

提交前先校验域名是否可用：

```bash
curl -s --max-time 10 -X GET \
  "${AVATAR_BASE_URL}/api/v1/avatar/workflow/check_mgw_domain_name?domainname=${DOMAIN}&env=${ENV}&net=${NET_NUM}&cert=${SUFFIX}" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl" \
  -H "Content-Type: application/json"
```

- `domainname`：完整域名，如 `myservice.test.vip.sankuai.com`
- `cert`：域名后缀，如 `vip.sankuai.com`
- 校验失败时展示原因，不继续提交

**第七步：提交新增域名**

```
POST /api/v2/avatar/workflow/flow/create/mgw_domain_add
Content-Type: application/json
```

```bash
curl -s --max-time 30 -X POST \
  "${AVATAR_BASE_URL}/api/v2/avatar/workflow/flow/create/mgw_domain_add" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl" \
  -H "Content-Type: application/json" \
  -d '{
    "input": {
      "appkey": "'"${APPKEY}"'",
      "domain": "'"${DOMAIN}"'",
      "env": "'"${ENV}"'",
      "net": '"${NET_NUM}"',
      "line": "default",
      "lines": [],
      "vips": '"${VIPS_JSON}"',
      "audit": {
        "comment": "'"${COMMENT}"'",
        "selfexamlink": "'"${SELFEXAMLINK}"'",
        "onlinetime": '"${ONLINETIME}"'
      },
      "operation": {
        "owner": "'"${OWNER}"'",
        "description": "'"${DESCRIPTION}"'",
        "rank": "'"${RANK}"'"
      }
    }
  }'
```

### 请求参数说明

| 参数 | 必填 | 说明 |
|------|------|------|
| `appkey` | Y | 服务 appkey |
| `env` | Y | 环境：prod / staging / test / dev |
| `net` | Y | 网络类型：内网=`0`，外网=`1` |
| `domain` | Y | 完整域名，由用户输入前缀 + 选择的后缀拼成 |
| `vips` | Y | VIP 数组，prod 环境至少 2 个 |
| `line` | N | 线路：`default`（默认）或 `custom`（自定义） |
| `lines` | N | 自定义线路列表，默认为空数组 `[]` |
| `audit.comment` | Y | 业务描述，参考模板：`功能简介: 测试环境地址: 其它信息:` |
| `audit.selfexamlink` | Y | 安全描述链接，必须是学城（km.sankuai.com）链接 |
| `audit.onlinetime` | Y | 预计上线时间（Unix 毫秒时间戳） |
| `operation.owner` | Y | 负责人，格式 `姓名/mis` |
| `operation.description` | Y | 功能描述 |
| `operation.rank` | Y | 域名等级：`core`（核心）/ `normal`（非核心） |

### 完整请求示例

```json
{
  "input": {
    "appkey": "com.sankuai.avatar.develop",
    "domain": "abnerzhao.test.vip.sankuai.com",
    "env": "test",
    "net": 0,
    "line": "default",
    "lines": [],
    "vips": ["10.101.64.56"],
    "audit": {
      "comment": "参考模板 功能简介: 测试环境地址: 测试账号信息(敏感可私戳审计人员): 其它有助于审计的项目信息: 使用技术:",
      "selfexamlink": "https://km.sankuai.com/collabpage/2762367402",
      "onlinetime": 1778774400000
    },
    "operation": {
      "owner": "赵志凡/zhaozhifan02",
      "description": "测试服务描述",
      "rank": "core"
    }
  }
}
```

### 返回说明

成功时 `code=0`，`data` 包含新建域名的流程信息（`data.id` 为 flowId）。失败时展示 `message` 字段内容。

---

## 暂不支持的场景

**海外 MGW 域名申请**：当用户提到海外 MGW 域名申请时，告知"海外 MGW 域名申请暂不支持，请前往国内 Avatar 平台（avatar.mws.sankuai.com）操作"，不要尝试调用任何接口。