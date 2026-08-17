---
name: avatar
version: V26
description: Avatar 是美团内网一站式技术资源管理运维平台，负责管理服务（Appkey）、主机（服务器/机器）、域名（DNS）等核心资源，以及围绕这些资源的功能：服务权限管理、服务高峰期管理、服务资源利用率治理、服务容灾治理、活动管理（营销活动资源需求）、跳板机、防火墙、负载均衡等。当用户提到 Avatar、Appkey、服务管理、主机管理、域名管理、服务高峰期、容灾、负载均衡、防火墙、跳板机、服务权限、资源利用率治理、活动资源申请等相关需求时激活。

metadata:
  skillhub.creator: "zhujinming03"
  skillhub.updater: "zhaozhifan02"
  skillhub.version: "V39"
  skillhub.source: "FRIDAY Skillhub"
  skillhub.skill_id: "4815"
  skillhub.high_sensitive: "true"
---

# Avatar 平台 Skill

Avatar 是美团内网一站式技术资源管理运维平台。

## 资源与功能索引

### 核心资源

| 资源类型 | 别称 | 说明 |
|---------|------|------|
| 服务 | Appkey | 业务服务单元，是大多数功能的核心标识 |
| 主机 | 服务器、机器 | 承载服务的物理/虚拟主机/容器 |
| 域名 | DNS | 域名注册与 DNS 解析管理 |

### 功能领域与对应子 Skill

| 功能领域 | 触发场景 | 子 Skill |
|---------|---------|---------|
| **服务高峰期查询与解禁** | 查询服务是否处于高峰期、发起解禁申请（临时/长期） | 👉 [avatar-busy-period.md](references/avatar-busy-period.md) |
| **服务高峰期配置管理** | 新增/修改/删除高峰期时间段配置 | 👉 [avatar-busy-period-config.md](references/avatar-busy-period-config.md) |
| **申请流程查询** | 查询我发起的申请、待我审批的流程、查看流程详情、查询扩容工单审批进度 | 👉 [avatar-flow.md](references/avatar-flow.md) |
| **服务容灾治理** | 查询容灾等级、不达标治理、扩缩容建议 |👉 [appkey-capacity.md](references/appkey-capacity.md) |
| **服务权限管理** | 修改服务 Owner、新增/更新/删除开发负责人（rdAdmin）、更新测试负责人（epAdmin） | 👉 [avatar-service-admin.md](references/avatar-service-admin.md) |
| **服务资源利用率治理** | 查询服务资源使用率、治理建议 | _(子 Skill 待补充)_ |
| **应用（Application）查询** | 查询我的应用列表、查询全部应用（支持按负责人/成员筛选）、查询应用下的服务列表 | 👉 [avatar-application.md](references/avatar-application.md) |
| **活动管理** | 营销活动资源申请、活动期间服务扩容需求 | _(子 Skill 待补充)_ |
| **跳板机** | 查看跳板机账号状态、解锁账号、重置密码、添加账号、添加权限 | 👉 [avatar-jumper.md](references/avatar-jumper.md) |
| **跳板机登录** | 通过跳板机登录机器进行SSH连接、上机器看日志等 | 可以通过独立的Skill: jumper (id=28847) |
| **防火墙** | 查询/申请防火墙规则 | _(子 Skill 待补充)_ |
| **负载均衡** | 查询服务负载均衡策略、域名规则、Oceanus 流量网关规则、MGW 四层网关规则；新增 MGW VS 和 RS；新增 MGW 域名（内网/外网）；询问"负载均衡"或"域名规则"未指定类型时同时查两者 | 👉 [avatar-appkey-load-balance.md](references/avatar-appkey-load-balance.md) |
| **服务（Appkey）查询** | 查询我的服务列表、查询全公司全量服务（支持按组织/标签/应用筛选）、通过IP/主机名反查Appkey、查询单个服务详情 | 👉 [avatar-appkey.md](references/avatar-appkey.md) |
| **新增服务（Appkey）** | 交互式向导申请新服务：选择应用、选择服务树节点、判断前后端类型、智能推荐技术栈和表单参数、确认提交 | 👉 [avatar-appkey-create.md](references/avatar-appkey-create.md) |
| **服务安全评估** | 自助完成服务安全评估（SDL 安全评估）、发起安全评估申请 | 👉 [appkey-security-assessment.md](references/appkey-security-assessment.md) |
| **主机管理** | 查询服务下主机分布概览、查询主机详细列表（支持按 IDC、节点状态、版本、规格等多维度筛选） | 👉 [avatar-host.md](references/avatar-host.md) |
| **主机扩容** | 给服务发起主机扩容申请、查看扩容推荐配置 | 👉 [avatar-host-scale.md](references/avatar-host-scale.md) |
| **主机重启** | 对服务下的指定机器发起重启流程，支持批量重启（分批次、需人工审批） | 👉 [avatar-host-reboot.md](references/avatar-host-reboot.md) |
| **主机迁移** | 在服务内迁移机器，用于机器配置调整、SET/LiteSet 调整、业务分组调整等场景 | 👉 [avatar-host-transfer.md](references/avatar-host-transfer.md) |
| **SET/LiteSet 与业务分组管理** | 全局查询 SET/LiteSet 列表、查询服务业务分组、新增 SET/LiteSet、新增业务分组 | 👉 [avatar-set-group.md](references/avatar-set-group.md) |
| **域名/DNS 查询** | 模糊查询域名列表、查询域名详情（描述/用途/环境/内外网/负责人/团队）、查询域名 DNS 解析记录、按解析值反查域名、查询二级域注册/备案/有效期信息 | 👉 [avatar-dns.md](references/avatar-dns.md) |

## 术语表

Avatar 平台有大量内部专用术语（如 SET、LiteSet、grouptags、泳道、OCTO、Crane、Mafka、HULK 等）。
理解用户意图时，如需查阅术语含义，请参考：👉 [glossary.md](references/glossary.md)

## 工作流程

1. **识别用户意图** — 判断属于哪个功能领域
2. **加载对应子 Skill** — 通过上表找到对应子 Skill，读取并按其指引操作
3. **执行操作** — 按子 Skill 指引完成任务（各子 Skill 通过 curl + SSO Token 直接调用 Avatar 接口，无需额外安装工具）

如果用户需求跨多个领域，分步骤分别调用对应子 Skill。
