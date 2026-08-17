---
name: mcm-cli
description: MCM 变更管理平台命令行工具的 AI 使用指南。当用户询问变更计划、变更管理、MCM 平台相关问题，或需要查询/分析/创建/更新变更计划、模板、团队变更情况时使用。支持的操作包括：(1) 查询变更计划列表和详情，(2) 查看我的/团队的变更计划，(3) 搜索和筛选计划，(4) 查看计划步骤和进展，(5) 查询变更模板，(6) 变更日历查询，(7) 创建/更新变更计划草稿，(8) 校验变更计划草稿，(9) 创建/更新变更模板，(10) 提交变更计划（草稿→待审核）。关键词触发：MCM、变更计划、变更管理、变更模板、待审核计划、计划驳回、变更日历、计划状态、创建变更、创建计划、创建模板、提交变更、提交计划。

metadata:
  skillhub.creator: "jie.li.sh"
  skillhub.updater: "qinwei05"
  skillhub.version: "V7"
  skillhub.source: "FRIDAY Skillhub"
  skillhub.skill_id: "3708"
---

# MCM 命令行工具使用指南

mcm-cli 是 MCM（变更管理平台）的命令行工具，默认输出 JSON 格式，所有命令通过全局 `mcm` 命令调用。

## 前置条件

### 第一步：检查并安装/更新 mcm-cli
**仅在对话中首次使用 mcm 命令前**，检查并更新到最新版本：

```bash
mcm --version                                                          # 检查版本
npm install -g @dp/mcm-cli@latest --registry=http://r.npm.sankuai.com  # 安装/更新到最新版（需美团内网）
```
> 如果 node/npm 未安装或版本过低，提示用户先安装/升级 Node.js（推荐通过 nvm 管理）。

### 第二步：认证检查
```bash
mcm whoami    # 查看当前认证状态
```

认证方式优先级（由高到低）：
| 优先级 | 方式 | 说明 |
|--------|------|------|
| 🥇 1 | `mcm login` | CIBA 认证，交互式输入 MIS 号，大象 App 确认，token 有效期 3 天，支持自动续期（推荐） |
| 🥈 2 | `mcm login --token <ssoid>` | 手动指定 token，适用于备用场景 |

## 核心原则

### 命令使用规范
- **输出格式**：命令可加 `-f json` 确保 AI 解析（默认就是 json，但显式指定更可靠）
- **分页规则**：默认 10 条/页，需更多数据用 `-s` 调整（≤100），全量数据用 `-p` 翻页
- **时间格式**：统一使用 `yyyy-MM-dd HH:mm:ss`
- **返回结构**：分页接口返回 `{ items: [...], totalCount, totalPage, page, pageSize }`，错误返回 `{ code: 非0值, message, data: null }`

## 命令速查

### 认证相关

```bash
mcm login                  # CIBA 认证（推荐），交互式输入 MIS 号，大象 App 确认授权
mcm login --token <ssoid>  # 手动指定 token（备用）
mcm whoami                 # 查看当前认证状态
mcm refresh                # 强制刷新 token（优先用 refresh_token 续期）
mcm logout                 # 清除本地认证缓存
```

### 变更计划查询

```bash
mcm plan list [--page 1] [--page-size 10] [--name <名称>] [--creator <mis>] [--status <状态>] [--change-mode <1|2>] [--scene <场景>] [--change-type <类型>] [--app-key <appKey>]  # 查询计划列表
mcm plan my [--type <LAUNCHED|TODO|DONE|ORG|ALL>]                                             # 查看我的计划（默认 LAUNCHED）
mcm plan detail <id>                                                                          # 查看计划详情
mcm plan steps <planId>                                                                       # 查看计划步骤列表
mcm plan progress <id>                                                                        # 查看计划进展（审批流程、操作记录）
mcm plan search --user <mis> [--type <ALL|CREATED|OPERATING|CC>]                               # 搜索指定用户的计划（默认 ALL）
mcm plan calendar --org <组织路径ID> --start <时间> --end <时间>                                 # 按组织和时间查询变更日历
mcm plan count                                                                                # 查看计划数量统计
mcm plan status                                                                               # 查看所有可用的计划状态值
mcm plan notice-preview <id>                                                                  # 查询变更计划周知详情（周知群、处理群、抄送人、周知预览内容）
```

