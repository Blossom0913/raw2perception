---
name: appkey-capacity
description: 美团 Avatar 平台容灾管理工具，支持三项能力：(1) 查询容灾等级——查询服务当前容灾等级、是否达标及治理建议；(2) 不达标治理——对容灾不达标服务发起手动机器迁移，支持均衡达标（balance）和容量达标（failover）两种策略；(3) 扩缩容建议——查看推荐机器规格和资源余量。当用户提到：容灾等级、容灾查询、容灾不达标、appkey 容灾、容灾治理、机器迁移、均衡达标、容量达标、capacity、capacity recover、service transfer、扩容迁移、手动容灾、查看容灾 时激活。

skill-dependencies:
  mtsso-skills-official:
    audience:
      - "c1e095b546"   # Avatar 接口（Cookie 鉴权）
      - "c6371f9f40" # ECS/CloudLink 接口，域名 cloudlink.sankuai.com（国内）
      - "589a521e79" # ECS/CloudLink 接口，域名 cloudlink.keetapp.com（海外）
---

# 容灾管理（appkey-capacity）

支持三项能力，根据用户意图选择对应功能：

| 功能 | 触发场景 |
|------|---------|
| **查询容灾等级** | 用户想了解服务当前容灾状态、是否达标、治理建议 |
| **不达标治理** | 用户想发起手动机器迁移以达到容灾标准 |
| **扩缩容建议** | 用户想查看推荐机器规格或资源余量 |

---

## 环境与域名

未指定环境时默认国内线上：

| 环境 | Avatar 域名 | ECS 域名 |
|------|------------|---------|
| 国内线上（默认） | `https://avatar.vip.sankuai.com` | `https://cloudlink.sankuai.com` |
| 国内线下 | `https://avatar.mws.cloud.test.sankuai.com` | `https://cloudlink.sankuai.com` |
| 海外 | `https://avatar.vip.keetapp.com` | `https://cloudlink.keetapp.com` |

后续用 `{BASE_URL}` 表示 Avatar 域名，`{ECS_URL}` 表示 ECS 域名。

---

## SSO 认证

Token 获取方式请参考 [mtsso-skills-official](../mtsso-skills-official/SKILL.md)。

同一会话内 token 可复用，无需每步重新获取。
---

## 功能一：查询容灾等级

```bash
GET {BASE_URL}/api/v2/avatar/capacity/{appkey}
```

从响应中提取并展示以下信息：

| 字段 | 说明 |
|------|------|
| `data.defaultCapacityLevel` | 当前容灾等级（如 `3b`） |
| `data.standardCapacityLevel` | 达标要求等级（如 `4b`） |
| `data.isStandard` | 是否已达标 |
| `data.standardTips` | 不达标原因说明 |
| `data.capacityLevels[].migrationTips` | 治理建议（含配置建议和治理进度，HTML 格式需过滤标签展示纯文本） |
| `data.capacityLevels[].balance` | 机房均衡状态 |

**展示示例**：
```
容灾等级：3b（达标要求：4b）❌ 不达标
原因：同地域单AZ多楼栋部署，判断容灾等级为3b，不满足达标要求

治理建议：
- 配置建议：工具判断此服务容量模型非线性，仅支持自动均衡...
- 治理建议：治理中，周期为T+7工作日（T=2026-04-20）...
```

若 `isStandard=true`，告知用户服务已达标，无需治理。

---

## 功能二：不达标治理

适用于容灾不达标、需要手动发起机器迁移的场景。

### 治理策略

| 策略 | recoverGoal | 说明 | 达标等级 |
|------|-------------|------|---------|
| 均衡达标 | `balance` | 重新打散机房分布 | ≥4b |
| 容量达标 | `failover` | 扩容降低资源利用率 | ≥5b |

### Step 1：获取推荐配置

```bash
GET {BASE_URL}/api/v2/avatar/capacity/recover/recommend?appkey={appkey}&cell={cell}&region={region}
```

响应中 `data.balance`/`data.failover` 为推荐扩容机房列表，`data.recommendConfig` 为机器规格（cpu/mem/disk/hulkResourceType/os）。

### Step 2：检测资源余量（ECS 接口）

