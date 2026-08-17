---
name: avatar-appkey-create
description: Avatar 平台新增服务（Appkey）子 Skill。支持交互式申请新服务，包括：选择应用、选择服务树节点、判断前后端类型、智能推荐表单参数、填写服务信息，最终提交新增服务申请。支持国内版和海外版。触发条件：用户提到新增服务、申请 Appkey、创建服务等。

metadata:
  skillhub.creator: ""
  skillhub.version: "V2"

skill-dependencies:
  mtsso-skills-official:
    audience:
      - "c1e095b546"   # Avatar 接口，域名 avatar.vip.sankuai.com（Cookie 鉴权）
---

# Avatar 新增服务（Appkey）

通过 curl 直接调用 Avatar REST 接口完成新增服务申请。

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

**若无法从上下文推断是国内还是海外，必须主动询问用户：**

> 请问您是要申请**国内服务**还是**海外（Keeta）服务**？

在执行命令前，先确定 `AVATAR_BASE_URL`：

```bash
# 国内版（默认）
AVATAR_BASE_URL="https://avatar.vip.sankuai.com"

# 海外版（用户提到"海外"、"境外"、"Keeta"、"Keetapp" 等关键字时使用）
AVATAR_BASE_URL="https://avatar.vip.keetapp.com"
```

流程详情链接也需对应区分：
- 国内：`https://avatar.mws.sankuai.com/v2/service/workflow/detail?flowId={uuid}`
- 海外：`https://avatar.mws.keetapp.com/v2/service/workflow/detail?flowId={uuid}`

---



## 两种申请方式

### 方式一：常规新增

用户从零开始创建，通过交互式向导逐步填写所有字段。

### 方式二：克隆已有服务

用户明确指定要**参照/克隆某个已有服务**来申请新服务。此时通过查询原服务的详情，自动填充大部分字段，减少用户输入。

**触发条件：** 用户提到以下意图时使用克隆方式：
- "参照 xxx 服务创建一个新服务"
- "克隆 xxx 服务"
- "按照 xxx 的配置新建一个服务"
- "复制 xxx 服务的配置来申请"

**克隆流程：**

1. **查询原服务详情** — 调用 `/api/v2/avatar/appkey/{appkey}/detail` 获取原服务完整信息
2. **用户提供必填字段** — 服务名（`soasrv`）和服务描述（`comment`）**必须由用户提供**，不从原服务复制。模块名（`soamod`）可选，用户可提供也可留空。服务中文名（`name`）也建议用户重新提供
3. **自动填充其余字段** — 从原服务详情中提取以下字段并自动填入：
   - `soaapp`（应用名）
   - `rank`（服务等级）
   - `bg`（业务组，取自原服务的服务树节点 `tree.bg`）
   - `pdl_key`（服务树节点，取自原服务的 `tree.pdl.key`）
   - `rd_admin`（研发负责人，取自 `rdAdmin[].loginName`，逗号分隔）
   - `ep_admin`（测试负责人，取自 `epAdmin[].loginName`，逗号分隔）
   - `srv_type`（服务类型，取自 `serviceType`）
   - `container_type`（容器类型，取自 `containerType`）
   - `frontend_type`（前端类型，取自 `frontendType`，可能为空）
   - `stateful`（是否有状态）
   - `is_elastic`（弹性伸缩，后端无状态默认 `true`）
   - `tags`（服务标签）
   - `categories`（服务分类）
   - `frameworks`（技术框架）
   - `repository`（Git 仓库地址，取自 `gitRepository`，用户可修改）
4. **生成 Appkey 预览** — 使用 `/api/v2/avatar/appkey/generate` 生成完整 Appkey
5. **展示并确认** — 向用户展示完整表单（标注哪些字段是从原服务复制的），用户确认/修改后提交

**克隆方式的查询原服务示例：**

```bash
curl -s --max-time 10 -X GET "${AVATAR_BASE_URL}/api/v2/avatar/appkey/{appkey}/detail" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl"
```

**字段映射关系（原服务详情 → 新增服务请求）：**

