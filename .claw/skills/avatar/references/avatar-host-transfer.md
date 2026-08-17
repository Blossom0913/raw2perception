---
name: avatar-host-transfer
description: Avatar 平台主机迁移子 Skill。支持在服务内发起主机迁移申请，用于机器配置调整、机器 SET/LiteSet 调整、业务分组调整等场景。当用户提到：迁移机器、机器迁移、调整 SET、调整 LiteSet、调整业务分组、机器配置调整、换机器规格等时激活。

metadata:
  skillhub.creator: ""
  skillhub.version: "V2"

skill-dependencies:
  mtsso-skills-official:
    audience:
      - "c1e095b546"   # Avatar 接口，域名 avatar.vip.sankuai.com（Cookie 鉴权）
---

# Avatar 主机迁移

通过 curl 直接调用 Avatar REST 接口完成主机迁移相关操作。

> **鉴权说明**：本 Skill 依赖 `mtsso-skills-official` 进行 SSO 鉴权。Token 获取方式请参考 [mtsso-skills-official](../mtsso-skills-official/SKILL.md)。

---

## 环境与域名

| 环境 | 域名 |
|------|------|
| 国内版（默认） | `https://avatar.vip.sankuai.com` |
| 海外版 | `https://avatar.vip.keetapp.com` |

**判断规则：** 用户提问中包含以下任意关键字时，使用海外版域名；否则默认国内版：

> 海外、境外、Keeta、Keetapp、keetapp、overseas

---



## 迁移场景说明

主机迁移主要适用于以下场景：

| 场景 | 说明 |
|------|------|
| **机器配置调整** | 更换机器的 CPU、内存、磁盘等规格配置 |
| **SET/LiteSet 调整** | 将机器从一个 SET/LiteSet 单元迁移到另一个 |
| **业务分组调整** | 将机器从一个业务分组（grouptags）迁移到另一个 |

> 迁移操作属于**写操作**，执行前**必须向用户确认**所有关键参数，用户明确同意后才能发起请求。

---

## 前置：查询服务主机列表（选择待迁移机器）

迁移前需先查询服务下的主机列表，让用户选择待迁移的机器。主机查询功能参见 **avatar-host.md** 子 Skill。

关键信息：
- `hostName`：主机名（迁移接口的核心入参）
- `ip`：IP 地址（展示给用户确认）
- `cell`：当前所属 SET/LiteSet 单元
- `grouptags`：当前所属业务分组
- `cpu` / `mem`：当前机器规格（用于相似性分组）

### 机器选择推荐策略

迁移支持同时选择多台机器（同一工单处理）。建议引导用户优先选择**具有相似性**的机器一起迁移，避免混合迁移带来的配置不一致风险。

相似性判断维度（按优先级）：

| 维度 | 说明 | 示例 |
|------|------|------|
| **SET/LiteSet 单元相同** | 同属一个 SET 的机器，迁移目标通常一致 | 同在 `gray-release-xxx` SET 下的机器 |
| **业务分组相同** | 同属一个 grouptags 的机器 | 同在 `La:nibpp-food` 分组下的机器 |
| **规格相同** | CPU + 内存配置完全一致的机器 | 均为 `4核 8G` 的机器 |

**展示建议：** 查到主机列表后，主动按上述维度对机器分组展示，并提示用户可以按组批量选择，例如：

```
当前服务主机分布（共 8 台）：

📦 SET 主干道（5 台）
  hostname-001  10.0.0.1  4核/8G  怀来东园
  hostname-002  10.0.0.2  4核/8G  怀来东园
  hostname-003  10.0.0.3  4核/8G  怀来沙城
  hostname-004  10.0.0.4  2核/4G  怀来沙城
  hostname-005  10.0.0.5  2核/4G  怀来一区

📦 SET gray-release-xxx（3 台）
  hostname-006  10.0.0.6  4核/8G  怀来东园
  hostname-007  10.0.0.7  4核/8G  怀来东园
  hostname-008  10.0.0.8  4核/8G  怀来沙城

建议选择同一 SET 或相同规格的机器一起迁移。请告知需要迁移哪些机器？
```