```bash
curl -s --max-time 60 -X POST "{ECS_URL}/api/v2/ecs/flow/online/resource/detect" \
  -H "Cookie: ssoid=${ecs_token}; inf_ssoid=${ecs_token}; yun_portal_ssoid=${ecs_token}" \
  -H "access-token: ${ecs_token}" \
  -H "X-Client: agent-curl" \
  -H "Content-Type: application/json" \
  -d '{
    "appkey": "{appkey}", "cell": "{cell}", "region": "{region}",
    "cpu": {cpu}, "mem": {mem}, "disk": {disk},
    "hulkResourceType": {hulkResourceType}, "os": "{os}",
    "env": "prod", "channel": "hulk", "cluster": "hulk_common",
    "templateName": "HULK-ONLINE", "no_need_cancel": true
  }'
```

响应中每个机房的 `freeCount` 为可申请台数。若余量不足，告知用户走资源预约流程，不要强行迁移。

### Step 3：展示迁移后资源分布

```bash
GET {BASE_URL}/api/v2/avatar/capacity/recover/recommend/hostDistribution?appkey={appkey}&cell={cell}&region={region}&recoverGoal={balance|failover}
```

**在发起迁移前，必须向用户展示并等待确认**：
1. 各机房扩缩容变化（before → after，diffCount）
2. 待下线机器列表（IP、机器名）
3. 新扩容机器规格（CPU/内存/磁盘/OS）

```
机房分布变化：
| 机房 | 迁移前 | 迁移后 | 变化 |
| 怀来沙城 | 4 | 2 | -2 |
| 怀来东园 | 0 | 2 | +2 |

待下线机器：
- set-hlsc-avatar-develop08 (<内网IP地址>)

新扩容规格：CPU 2核 / 内存 2GB / 磁盘 60GB / OS centos7
```

### Step 4：选择发布方式

用户确认后询问：
1. **无需发布** — 直接迁移，不重新部署镜像
2. **镜像发布** — 使用指定镜像重新部署

镜像发布时，调用以下接口获取可用镜像（ECS 接口，使用 `ecs_token`）：
```bash
GET {ECS_URL}/api/v2/ecs/flow/online/image?appkey={appkey}&env=prod&channel=hulk&imageKind=stable
GET {ECS_URL}/api/v2/ecs/flow/online/image?appkey={appkey}&env=prod&channel=hulk&imageKind=online
```
合并展示两个接口镜像列表（标注 imageKind、createTime），用户选择后取 `image` 字段。

### Step 5：发起迁移

```bash
POST {BASE_URL}/api/v2/avatar/workflow/flow/create/service_transfer
```

**无需发布**（`deploy: false`，不传 `image`）：
```json
{
  "input": {
    "template_name": "HULK-ONLINE", "env": "prod", "schema": "advanced",
    "channel": "hulk", "cluster": "hulk_common",
    "comment": "不符合容灾要求，进行扩容处理",
    "appkey": "{appkey}", "cell": "{cell}", "region": "{region}",
    "capacityRecoverGoal": "{balance|failover}",
    "deploy": false, "count": {扩容总数},
    "idcs": [{"idc": "{idc}", "idc_name": "{idcName}", "count": {count}}],
    "hosts": [{"name": "{hostName}", "ip_lan": "{ipLan}", "cell": "{cell}"}],
    "cpu": {cpu}, "mem": {mem}, "disk": {disk}, "os": "{os}", "hulkResourceType": {hulkResourceType}
  }
}
```

**镜像发布**（传 `image`，不传 `deploy`）：同上，去掉 `deploy`，加 `"image": "{image字段值}"`。

字段来源：
- `idcs`：Step 1 中 `isExpand=true` 的机房
- `hosts`：Step 3 的 `offlineHost` 列表
- `count`：所有 idcs count 之和

---

## 功能三：扩缩容建议

查看服务推荐机器规格：

```bash
GET {BASE_URL}/api/v2/avatar/capacity/recover/recommend?appkey={appkey}&cell={cell}&region={region}
```

展示 `data.recommendConfig`（cpu/mem/disk/hulkResourceType/os）以及 balance/failover 两种策略下各机房的推荐扩缩容数量。

---

## 关键约束

- **发起迁移前必须用户确认**，展示完整的机房变化和待下线机器信息
- **cell 参数**可为空字符串（不区分 cell）
- **高峰期禁止操作**：若接口返回高峰期拦截错误，告知用户等待高峰期结束后重试