### 变更模板查询

```bash
mcm template list [--name <名称>] [--org <组织路径>] [--admin <管理员>] [--type <类型>]   # 查询模板列表
mcm template detail <id>                                                              # 查看模板详情（含步骤模板）
mcm template history <id>                                                             # 查看模板历史版本
mcm template used --user <mis>                                                        # 查看指定用户最近使用的模板
```

### 变更计划写操作

```bash
mcm plan create --data <完整JSON> [-y]                 # 创建计划草稿（仅支持 --data 模式）
mcm plan update -p <计划ID> [选项] [-y]                # 更新计划草稿
mcm plan validate --data <完整JSON>                    # 校验计划草稿（仅支持 --data 模式）
mcm plan submit <id> [-y]                              # 提交变更计划（草稿 PLANNING → 待审核 AUDITING）
```

### 变更计划执行操作

```bash
mcm plan start <planId> [-y]                           # 启动计划（WAIT_RUNNING → RUNNING）
mcm plan step-check <stepId>                           # 步骤执行前检查（返回空数组=通过；ERROR=必须处理；WARNING=确认可继续）
mcm plan step-start <stepId> [-y]                      # 开始步骤（WAIT_EXECUTING → EXECUTING）
mcm plan step-finish <stepId> --code <3|4> [选项] [-y] # 结束步骤（3=成功 EXECUTE_SUCCEED；4=失败 EXECUTE_FAILED）
```

### 变更步骤写操作

```bash
mcm step update -p <计划ID> -s <步骤ID> [选项] [-y]     # 更新变更步骤（标题/操作详情/操作人/预计开始时间）
```

### 变更模板写操作

```bash
mcm template create -n <名称> [选项] [-y]              # 创建模板
mcm template update --template-id <id> [选项] [-y]     # 更新模板
```