| 原服务详情字段 | 新增服务请求字段 | 说明 |
|---------------|-----------------|------|
| `soaapp` | `soaapp` | 应用名，直接复制 |
| `tree.pdl.key` | `pdl_key` | 服务树节点 |
| `tree.bg` | `bg` | 业务组 |
| `rank` | `rank` | 服务等级（注意可能是中文如"核心服务"，需转换为接口要求的值） |
| `rdAdmin[].loginName` | `rd_admin` | 逗号分隔 |
| `epAdmin[].loginName` | `ep_admin` | 逗号分隔 |
| `serviceType` | `srv_type` | 如 `Code: Java` |
| `containerType` | `container_type` | 如 `mt-mjdk17` |
| `frontendType` | `frontend_type` | 前端类型，可能为空 |
| `stateful` | `stateful` | 是否有状态 |
| `tags` | `tags` | 标签数组 |
| `categories` | `categories` | 分类数组 |
| `frameworks` | `frameworks` | 框架数组 |
| `gitRepository` | `repository` | 用户可修改 |
| _(用户输入)_ | `soamod` | **可选**，用户可提供也可留空 |
| _(用户输入)_ | `srv` | **必须用户提供** |
| _(用户输入)_ | `comment` | **必须用户提供** |
| _(用户输入)_ | `name` | **建议用户提供** |

> ⚠️ 提交接口与常规新增完全相同（步骤十），固定值字段（`soacop`、`source`、`route_group`、`is_bought_external`、`risk_level`）同样适用。

---

## 交互流程设计（常规新增）

常规新增服务采用**交互式向导**，引导用户逐步填写：

1. **选择应用** → 查询可选应用，用户搜索/选择
2. **选择服务树节点** → 根据应用查询推荐节点，按环境过滤排序
3. **填写服务名（+ 可选模块名）** → 生成 Appkey 预览
4. **判断前后端类型** → 根据同应用下已有服务判断，用户确认
5. **智能推荐表单参数** → 参考同应用下类似服务，用户确认/修改
6. **补充必填字段** → repository（前端/后端服务必填，其他类型选填）、stateful_reason、elastic_reason 等
7. **确认并提交** → 生成最终 JSON，用户确认后 POST 提交

---

## 步骤一：选择应用

### 接口：查询可选应用

```bash
curl -s --max-time 10 -X GET "${AVATAR_BASE_URL}/api/v2/avatar/application/applyAppkey" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl" \
  -G \
  --data-urlencode "query={keyword}"   # 可选，不传返回推荐列表
```

### 参数说明

| 参数 | 必填 | 说明 |
|------|------|------|
| `query` | 否 | 模糊搜索关键字，不传返回用户最近访问的推荐应用 |

### 返回字段

| 字段 | 说明 |
|------|------|
| `id` | 应用 ID |
| `applicationName` | 应用英文名 |
| `applicationChName` | 应用中文名 |
| `adminName/adminMis` | 应用负责人 |
| `billingUnitName` | 计费单元 |

### 展示格式

```
共找到 {totalCount} 个应用：

  1. Avatar（阿凡达服务运维平台）
     负责人：王俊峰 | 计费单元：技术工程及基础数据平台/服务运维/运维管理平台

  2. AvatarTestApp
     负责人：赵志凡 | 计费单元：物理机

请选择应用编号（或输入 0 搜索）：
```

---

## 步骤二：选择服务树节点（PDL）

### 接口：查询推荐服务树节点

```bash
curl -s --max-time 10 -X GET "${AVATAR_BASE_URL}/api/v2/avatar/appkeyTree/pdl/recommend" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl" \
  -G \
  --data-urlencode "applicationName={applicationName}"
```

### 返回字段

| 字段 | 说明 |
|------|------|
| `pdl` | 服务树节点路径（如 `dianping.tbd.change`） |
| `count` | 该应用下已有多少服务挂载在此节点 |
| `businessGroup` | 所属业务组（用于 `bg` 字段） |

### 过滤规则

**国内服务**：过滤掉 `pdl` 以 `keetapp.` 开头的节点，剩余按 `count` 降序排列

### 展示格式

```
推荐挂载的服务树节点（已过滤海外节点，按已有服务数排序）：

  1. dianping.tbd.change（已有 9 个服务）
     业务组：服务运维部

  2. dianping.tbd.tools（已有 2 个服务）
     业务组：服务运维部

请选择节点编号：
```

---

## 步骤三：填写服务名（+ 可选模块名），生成 Appkey 预览

### 用户输入