> 若用户提供的是 IP 地址，通过 avatar-host.md 中的 IP 反查接口转换为 hostName 后再使用。

---

## 前置：查询迁移可选配置项（cell 和 grouptags）

迁移前需引导用户选择目标 SET/LiteSet 单元和业务分组，通过 **host/title 接口**一次性获取两者。

```bash
curl -s --max-time 10 -X GET "${AVATAR_BASE_URL}/api/v2/avatar/host/title?appkey={appkey}&env={env}&requireNodeStatus=true" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl"
```

| 参数 | 位置 | 必填 | 说明 |
|------|------|------|------|
| `appkey` | query | ✅ | 目标服务唯一标识 |
| `env` | query | ✅ | 目标环境：`prod` / `staging` / `test` / `dev` |
| `requireNodeStatus` | query | 否 | 填 `true` 可获取更完整的节点状态信息 |

从响应的 `.data` 字段中提取：

| 字段 | 说明 | 示例 |
|------|------|------|
| `data.cell` | 可选 SET/LiteSet 单元列表 | `[{"text":"主干道(12)","value":"-"}, {"text":"gray-release-xxx(1)","value":"gray-release-xxx"}]` |
| `data.grouptags` | 可选业务分组列表 | `[{"text":"grp-xxx(3)","value":"grp-xxx"}]` |

- `text`：展示给用户的名称（含括号内当前实例数量）
- `value`：迁移时实际传入的标识
  - `cell`：主干道的 `value` 为 `"-"`，其余为具体 SET/LiteSet 单元名
  - `grouptags`：默认分组的 `value` 也为 `"-"`，其余为 `"La:xxx"` 格式

> - `cell` 为空数组 → 该服务未配置 SET/LiteSet，迁移时无需选择此项
> - `grouptags` 为空数组 → 该服务无业务分组，迁移时无需选择此项

---

## 前置：查询迁移参数可选项

与扩容场景完全一致，使用相同的两个接口：

- **channel 接口**（查询供应商、机器类型、集群、地域、机房、`templateName`）→ 参见 avatar-host-scale.md「前置：查询供应商与机器选项」
- **params 接口**（查询架构、CPU、内存、磁盘、OS、网卡类型等可选值范围）→ 参见 avatar-host-scale.md「前置：查询机器参数可选项」

> **调用时机：** 仅当用户的迁移目的涉及**规格变更**时才需调用。若用户只是调整 SET/分组而不变更规格，直接沿用原机器配置，无需调用这两个接口。

---

## 功能：发起主机迁移申请

> ⚠️ **此操作会立即在 Avatar 平台创建真实迁移工单**，调用接口前必须将所有准备使用的参数完整展示给用户确认，用户明确同意后才能发起请求。

**调用前参数确认示例（展示给用户）：**
```
即将发起迁移，请确认以下参数：

服务：com.sankuai.xxx.service
待迁移主机（共 2 台）：
  - hostname-001 (10.0.0.1)
  - hostname-002 (10.0.0.2)
迁移原因：调整 SET 单元

目标配置：
  SET/LiteSet：gray-release-xxx（灰度发布 SET）
  业务分组：默认分组

迁移后机器规格：
  供应商：HULK（容器）
  CPU：4 核 / 内存：8 GB / 磁盘：60 GB
  操作系统：centos7
  地域：怀来（cnhl）

发布方式：无需发布

确认发起迁移？
```

> 用户确认后再调用创建接口。如用户有任何修改需求，先更新对应参数再重新确认。

### 创建迁移工单