### 参考文档
- 执行命令前不确定参数含义或返回字段结构时，读取 [references/commands.md](references/commands.md)
- 状态码对照表见 [references/commands.md#附录枚举值参考](references/commands.md#附录枚举值参考)
- 变更计划/模板的完整 API 数据结构（`--data` 参数所有字段含义、必填说明、枚举值、steps 结构等）见 [references/plan-create-api-schema.md](references/plan-create-api-schema.md)

## Agent操作建议

1、**认证处理**：
- **首次使用**：先用 `mcm whoami` 检查认证状态，未认证则执行 `mcm login`（交互式输入 MIS 号，需用户在大象 App 确认）
- **遇到 401/403**：执行 `mcm refresh`（优先用 refresh_token 续期），若刷新失败则执行 `mcm login`，然后**重试原命令**
- **token 有效期**：CIBA 模式 3 天，支持 refresh_token 自动续期

2、**创建变更计划草稿**：当用户需要**创建变更计划**时（如"帮我建变更"、"基于这个PR创建变更计划"、"发起计划"等），优先读取并使用 `mcm-plan-general-practice` ，该Skill提供了完整的端到端创建流程。
- 支持四种触发来源：MCode PR 链接、ONES 工作项链接、MEP 工作项链接、自然语言描述
- 自动联动 `code-cli`、`ones2` 等工具收集变更上下文（PR 详情、关联工作项、appKey 等）
- 参考历史计划结构智能组装发布步骤，自动填充审批人、周知群、描述模板等字段
- 相比直接使用 `mcm plan create`，可**显著减少手动填写字段**，生成的草稿质量更高
- **若 `mcm-plan-general-practice` 技能读取成功**，且判断为代码发布场景，若**用户未提供 PR 链接**，则主动提示用户"如果有关联的 PR 链接，提供后可以更准确地填充发布步骤和变更描述"，再继续执行
- **若 `mcm-plan-general-practice` 技能读取失败**，降级按第 3 条「智能参数补全」逻辑处理

3、**智能参数补全**：创建**计划**或**模板**时（`--data` 模式），如用户未提供完整 JSON 字段，按以下优先级查询并自动补全后拼装到 `--data` 的 JSON 中：
- **创建计划时的补全来源**：
  1. **模板详情（最高优先级）**：执行 `mcm template detail <templateId>` 获取模板默认配置（步骤模板、环境、风险等级、审批人、周知群等）
  2. **用户历史计划**：先执行 `mcm plan my -t LAUNCHED -s 1` 获取最近一条计划，再执行 `mcm plan detail <id>` 获取完整字段（其中也包含 templateId 信息）
- **创建模板时的补全来源**：执行 `mcm template list` 或 `mcm template used --user <mis>` 获取最近使用模板提取默认值
- **兜底策略**：以上来源均无法补全时，主动向用户询问
- **必填字段清单**：参考 [commands.md](references/commands.md) 中 `plan create` 章节的请求体结构说明；字段含义及枚举值详见 [plan-create-api-schema.md](references/plan-create-api-schema.md)

4、**帮助命令**：执行 `mcm --help` 查看所有可用命令
```bash
mcm --help              # 查看所有可用命令
mcm plan --help         # 查看 plan 子命令的所有选项
mcm template --help     # 查看 template 子命令的所有选项
mcm login --help        # 查看 login 命令的参数说明
```

5、**变更计划详情链接**

执行 `mcm plan create`、`mcm plan update`、`mcm plan submit` 等写操作成功后，会返回计划 ID（`planId` 或 `id` 字段），可在以下链接中查看详情：
```
https://mcm.mws.sankuai.com/#/mine/plan/detail/<计划ID>
```

**示例**：计划 ID 为 `988506`，详情链接为：
```
https://mcm.mws.sankuai.com/#/mine/plan/detail/988506
```
> 💡 **常见错误**：不要混淆为 `/plan/list/<id>`、`/plan/detail/<id>` 或其他路径，必须是 `/mine/plan/detail/<id>`

6、**`--data` 模式的 JSON 结构约束**

执行 `mcm plan create --data <JSON>` 或 `mcm plan update -p <id> --data <JSON>` 时，JSON 结构必须严格满足 [plan-create-api-schema.md](references/plan-create-api-schema.md) 的约束：
- **字段类型**：每个字段的类型（String/Number/Object/Array）必须符合 schema 定义，类型错误会导致服务端拒绝
- **必填字段**：create 模式下部分字段是必填的（如 `name`、`templateId`、`baseFields` 等），缺少会创建失败；update 模式下所有字段可选（仅提交要更新的字段）
- **enum 枚举**：枚举类型字段（如 `env`、`riskLevel` 等）必须取 schema 中定义的确切值，不可自造
- **嵌套对象**：如 `stepOperation.items[]` 等嵌套结构，必须完整构建，字段不可遗漏

**特别说明：`onesIssue` 字段**

`onesIssue` 用于关联 ONES 工作项到变更计划，**值类型必须是纯文本字符串**（ONES 工作项 ID），**不是 URL 链接**：
- ✅ **正确**：`"onesIssue": "93836074"` 或 `"onesIssue": "93836074,93819416"`（多个 ID 用英文逗号分隔，不加空格）
- ❌ **错误**：`"onesIssue": "https://ones.sankuai.com/..."` （不要填写 URL）

> ⚠️ **常见陷阱**：从 ONES 链接中**提取工作项 ID**（链接中的数字部分），而不是复制整个 URL。例如从 `https://ones.sankuai.com/project/xxx/issues/93836074` 中提取 `93836074`。