| 字段 | 必填 | 说明 | 示例 |
|------|------|------|------|
| `module` | 否 | 模块名，可留空 | `workflow` |
| `service` | 是 | 服务名 | `server` |

### 接口：生成完整 Appkey

```bash
curl -s --max-time 10 -X GET "${AVATAR_BASE_URL}/api/v2/avatar/appkey/generate" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl" \
  -G \
  --data-urlencode "soaapp={applicationName}" \
  --data-urlencode "soamod={module}" \
  --data-urlencode "srv={service}" \
  --data-urlencode "soacop=sankuai" \
  --data-urlencode "key={pdl}"
```

### 返回字段

| 字段 | 说明 |
|------|------|
| `appkey` | 生成的完整 Appkey |
| `opAdmin[]` | 默认运维负责人列表 |

### 展示格式

```
Appkey 预览：

  com.sankuai.avatar.workflow.server

是否确认使用此 Appkey？
```

---

## 步骤四：判断前后端类型

### 接口：查询同应用下已有服务

```bash
curl -s --max-time 10 -X GET "${AVATAR_BASE_URL}/api/v2/avatar/appkey?application={applicationName}&page=1&pageSize=50" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl"
```

### 判断逻辑

1. 从同应用服务中，找 `appkey` 后缀与本次申请的模块名+服务名相似的
2. 检查该服务的 `frontendType` 字段：
   - 非空 → **前端服务**
   - 空 → **后端服务**
3. 若无法判断，结合模块名/服务名关键字辅助判断：
   - 前端关键字：`h5`、`static`、`ios`、`android`、`front`、`mobile`、`ui`、`fe`、`web`、`bff`、`spa`
   - 后端关键字：`server`、`service`、`api`、`rpc`、`worker`、`job`、`proxy`、`backend`

### 用户确认

> 根据你填写的服务名 `web` 以及同应用下类似服务情况，我判断这是一个 **前端服务**，请确认是否正确？
>
> 1. 是前端服务  2. 是后端服务  3. 不确定

---

## 步骤五：查询可选技术栈（前后端区分）

### 接口：查询语言/容器类型

```bash
curl -s --max-time 10 -X GET "${AVATAR_BASE_URL}/api/v2/avatar/appkey/containerType?source=add" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl"
```

### 数据结构

**前端服务**（外层 `key=FE`）：
- `srv_type` = `FE: {soft.key}`（如 `FE: JavaScript`）
- `frontend_type` = 内层 item.key（如 `Web`、`Mobile`、`Miniprogram`）
- `container_type` = soft.val（如 `JavaScript`、`TypeScript`）

**后端服务**（外层 `key=Code`）：
- `srv_type` = item.key（如 `Code: Java`、`Code: Python`）
- `container_type` = soft.val（如 `mt-mjdk17`【推荐】、`python36`）

### 智能推荐

从同应用下同类型服务中，参考 `serviceType`、`container_type`、`frontendType` 字段推荐：
- Java 默认推荐 `MJDK17【推荐】`
- C++ 默认推荐 `MJDK8【推荐】`

---

## 步骤六：查询其他可选标签

### 接口列表

```bash
# 服务标签
GET /api/v2/avatar/appkey/tags

# 服务分类
GET /api/v2/avatar/appkey/categories

# 技术框架
GET /api/v2/avatar/appkey/frameworks
```

### 取值说明

| 字段 | 取值来源 | 是否必填 |
|------|---------|---------|
| `tags` | 接口返回的 `name` 字段，多选 | 否 |
| `categories` | `用户端/商家端/骑手端/司机端/站长端/运营端/数据端/基础服务/异步任务/纯静态` | 否 |
| `frameworks` | 接口返回的 `name` 字段，多选 | 否 |

参考同应用下类似服务的值进行推荐。

---

## 步骤七：前端 Web 服务 - 选择托管集群（可选）

仅当判断为**前端服务且 `frontend_type=Web`** 时，可配置静态资源托管。

### 接口：查询 Web 静态托管集群

```bash
curl -s --max-time 10 -X GET "${AVATAR_BASE_URL}/api/v2/avatar/appkey/webstatic/cluster" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl"
```

### 选择规则

- `prod` 和 `test` 环境**必须各选一个**集群
- 过滤掉 `disabled=true` 的集群
- 优先推荐 name 含「推荐」的集群
- 需用户提供预估 QPS