```bash
curl -s --max-time 60 -X POST "${AVATAR_BASE_URL}/api/v2/avatar/workflow/flow/create/service_transfer" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "Content-Type: application/json" \
  -H "X-Client: agent-curl" \
  -d '{
    "input": {
      "appkey":          "{appkey}",
      "env":             "{env}",
      "comment":         "{comment}",
      "channel":         "{channel}",
      "cluster":         "{cluster}",
      "hulkResourceType": {hulkResourceType},
      "cpu":             {cpu},
      "mem":             {mem},
      "disk":            {disk},
      "os":              "{os}",
      "region":          "{region}",
      "arch":            "x86",
      "nicType":         "common_nic",
      "nic_type":        "common_nic",
      "disk_type":       "system",
      "cell":            "{targetCell}",
      "grouptags":       "{targetGrouptags}",
      "template_name":   "{templateName}",
      "schema":          "advanced",
      "deploy":          false,
      "appointOffline":  false,
      "appointOfflineTime": "",
      "ebs_uuids":       [],
      "idcs":            [],
      "hosts": [
        {"name": "{hostName1}", "ip_lan": "{ip1}"},
        {"name": "{hostName2}", "ip_lan": "{ip2}"}
      ]
    }
  }'
```

#### 请求参数说明

**① 用户必须提供：**

| 参数 | 说明 | 可选值 |
|------|------|--------|
| `appkey` | 目标服务唯一标识 | — |
| `env` | 迁移目标环境 | `prod` / `staging` / `test` / `dev` |
| `comment` | 迁移原因（显示在工单上） | — |
| `hosts` | 待迁移主机列表，每项含 `name`（主机名）和 `ip_lan`（内网 IP） | — |

> ⚠️ `env` 必须明确向用户确认，不得默认填 `prod`。

**② 用户可选（从前置 title 接口获取选项后让用户选）：**

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `cell` | `""` | 目标 SET/LiteSet 单元；主干道或无 SET 传 `""`，其余传对应 `value` |
| `grouptags` | `""` | 目标业务分组；无分组或默认分组传 `""`，其余传对应 `value`（如 `"La:nibpp-food"`） |

> 迁移场景下，`cell` / `grouptags` 代表迁移**后**机器所属的目标单元/分组。若用户只是调整机器规格而不变更归属，保持与原机器一致即可。

**③ 迁移后机器配置（继承扩容参数，从推荐配置接口或用户指定获取）：**

| 参数 | 说明 | 来源 |
|------|------|------|
| `channel` | 供应商编码 | 从 channel 接口获取，或沿用原机器配置 |
| `cluster` | 集群编码 | 从 channel 接口获取，或沿用原机器配置 |
| `template_name` | 模板名称 | 从 channel 接口获取（如 `HULK-ONLINE`） |
| `hulkResourceType` | 机器套餐 ID | 从推荐配置接口获取，或用户指定 |
| `cpu` | CPU 核数 | 从推荐配置接口获取，或用户指定 |
| `mem` | 内存（GB） | 从推荐配置接口获取，或用户指定 |
| `disk` | 磁盘（GB） | 从推荐配置接口获取，或用户指定 |
| `os` | 操作系统 | 从推荐配置接口获取，或用户指定 |
| `region` | 地域编码 | 从推荐配置接口获取，或用户指定 |

> **配置获取策略：**
> - 若用户目的是**调整规格**（如 CPU/内存变更）→ 引导用户明确目标规格，可参考推荐配置接口（功能与 avatar-host-scale.md 中一致）
> - 若用户目的是**调整 SET/分组而非规格**→ 沿用原机器规格，channel/cluster/template_name 等保持不变
> - 若无法确定，先询问用户迁移目的，再决定配置来源

**④ 发布选项 —— 必须主动询问用户：**

> 用户未主动说明发布方式时，**必须先查询各发布方式的可用性，再将可选项展示给用户选择**，不得默认跳过。

询问示例：
```
请选择发布方式：

1️⃣ 无需发布 — 迁移后直接上线，不做任何部署
2️⃣ 代码发布 — 使用当前稳定包部署（commit: xxxx）
3️⃣ 镜像发布 — 使用稳定镜像：xxx（commit: #xxxxxxxx，构建于 xxxx-xx-xx）

（如代码发布不可用，则不展示该选项）
```

发布方式与扩容完全一致：

| 选项 | 参数设置 | 说明 |
|------|---------|------|
| 无需发布 | `"deploy": false` | 迁移后不做任何发布，直接上线 |
| 代码发布 | `"deploy": true` | 迁移同时触发代码部署，需满足前置条件 |
| 镜像发布 | `"deploy": false` + `"image": "..."` | 指定镜像进行迁移，仅支持 hulk 容器 |