### 数据结构

```json
{
  "env": "prod",
  "cluster_appkey": "com.sankuai.apigw.fetc.generale",
  "region": "bj",
  "qps": 1000
}
```

---

## 步骤八：智能推荐表单参数汇总

基于同应用下类似服务，推荐以下字段：

| 字段 | 推荐来源 | 用户操作 |
|------|---------|---------|
| `rank` | 同应用服务的 `rank` | 确认或修改 |
| `name` | AI 根据应用+模块+服务名生成 | 确认或修改 |
| `comment` | AI 根据应用定位生成 | 确认或修改 |
| `rd_admin` | 同应用服务的 `rdAdmin[].loginName` | 选择或填写 |
| `ep_admin` | 同应用服务的 `epAdmin[].loginName` | 选择或填写 |
| `srv_type` | 同类型服务的 `serviceType` | 确认或修改 |
| `container_type` | 对应技术栈的容器版本 | 确认或修改 |
| `frontend_type` | 同类型服务的 `frontendType` | 确认或修改 |
| `stateful` | 同类型服务的 `stateful` | 确认 |
| `is_elastic` | 后端无状态默认 `true` | 确认或关闭 |
| `tags` | 同应用服务的 `tags` | 可选 |
| `categories` | 同应用服务的 `categories` | 可选 |
| `frameworks` | 同语言服务的框架 | 可选 |

---

## 步骤九：处理条件必填字段

### repository（Git 仓库地址）

| 服务类型 | 是否必填 |
|---------|---------|
| 前端服务（`srv_type` 以 `FE:` 开头） | **必填** |
| 后端服务（`srv_type` 以 `Code:` 开头） | **必填** |
| 其他类型（`Other: Other` 等） | **选填**，可不填 |

> 向用户收集此字段时，需根据服务类型判断是否强制要求。

---

### stateful = true 时

**`stateful_reason`** 必填，向用户询问：
> 请说明该服务为有状态服务的原因（如：需要保存用户会话状态、依赖本地存储等）：

### is_elastic = false 时（用户主动关闭弹性）

**`elastic_refuse_reason`** 必填，可选值：
- `MVP演练服务`
- `不使用Hulk机器`
- `其他`

选择「其他」时，**`self_refuse_reason`** 必填，向用户询问具体原因。

---

## 步骤十：确认并提交

整个提交流程分为**两个阶段**：先展示表单让用户确认 → 调用 create 接口创建工单并获取预检结果 → 用户再次确认 → 调用 confirm 接口正式提交。

---

### 阶段一：展示表单，用户第一次确认

在调用任何接口之前，**必须先将完整表单展示给用户确认**：

```
请确认以下新增服务信息：

  Appkey（预览）: com.sankuai.avatar.workflow.server
  中文名: 阿凡达工作流服务
  描述: 提供工作流编排能力
  服务树节点: dianping.tbd.change
  类型: 后端服务
  技术栈: Code: Java / mt-mjdk17
  服务等级: 核心服务
  有状态: 否
  弹性伸缩: 是
  负责人: zhaozhifan02
  研发负责人: qiusiming, lizhenglin02
  EP负责人: qiusiming, liuxiao16
  Git仓库: http://git.sankuai.com/avatar/workflow.git

确认提交？(yes/no)
```

用户确认后，再调用 create 接口。

---

### 阶段二：调用 create 接口，获取预检结果

```bash
curl -s --max-time 60 -X POST "${AVATAR_BASE_URL}/api/v2/avatar/workflow/flow/create/add_service" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl" \
  -H "Content-Type: application/json" \
  -d '{
    "input": {
      "srv": "{service}",
      "soacop": "sankuai",
      "soamod": "{module}",
      "soaapp": "{applicationName}",
      "rank": "{rank}",
      "bg": "{businessGroup}",
      "pdl_key": "{pdl}",
      "name": "{name}",
      "comment": "{comment}",
      "owner": "{current_user_mis}",
      "rd_admin": "{rd_admin}",
      "ep_admin": "{ep_admin}",
      "srv_type": "{srv_type}",
      "frontend_type": "{frontend_type}",
      "container_type": "{container_type}",
      "repository": "{repository}",   // 前端/后端服务必填；Other 类型选填，不填时可省略此字段
      "stateful": {true/false},
      "stateful_reason": "{reason_if_stateful}",
      "is_bought_external": "FALSE",
      "route_group": "samecity",
      "is_elastic": {true/false/不传},
      "elastic_refuse_reason": "{reason_if_not_elastic}",
      "self_refuse_reason": "{reason_if_other}",
      "govern_model": "{AUTO_FAILOVER/AUTO_BALANCING/MANUAL_CONTROL}",
      "risk_level": "{未定义/C-1/C-2/C-3/C-4}",
      "source": "avatar",
      "tags": ["..."],
      "categories": ["..."],
      "frameworks": ["..."],
      "webstatic_resource": [
        {"env": "prod", "cluster_appkey": "...", "region": "bj", "qps": 1000}
      ]
    }
  }'
```

### create 接口返回字段

返回在 `.data` 下：

| 字段 | 说明 | 示例 |
|------|------|------|
| `id` | 工单 ID（数字，用于 confirm 接口） | `10608985` |
| `uuid` | 工单 UUID（用于生成详情链接） | `0783b8b7-...` |
| `state` | 当前状态码 | `4` |
| `stateName` | 当前状态名 | `预检预警` |
| `checkList` | 预检结果列表 | 见下 |

**`checkList` 每项结构：**

| 字段 | 说明 | 值 |
|------|------|-----|
| `type` | 级别 | `warning`（警告，可继续）/ `error`（阻断，必须修正） |
| `msg` | 预检信息内容 | — |

> ⚠️ 若 `checkList` 中存在 `type=error` 的项，**禁止调用 confirm**，需将错误内容展示给用户，引导其修正后重新申请。

---

### 阶段三：展示预检结果，用户第二次确认

将 `checkList` 中的所有预检信息展示给用户，并再次询问是否确认提交：

```
✅ 工单已预创建，以下是预检结果：

  ⚠️ 服务名 com.sankuai.avatar.workflow.server 已被其他团队使用，请确认是否冲突
  ⚠️ 当前应用下已有同名模块，请确认服务名唯一性

是否确认提交申请？(yes/no)
```

若预检通过（无 error 且用户确认），进入阶段四；若用户取消，告知工单已创建但未提交，并提供流程详情链接（见下）。

---

### 阶段四：调用 confirm 接口正式提交

```bash
curl -s --max-time 60 -X POST "${AVATAR_BASE_URL}/api/v2/avatar/workflow/flow/check/{flowId}/confirm" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl"
```

| 参数 | 位置 | 说明 |
|------|------|------|
| `flowId` | path | create 接口返回的 `.data.id`（数字） |

> 无需 body。

### confirm 后的提示

confirm 成功后，告知用户：

```
🎉 新增服务申请已提交！

申请已进入审批流程，需经过相关负责人人工审批后才会正式创建服务。

流程详情：https://avatar.mws.sankuai.com/v2/service/workflow/detail?flowId={flow_uuid}
（flow_uuid 取 create 接口返回的 .data.uuid）

如需查询审批进度，可使用流程查询功能（avatar-flow.md）；
审批、驳回、催审等操作建议直接前往 Avatar 平台流程详情页处理。
```

### 完整交互流程总结

1. **阶段一**：展示完整表单 → 用户确认
2. **阶段二**：调用 create 接口 → 获得 `flowId` + `checkList`
3. **阶段三**：展示预检结果 → 用户再次确认（有 error 则中止）
4. **阶段四**：调用 confirm 接口 → 提示"已提交，仍需人工审批"，附流程详情链接

---

## 固定值字段速查

| 字段 | 固定值 | 说明 |
|------|--------|------|
| `soacop` | `sankuai` | 国内固定 |
| `source` | `avatar` | 来源固定 |
| `route_group` | `samecity` | 路由策略固定 |
| `is_bought_external` | `FALSE` | 默认自研 |
| `risk_level` | `未定义` | 默认安全等级 |

---

## 废弃/不传字段

| 字段 | 处理方式 |
|------|---------|
| `tenant` | 废弃，不传 |
| `bind_relationship` | 仅克隆服务时传，普通新增不传 |
| `is_elastic` | 非后端无状态服务时不传 |
| `govern_model` | 非后端无状态服务时不传 |
| `webstatic_resource` | 非前端 Web 服务时不传 |