代码发布前置条件检查、镜像查询接口均与扩容一致，参见 **avatar-host-scale.md**「发布选项」章节。

**⑤ 固定值（无需任何接口或用户输入）：**

| 参数 | 固定值 |
|------|--------|
| `arch` | `x86` |
| `nicType` / `nic_type` | `common_nic` |
| `disk_type` | `system` |
| `schema` | `advanced` |
| `deploy` | `false` |
| `appointOffline` | `false` |
| `appointOfflineTime` | `""` |
| `ebs_uuids` | `[]` |
| `idcs` | `[]` |

### 返回字段说明

返回结构与扩容工单一致，在 `.data` 下：

| 字段 | 说明 | 示例 |
|------|------|------|
| `id` | 工单 ID（数字，用于后续查询接口） | `10608985` |
| `uuid` | 工单 UUID（用于生成详情页链接） | `0783b8b7-...` |
| `state` | 当前状态码 | `4` |
| `stateName` | 当前状态名 | `预检预警` |
| `checkList` | 预检警告列表，每项含 `type`（`warning`/`error`）和 `msg` | — |

---

## 创建工单后：查询机器分布情况

工单创建成功后，立即调用此接口查询变更前后的机器分布，并展示给用户确认：

```bash
curl -s --max-time 10 "${AVATAR_BASE_URL}/api/v2/avatar/workflow/flow/display/hostDistribution/{flowId}" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl"
```

| 参数 | 位置 | 必填 | 说明 |
|------|------|------|------|
| `flowId` | path | ✅ | 迁移工单 ID（create 接口返回的 `.data.id`） |

返回结构与扩容场景一致，参见 **avatar-host-scale.md** 中"查询机器分布情况"章节。

---

## 展示分布后：确认工单

将 checkList 警告 + 机器分布对比展示给用户，**再次询问用户是否确认提交**。用户确认后，调用以下接口提交工单：

```bash
curl -s --max-time 60 -X POST "${AVATAR_BASE_URL}/api/v2/avatar/workflow/flow/check/{flowId}/confirm" \
  -H "Cookie: ssoid=${user_access_token}; inf_ssoid=${user_access_token}; yun_portal_ssoid=${user_access_token}" \
  -H "X-Client: agent-curl"
```

**完整交互流程：**
1. 查询主机列表 → 让用户选择待迁移机器
2. 查询 cell / grouptags 可选项 → 让用户确认目标配置
3. 将参数汇总展示给用户，询问是否确认发起
4. 用户确认 → 调用 create 接口 → 获得 `flowId` + `checkList`
5. 调用 hostDistribution 接口 → 获得变更前后机器分布
6. 将 checkList 警告 + 机器分布对比一并展示给用户，询问是否确认提交
7. 用户确认 → 调用 confirm 接口提交工单 → 告知用户**工单已提交，仍需人工审批后才会执行迁移**，并展示流程详情链接：
   `https://avatar.mws.sankuai.com/v2/service/workflow/detail?flowId={flow_uuid}`
   （`flow_uuid` 取 create 接口返回的 `.data.uuid`，非数字 id）
   - 如需查询审批进度，可使用 **avatar-flow.md** 子 Skill 中的流程详情查询功能
   - 审批、驳回、催审等操作建议直接前往 Avatar 平台流程详情页处理
8. 用户取消 → 告知工单已创建但未提交，可前往 Avatar 平台处理：
   `https://avatar.mws.sankuai.com/v2/service/workflow/detail?flowId={flow_uuid}`

---

## 注意事项

- 迁移操作属于写操作，执行前**必须向用户确认**迁移目标机器、目标配置等关键参数
- 涉及生产环境的迁移，需特别提示用户确认
- 一次迁移申请支持**多台机器同时迁移**（同一工单）
- 工单提交后的审批进度查询，使用 **avatar-flow.md** 子 Skill 的流程详情查询功能
- 工单的审批、驳回、催审、取消等后续操作，建议引导用户前往 Avatar 平台流程详情页自行处理：
  `https://avatar.mws.sankuai.com/v2/service/workflow/detail?flowId={flow_uuid}`
