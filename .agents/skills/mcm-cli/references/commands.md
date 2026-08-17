# MCM 命令行工具命令参考

## 目录

- [认证命令](#认证命令)
- [plan list - 计划列表](#plan-list---计划列表)
- [plan my - 我的计划](#plan-my---我的计划)
- [plan detail - 计划详情](#plan-detail---计划详情)
- [plan steps - 计划步骤](#plan-steps---计划步骤)
- [plan progress - 计划进展](#plan-progress---计划进展)
- [plan search - 搜索计划](#plan-search---搜索计划)
- [plan calendar - 变更日历](#plan-calendar---变更日历)
- [plan count - 计划统计](#plan-count---计划统计)
- [plan status - 状态列表](#plan-status---状态列表)
- [plan notice-preview - 周知详情](#plan-notice-preview---周知详情)
- [plan start - 启动计划](#plan-start---启动计划)
- [plan step-check - 步骤执行前检查](#plan-step-check---步骤执行前检查)
- [plan step-start - 开始步骤](#plan-step-start---开始步骤)
- [plan step-finish - 结束步骤](#plan-step-finish---结束步骤)
- [template list - 模板列表](#template-list---模板列表)
- [template detail - 模板详情](#template-detail---模板详情)
- [template history - 模板历史](#template-history---模板历史)
- [template used - 最近使用的模板](#template-used---最近使用的模板)
- [plan create - 创建计划草稿](#plan-create---创建计划草稿)
- [plan update - 更新计划草稿](#plan-update---更新计划草稿)
- [plan validate - 校验计划草稿](#plan-validate---校验计划草稿)
- [plan submit - 提交变更计划](#plan-submit---提交变更计划)
- [template create - 创建模板](#template-create---创建模板)
- [template update - 更新模板](#template-update---更新模板)
- [step update - 更新变更步骤](#step-update---更新变更步骤)

---

## 认证命令

| 命令 | 说明 |
|---|---|
| `mcm login --mis <mis>` | CIBA 认证（推荐）：大象 App 确认授权，token 有效期 3 天，支持 refresh_token 自动续期 |
| `mcm login` | 交互式提示输入 MIS 号，然后走 CIBA 流程 |
| `mcm login --token <ssoid>` | 手动指定 ssoid（从浏览器 DevTools 复制） |
| `mcm logout` | 清除本地认证缓存 |
| `mcm whoami` | 查看当前认证状态（认证方式、用户信息、有效期剩余） |
| `mcm refresh` | 强制刷新（优先用 refresh_token，失败则从浏览器 Cookie fallback） |

### 认证机制说明

执行任何业务命令时，鉴权优先级依次为：

1. **本地缓存 token**（未过期）
2. **refresh_token 静默续期**（CIBA 模式下自动触发）
3. **浏览器 Cookie 自动读取**（fallback，需提前在 Chrome/Edge 中登录 https://mcm.mws.sankuai.com）
4. **以上均失败**：提示用户执行 `mcm login --mis <mis>`

配置文件存储在 `~/.mcm-cli/config.json`。

---

## plan list - 计划列表

查询变更计划列表。

```
mcm plan list [选项]
```

### 参数

| 参数 | 说明 | 默认值 |
|---|---|---|
| `-p, --page <页码>` | 页码 | 1 |
| `-s, --page-size <条数>` | 每页条数 | 10 |
| `-t, --type <查询类型>` | 查询类型（LAUNCHED/TODO/DONE/ORG/ALL） | ALL |
| `-n, --name <名称>` | 计划名称（模糊匹配） | - |
| `-c, --creator <MIS号>` | 创建人 MIS 号 | - |
| `--status <状态>` | 状态筛选，多个用逗号分隔（见[计划状态枚举](#计划状态枚举值)） | - |
| `--org <组织路径>` | 组织路径 ID 链路（如 "100046-150042-1573"） | - |
| `--risk <风险等级>` | 风险等级，多个用逗号分隔（见[风险等级枚举](#风险等级枚举值)） | - |
| `--env <环境>` | 环境，多个用逗号分隔（见[环境枚举](#环境枚举值)） | - |
| `--start <开始时间>` | 计划开始时间起（yyyy-MM-dd HH:mm:ss） | - |
| `--end <结束时间>` | 计划开始时间止（yyyy-MM-dd HH:mm:ss） | - |
| `--change-mode <变更方式>` | 变更方式（1=仅白屏变更，2=含黑屏变更） | - |
| `--scene <变更场景>` | 变更场景，多个用逗号分隔（见[变更场景枚举](#变更场景枚举值)） | - |
| `--change-type <变更类型>` | 变更类型，多个用逗号分隔（见[变更类型枚举](#变更类型枚举值)） | - |
| `--app-key <appKey>` | 变更服务 appKey | - |
| `--create-time-begin <时间>` | 创建时间起（yyyy-MM-dd HH:mm:ss） | - |
| `--create-time-end <时间>` | 创建时间止（yyyy-MM-dd HH:mm:ss） | - |
| `-f, --format <格式>` | 输出格式：json（默认）、table、md | json |

### 返回字段说明

| 字段名 | 类型 | 说明 |
|---|---|---|
| id | Integer | 计划ID |
| name | String | 计划名称 |
| changeMode | Integer | 变更方式（见[变更方式枚举](#变更方式枚举值)） |
| templateId | Integer | 模板ID |
| templateName | String | 模板名称 |
| status | String | 状态（字符串枚举值，如 RUNNING、SUCCEED，见[计划状态枚举](#计划状态枚举值)） |
| riskLevel | String | 风险等级（如 "高风险"、"低风险"） |
| env | List\<String\> | 环境列表 |
| changeType | String | 变更类型（常规变更、紧急变更） |
| scene | String | 变更场景（逗号分隔的多场景字符串） |
| sceneList | List\<String\> | 变更场景列表（同 scene，拆分后的数组形式） |
| tool | List\<String\> | 变更关联工具列表 |
| appKey | List\<String\> | 关联服务 appKey 列表 |
| application | List\<Object\> | 应用列表，每项含 name（应用名）、chName（中文名） |
| content | String | 变更内容描述 |
| domain | String | 变更域名（可为 null） |
| stepIndex | Integer | 当前步骤索引（从 1 开始） |
| totalStep | Integer | 全部步骤数量 |
| orgName | String | 归属部门名称 |
| orgPath | String | 归属部门路径 |
| effectOrgPath | String | 影响范围部门路径（可为 null） |
| effectOrgNamePath | String | 影响范围部门名称路径（可为 null） |
| createUser | String | 创建人 MIS 号 |
| cnCreateUser | String | 创建人中文名 |
| ccUsers | List\<String\> | 抄送人 MIS 号列表 |
| operatedUsers | List\<String\> | 已操作人 MIS 号列表（已审核 + 已完成步骤的人） |
| operatingUsers | List\<String\> | 当前待操作人 MIS 号列表（当前审核人 / 步骤操作人） |
| auditors | List\<String\> | 全部审核人 MIS 号列表 |
| commonEditor | List\<String\> | 协同处理人 MIS 号列表 |
| noticeGroups | List\<String\> | 周知大象群 ID 列表 |
| actualStartTime | Date | 实际开始时间 |
| actualEndTime | Date | 实际结束时间（进行中时为 null） |
| planStartTime | Date | 预计开始时间 |
| planEndTime | Date | 预计结束时间 |
| searchStartTime | Date | ES 检索开始时间（同 actualStartTime，用于索引分片） |
| searchEndTime | Date | ES 检索结束时间 |
| createTime | Date | 计划创建时间 |
| updateTime | Date | 计划最后更新时间 |

### 示例

```bash
# 查询进行中的计划
mcm plan list --status RUNNING -f json

# 按创建人和时间范围查询
mcm plan list -c zhangsan --start "2026-03-01 00:00:00" --end "2026-03-31 23:59:59" -s 50 -f json
```

---

## plan my - 我的计划

查看当前登录用户相关的变更计划，自动使用认证用户身份。

```
mcm plan my [选项]
```

### 参数

| 参数 | 说明 | 默认值 |
|---|---|---|
| `-t, --type <查询类型>` | 查询类型（见下表） | LAUNCHED |
| `-p, --page <页码>` | 页码 | 1 |
| `-s, --page-size <条数>` | 每页条数 | 10 |
| `-n, --name <名称>` | 计划名称 | - |
| `--status <状态列表>` | 状态筛选（多个用逗号分隔，见[计划状态枚举](#计划状态枚举值)） | - |
| `--risk <风险等级列表>` | 风险等级（多个用逗号分隔，见[风险等级枚举](#风险等级枚举值)） | - |
| `--start <开始时间>` | 计划开始时间起 | - |
| `--end <结束时间>` | 计划开始时间止 | - |
| `-f, --format <格式>` | 输出格式 | json |

### 查询类型枚举值

| 值 | 含义 |
|---|---|
| LAUNCHED | 我发起的（默认） |
| TODO | 待我处理 |
| DONE | 我已处理 |
| ORG | 我团队的 |
| ALL | 全部 |

### 返回字段

同 [plan list 返回字段](#返回字段说明)

### 示例

```bash
# 查看团队本周计划
mcm plan my -t ORG --start "2026-03-09 00:00:00" --end "2026-03-15 23:59:59" -s 100 -f json

# 查看待我处理的计划
mcm plan my -t TODO -f json
```

---

## plan detail - 计划详情

查看指定计划的详细信息。

```
mcm plan detail <计划ID> [-f json]
```

### 参数

| 参数 | 说明 | 是否必填 |
|---|---|---|
| 计划ID | 计划的唯一标识 | 是 |
| `-f, --format <格式>` | 输出格式 | 否 |

### 返回字段说明

| 字段名 | 类型 | 说明 |
|---|---|---|
| id | Integer | 计划ID |
| name | String | 计划名称 |
| orgPath | String | 归属部门路径 |
| creator | Object | 创建人信息，含 mis、name、orgId、orgName、orgPath、orgNamePath、avatarUrl |
| approveLevel | Integer | 当前审批节点级别（从 1 开始） |
| status | Integer | 状态数字码（见[计划状态枚举](#计划状态枚举值)） |
| changeMode | Integer | 变更方式（见[变更方式枚举](#变更方式枚举值)） |
| templateId | Integer | 模板ID |
| planBase | Object | 计划基本信息，含 env（环境列表）、changeType（变更类型）、riskLevel（风险等级）、scene（变更场景）、background（变更背景） |
| planContent | Object | 变更内容，含 appkey、description、effect、rollbackPlan、testReport、onesLink、domain、gitAddr、verify、checklist、sop、grayPlan、observationIndicators |
| planApproves | List\<Object\> | 审批人列表，每项含 user（审批人信息）、level（审批级别）、status（审批状态，见[审批状态枚举](#审批状态枚举值)）、remark、type（审批类型，见[审批类型枚举](#审批类型枚举值)）、operateTime |
| planNotice | Object | 周知信息，含 groups（群组列表）、content（周知内容）、handleGroup（处理群） |
| planSteps | List\<Object\> | 步骤列表，字段同 [plan steps 返回字段](#返回字段说明-2) |
| planStepChanges | List\<Object\> | 步骤变更详情，含 planId、stepId、env、tool、type、resource、appKey、operator、status（0=待执行 1=进行中 2=成功 3=失败）、changeDetails |
| onesIds | List\<Integer\> | 关联的 Ones 工作项ID列表 |
| planStartTime | Date | 预计开始时间 |
| planEndTime | Date | 预计结束时间 |
| createTime | Date | 创建时间 |
| updateTime | Date | 最后更新时间 |

---

## plan steps - 计划步骤

查看计划的步骤列表。

```
mcm plan steps <计划ID> [-f json]
```

### 参数

| 参数 | 说明 | 是否必填 |
|---|---|---|
| 计划ID | 计划的唯一标识 | 是 |
| `-f, --format <格式>` | 输出格式 | 否 |

### 返回字段说明

返回数组，每个元素包含：

| 字段名 | 类型 | 说明 |
|---|---|---|
| id | Integer | 步骤ID |
| seq | Integer | 步骤序号（内部排序用，可为 null） |
| index | Integer | 步骤展示序号（从 1 开始） |
| title | String | 步骤名称 |
| tool | String | 步骤关联工具名称（如 "Plus"、"Lion"、"Rds"，可为空） |
| stepType | String | 步骤类型（见[步骤类型枚举](#步骤类型枚举值)） |
| action | String | 步骤操作内容描述（HTML 格式） |
| status | Integer | 步骤状态数字码（见[步骤状态枚举](#步骤状态枚举值)） |
| allowedOperator | List\<String\> | 允许操作的人员 MIS 号列表 |
| operator | String | 实际操作人 MIS 号（步骤开始后填入） |
| inspector | String | 验收人 MIS 号 |
| autoFinish | Boolean | 是否自动完成（如 Plus 步骤发布完成后自动结束） |
| autoStart | Boolean | 是否自动开始 |
| forbiddenDeleteStep | Boolean | 是否禁止删除该步骤 |
| stepOperation | Object | 步骤内的操作项详情（工具相关数据，如 Plus 的发布项、Lion 的配置项等） |
| stepDependence | List\<Object\> | 步骤依赖关系（可为 null） |
| remark | String | 步骤备注（可为 null） |
| estimateStartTime | Date | 预计开始时间（可为 null） |
| estimateEndTime | Date | 预计结束时间（可为 null） |
| actualStartTime | Date | 实际开始时间（步骤开始后填入） |
| actualEndTime | Date | 实际结束时间（步骤完成后填入） |
| createTime | Date | 步骤创建时间 |
| updateTime | Date | 步骤最后更新时间 |

---

## plan progress - 计划进展

查看计划的进展流程，包括审批流程和操作记录。

```
mcm plan progress <计划ID> [-f json]
```

### 参数

| 参数 | 说明 | 是否必填 |
|---|---|---|
| 计划ID | 计划的唯一标识 | 是 |
| `-f, --format <格式>` | 输出格式 | 否 |

### 返回字段说明

返回数组，每个阶段节点包含：

| 字段名 | 类型 | 说明 |
|---|---|---|
| name | String | 阶段名称（如 "提交人"、"1级审核人"、"变更步骤(共N步)"、"完成"） |
| status | String | 阶段状态枚举值（见[进展阶段状态枚举](#进展阶段状态枚举值)，可为 null） |
| statusCn | String | 阶段状态中文名称（如 "已提交"、"已通过"、"进行中"） |
| description | String | 阶段描述（可为 null） |
| operateTime | Date | 阶段操作时间（可为 null） |
| approveType | String | 审批类型（见[审批类型枚举](#审批类型枚举值)，仅审核阶段有值，其他为 null） |
| userOperations | List\<Object\> | 各用户的操作记录，每项含：operator（操作人对象，含 mis、uid、name、orgNamePath）、status（操作状态枚举值，见[进展阶段状态枚举](#进展阶段状态枚举值)，可为 null）、comment（备注内容，撤销/驳回理由）、operateTime（操作时间） |

### 如何提取撤销/驳回理由

遍历返回数组中每个阶段的 `userOperations` 数组，查找 `comment` 字段。终止计划的撤销理由格式为 `撤销理由:xxx`，驳回理由格式为 `驳回理由:xxx`。

---

## plan search - 搜索计划

通过开放接口搜索变更计划，需指定用户。

```
mcm plan search -u <MIS号> [选项]
```

### 参数

| 参数 | 说明 | 默认值 |
|---|---|---|
| `-u, --user <MIS号>` | 用户 MIS 号（**必填**） | - |
| `-t, --type <查询类型>` | 查询类型（见下表） | ALL |
| `-p, --page <页码>` | 页码 | 1 |
| `-s, --page-size <条数>` | 每页条数 | 10 |
| `-f, --format <格式>` | 输出格式 | json |

### 查询类型枚举值

| 值 | 含义 |
|---|---|
| ALL | 全部 |
| CREATED | 该用户创建的 |
| OPERATING | 该用户操作中的 |
| CC | 抄送给该用户的 |

### 返回字段

同 [plan list 返回字段](#返回字段说明)

---

## plan calendar - 变更日历

按组织和时间范围查询变更日历，三个必填参数。

```
mcm plan calendar --org <组织路径> --start <开始时间> --end <结束时间> [选项]
```

### 参数

| 参数 | 说明 | 是否必填 | 默认值 |
|---|---|---|---|
| `--org <组织路径>` | 组织路径 ID 链路（如 "100046-150042-1573"） | 是 | - |
| `--start <开始时间>` | 开始时间 | 是 | - |
| `--end <结束时间>` | 结束时间 | 是 | - |
| `--status <状态列表>` | 状态列表（多个用逗号分隔，见[计划状态枚举](#计划状态枚举值)） | 否 | - |
| `--risk <风险等级列表>` | 风险等级列表（多个用逗号分隔，见[风险等级枚举](#风险等级枚举值)） | 否 | - |
| `--change-mode <变更方式>` | 变更方式（1=仅白屏变更，2=含黑屏变更） | 否 | - |
| `-p, --page <页码>` | 页码 | 否 | 1 |
| `-s, --page-size <条数>` | 每页条数 | 否 | 10 |
| `-f, --format <格式>` | 输出格式 | 否 | json |

### 返回字段

同 [plan list 返回字段](#返回字段说明)

---

## plan count - 计划统计

查看当前用户的计划数量统计。

```
mcm plan count -f json
```

### 返回字段说明

| 字段名 | 类型 | 说明 |
|---|---|---|
| launched | Long | 我发起的数量 |
| todo | Long | 待我处理的数量 |
| done | Long | 我已处理的数量 |
| org | Long | 我团队发起的数量 |
| all | Long | 全部变更数量 |

---

## plan status - 状态列表

查看所有可用的计划状态值及描述。

```
mcm plan status -f json
```

### 返回字段说明

返回数组，每个元素包含：

| 字段名 | 类型 | 说明 |
|---|---|---|
| code | Integer | 状态数字码 |
| status | String | 状态枚举值（如 AUDITING、REJECTED） |
| statusCn | String | 状态中文名称 |

---

## plan notice-preview - 周知详情

查询变更计划的周知详情，包含周知群列表、处理群信息、抄送人列表及周知预览内容。

```
mcm plan notice-preview <计划ID> [-f json]
```

### 参数

| 参数 | 说明 | 是否必填 |
|---|---|---|
| 计划ID | 计划的唯一标识 | 是 |
| `-f, --format <格式>` | 输出格式（json/table/md） | 否 |

### 返回字段说明（`PlanNoticePreviewVO`）

| 字段名 | 类型 | 说明 |
|---|---|---|
| planId | Integer | 变更计划 ID |
| noticeGroup | List\<NoticeGroupVO\> | 周知群列表 |
| handleGroup | NoticeGroupVO | 变更处理群信息 |
| isInHandleGroup | Boolean | 当前用户是否在处理群中 |
| content | String | 周知消息原始内容（模板变量替换前） |
| previewContent | String | 周知消息预览内容（模板变量替换后的渲染结果） |
| cc | List\<UserDTO\> | 抄送人列表 |
| nginxCluster | String | Nginx 集群标识 |
| handleGroupStatus | Integer | 处理群状态：`0`=未建群 / `1`=已删除 / `2`=群存在 |

#### 嵌套对象：`NoticeGroupVO`

| 字段名 | 类型 | 说明 |
|---|---|---|
| id | String | 大象群 ID |
| name | String | 群名称 |
| size | Integer | 群成员数量 |

#### 嵌套对象：`UserDTO`

| 字段名 | 类型 | 说明 |
|---|---|---|
| mis | String | 用户 MIS 号 |
| uid | String | 员工 ID |
| name | String | 姓名 |
| orgId | String | 部门 ID |
| orgName | String | 部门名称 |
| orgPath | String | 组织路径（ID路径） |
| orgNamePath | String | 组织名称路径 |
| avatarUrl | String | 头像 URL |
| jobStatusId | Integer | 在职状态：`15`=在职 / `16`=离职 |
| isMaoyan | Boolean | 是否为猫眼员工 |

### 示例

```bash
# 查询计划 981629 的周知详情
mcm plan notice-preview 981629 -f json

# 以表格形式查看
mcm plan notice-preview 981629 -f table
```

---

## plan start - 启动计划

启动变更计划，使计划从「待变更(WAIT_RUNNING)」进入「变更中(RUNNING)」状态。

```
mcm plan start <planId> [-y]
```

### 参数

| 参数 | 说明 | 是否必填 |
|---|---|---|
| planId | 计划 ID | 是 |
| `-y, --yes` | 跳过交互式确认 | 否 |
| `-f, --format <格式>` | 输出格式 | 否 |

### 示例

```bash
mcm plan start 12345 -y
```

---

## plan step-check - 步骤执行前检查

在开始某个步骤之前，先调用此命令检查是否满足执行条件（例如依赖步骤是否已完成、配置是否合规等）。

```
mcm plan step-check <stepId>
```

### 参数

| 参数 | 说明 | 是否必填 |
|---|---|---|
| stepId | 步骤 ID | 是 |
| `-f, --format <格式>` | 输出格式 | 否 |

### 返回字段说明

返回数组，每个检查项包含：

| 字段名 | 类型 | 说明 |
|---|---|---|
| result | Boolean | 该检查项是否通过 |
| level | String | 检查等级：`ERROR`（阻塞，必须处理）/ `WARNING`（警告，可确认继续） |
| msg | String | 检查结果描述 |

**使用规则**：
- 返回空数组 → 检查全部通过，可直接调用 `plan step-start`
- 存在 `level: "ERROR"` 项 → **必须先解决**，不能强行开始步骤
- 仅存在 `level: "WARNING"` 项 → 告知用户风险，用户确认后可继续

### 示例

```bash
mcm plan step-check 67890 -f json
```

---

## plan step-start - 开始步骤

将步骤状态从「待执行(WAIT_EXECUTING)」推进到「执行中(EXECUTING)」。执行前请先调用 `plan step-check` 确认无 ERROR 级别阻塞项。

```
mcm plan step-start <stepId> [-y]
```

### 参数

| 参数 | 说明 | 是否必填 |
|---|---|---|
| stepId | 步骤 ID | 是 |
| `-y, --yes` | 跳过交互式确认 | 否 |
| `-f, --format <格式>` | 输出格式 | 否 |

### 示例

```bash
mcm plan step-start 67890 -y
```

---

## plan step-finish - 结束步骤

将步骤从「执行中(EXECUTING)」标记为成功或失败。

```
mcm plan step-finish <stepId> --code <3|4> [选项]
```

### 参数

| 参数 | 说明 | 是否必填 | 默认值 |
|---|---|---|---|
| stepId | 步骤 ID | 是 | - |
| `--code <code>` | 执行结果码：`3`=成功(EXECUTE_SUCCEED)，`4`=失败(EXECUTE_FAILED) | 是 | - |
| `--comment <comment>` | 执行备注（摘要或失败原因） | 否 | - |
| `--notice` | 发送步骤周知消息（默认不周知） | 否 | false |
| `--notice-content <content>` | 周知消息内容（仅 `--notice` 时有效） | 否 | - |
| `--co-work <coWork>` | 协作方标识，写入备注末尾 | 否 | `mcm-ai` |
| `--data <json>` | 完整请求体 JSON（覆盖其他参数） | 否 | - |
| `-y, --yes` | 跳过交互式确认 | 否 | - |
| `-f, --format <格式>` | 输出格式 | 否 | - |

### 请求体结构（`--data` 用法）

```json
{
  "code": 3,
  "comment": "执行摘要",
  "coWork": "mcm-ai",
  "stepNotice": {
    "isNotice": false,
    "content": ""
  }
}
```

| 字段 | 类型 | 说明 |
|---|---|---|
| `code` | Integer | `3`=EXECUTE_SUCCEED（成功），`4`=EXECUTE_FAILED（失败） |
| `comment` | String | 执行备注，后端会自动追加 ` --Co-Worked-By: <coWork>` |
| `coWork` | String | 协作方标识（如 `mcm-ai`），可为空 |
| `stepNotice.isNotice` | Boolean | 是否发送周知，**默认 false** |
| `stepNotice.content` | String | 周知内容（`isNotice=true` 时填写） |

### 示例

```bash
# 标记步骤成功，附带摘要
mcm plan step-finish 67890 --code 3 --comment "部署完成，服务正常" -y

# 标记步骤失败，附带原因
mcm plan step-finish 67890 --code 4 --comment "部署超时，回滚中" -y

# 使用 --data 传入完整结构
mcm plan step-finish 67890 --data '{"code":3,"comment":"执行完成","coWork":"mcm-ai","stepNotice":{"isNotice":false}}' -y
```

---

## template list - 模板列表

查询变更模板列表。

```
mcm template list [选项]
```

### 参数

| 参数 | 说明 | 默认值 |
|---|---|---|
| `-p, --page <页码>` | 页码 | 1 |
| `-s, --page-size <条数>` | 每页条数 | 10 |
| `-n, --name <名称>` | 模板名称（模糊匹配） | - |
| `--org <组织路径>` | 组织路径 ID 链路（如 "100046-150042-1573"） | - |
| `--admin <管理员>` | 模板管理员 MIS 号 | - |
| `--type <模板类型>` | 模板类型（见[模板类型枚举](#模板类型枚举值)） | - |
| `-f, --format <格式>` | 输出格式 | json |

### 返回字段说明

| 字段名 | 类型 | 说明 |
|---|---|---|
| id | Integer | 模板ID |
| name | String | 模板名称 |
| orgPath | String | 归属部门路径 |
| orgName | String | 归属部门名称 |
| type | Integer | 模板类型（见[模板类型枚举](#模板类型枚举值)） |
| changeMode | Integer | 变更方式（见[变更方式枚举](#变更方式枚举值)） |
| description | String | 模板描述 |
| admins | List\<Object\> | 管理员列表，每项含 mis、name |
| createTime | Date | 创建时间 |
| updateTime | Date | 最后更新时间 |

---

## template detail - 模板详情

查看模板的详细信息，包括步骤模板。

```
mcm template detail <模板ID> [-f json]
```

### 参数

| 参数 | 说明 | 是否必填 |
|---|---|---|
| 模板ID | 模板的唯一标识 | 是 |
| `-f, --format <格式>` | 输出格式 | 否 |

### 返回字段说明

| 字段名 | 类型 | 说明 |
|---|---|---|
| id | Integer | 模板ID |
| name | String | 模板名称 |
| orgPath | String | 归属部门路径 |
| orgName | String | 归属部门名称 |
| type | Integer | 模板类型（见[模板类型枚举](#模板类型枚举值)） |
| changeMode | Integer | 变更方式（见[变更方式枚举](#变更方式枚举值)） |
| description | String | 模板描述 |
| advanceSettings | Object | 高级设置（包含审批逾期提醒、周知策略等配置） |
| admins | List\<String\> | 管理员 MIS 号列表 |
| baseFields | List\<Object\> | 基础信息字段配置列表 |
| approveFields | List\<Object\> | 审核字段配置列表 |
| noticeFields | List\<Object\> | 周知字段配置列表 |
| contentFields | List\<Object\> | 变更内容字段配置列表 |
| steps | List\<Object\> | 步骤模板列表，每项含 id、title、tool、stepType（见[步骤类型枚举](#步骤类型枚举值)）、action、allowedOperator、forbiddenDeleteStep、stepOperation |
| templateContent | Object | 变更内容模板 |
| createTime | Date | 创建时间 |
| updateTime | Date | 最后更新时间 |

---

## template history - 模板历史

查看模板的历史版本记录。

```
mcm template history <模板ID> [-p 页码] [-s 每页条数] [-f json]
```

### 参数

| 参数 | 说明 | 默认值 |
|---|---|---|
| 模板ID | 模板的唯一标识（**必填**） | - |
| `-p, --page <页码>` | 页码 | 1 |
| `-s, --page-size <条数>` | 每页条数 | 10 |
| `-f, --format <格式>` | 输出格式 | json |

### 返回字段说明

| 字段名 | 类型 | 说明 |
|---|---|---|
| id | Integer | 历史记录ID |
| operator | String | 操作人 MIS 号 |
| operationType | String | 操作类型（CREATE=创建，UPDATE=更新） |
| createTime | Date | 操作时间 |
| remark | String | 备注说明 |

---

## template used - 最近使用的模板

查看指定用户最近使用的模板。

```
mcm template used -u <MIS号> [-f json]
```

### 参数

| 参数 | 说明 | 是否必填 |
|---|---|---|
| `-u, --user <MIS号>` | 用户 MIS 号 | 是 |
| `-f, --format <格式>` | 输出格式 | 否 |

### 返回字段说明

返回数组，每个元素包含：

| 字段名 | 类型 | 说明 |
|---|---|---|
| id | Integer | 模板ID |
| name | String | 模板名称 |
| orgPath | String | 归属部门路径 |
| orgName | String | 归属部门名称 |
| type | Integer | 模板类型（见[模板类型枚举](#模板类型枚举值)） |

---

## plan create - 创建计划草稿

创建变更计划草稿，计划默认为**规划中**状态，发起人从当前登录 SSO 中自动获取。

```
mcm plan create --data <完整JSON> [-y]
```

> ⚠️ **注意**：`plan create` 现在**仅支持 `--data` 模式**，`--data` 为必填参数。

**创建计划前校验**（推荐）：
- **创建计划前可先调用 `mcm plan validate` 校验参数**
- 校验通过后再执行 `mcm plan create` 创建计划
- 如果校验失败，根据返回的错误信息修改参数后重新校验，直到通过后再创建

### 参数

| 参数 | 说明 | 是否必填 | 默认值 |
|---|---|---|---|
| `--data <json>` | 完整请求体 JSON 字符串（见下方结构说明） | 是 | - |
| `-y, --yes` | 跳过交互式确认 | 否 | - |
| `-f, --format <格式>` | 输出格式 | 否 | json |

### 请求体结构（`--data` 必填）
使用 `--data` 参数创建计划时，JSON 请求体**必须包含**以下字段：
| 字段路径 | 类型 | 必填 | 说明 |
|---------|------|------|------|
| `name` | String | 是 | 计划名称（最多100字符） |
| `templateId` | Number | 是 | 模板ID |
| `baseFields` | Array | 是 | 基础信息字段数组，**必须包含以下5个identify**： |
| ├─ `env` | String | 是 | 环境：`prod`/`staging`/`test`/`dev` |
| ├─ `riskLevel` | String | 是 | 风险等级：`低风险`/`高风险` |
| ├─ `changeType` | String | 是 | 变更类型：`常规变更`/`紧急变更` |
| ├─ `scene` | String | 是 | 变更场景：`代码发布`/`配置变更`/`数据变更`等 |
| └─ `period` | String | 是 | 变更时段：`yyyy-MM-dd HH:mm:ss,yyyy-MM-dd HH:mm:ss` |
| `approveFields` | Array | 是 | 审批人字段数组，**必须包含**： |
| └─ `firstAuditor` | String | 是 | 一级审批人MIS，多个用逗号分隔 |
| `noticeFields` | Array | 是 | 周知字段数组，**必须包含以下4个identify**： |
| ├─ `noticeObject` | String | 是 | 周知群ID，多个用逗号分隔 |
| ├─ `noticeContent` | String | 是 | 变更内容周知 |
| ├─ `cc` | String | 是 | 抄送人MIS（可为空字符串 `""`） |
| └─ `handleGroup` | String | 是 | 处理群策略：`2`=按计划建群，`1`=不建群 |
| `contentFields` | Array | 是 | 变更内容字段数组，**必须包含**： |
| └─ `description` | String | 是 | 变更描述，HTML格式如 `<p>描述内容</p>` |
| `commonEditor` | Object | 否 | 协同处理人配置（可选）： |
| ├─ `isAllowCommonEdit` | Boolean | 否 | 是否允许协同编辑，默认 `true` |
| └─ `editor` | Array | 否 | 协同处理人数组，每项为 `{ "mis": "用户MIS号" }` 格式，可为空 |
| `steps` | Array | 是 | 步骤数组，**至少包含一个步骤**，详见下方示例 |

> ⚠️ **常见错误**：缺少 `period`、`cc`、`handleGroup` 或 `steps` 会导致创建失败。即使某些字段无实际值，也需传入空字符串或空数组占位。

`--data` 直接传递完整 JSON 请求体，contentFields中支持的identify类型较多，可按需传递，JSON结构示例如下：

```json
{
  "name": "应用发布-2026-03-17",
  "templateId": 123,
  "baseFields": [
    { "identify": "env",        "value": "prod" },
    { "identify": "riskLevel",  "value": "低风险" },
    { "identify": "changeType", "value": "常规变更" },
    { "identify": "scene",      "value": "代码发布" },
    { "identify": "period",     "value": "2026-03-17 22:00:00,2026-03-17 23:00:00" }
  ],
  "approveFields": [
    { "identify": "firstAuditor",  "value": "zhangsan,lisi" },
    { "identify": "secondAuditor", "value": "lisi" },
    { "identify": "thirdAuditor",  "value": "wangwu" }
  ],
  "noticeFields": [
    { "identify": "noticeObject",  "value": "64011214985" },
    { "identify": "noticeContent", "value": "测试变更内容周知" },
    { "identify": "cc",            "value": "qinwei05" },
    { "identify": "handleGroup",   "value": "2" }
  ],
  "contentFields": [
    { "identify": "description",   "value": "<p>变更描述内容</p>" },
    { "identify": "effect",        "value": "{\"hasEffect\":false,\"effect\":\"<p>变更影响说明</p>\",\"effectScope\":[]}" },
    { "identify": "testReport",    "value": "{\"radioValue\":true,\"textValue\":\"<p>测试结论：通过</p>\"}" },
    { "identify": "rollbackPlan",  "value": "{\"radioValue\":true,\"textValue\":\"<p>回滚方案说明</p>\"}" },
    { "identify": "grayPlan",      "value": "{\"radioValue\":true,\"textValue\":\"<p>灰度方案说明</p>\"}" }
  ],
  "commonEditor": {
    "isAllowCommonEdit": true,
    "editor": [
      { "mis": "zhangsan" },
      { "mis": "lisi" }
    ]
  },
  "steps": [
    {
      "title": "步骤标题",
      "tool": "Avatar",
      "action": "变更说明",
      "stepType": "NORMAL",
      "allowedOperator": ["SPONSOR"],
      "stepOperation": {
        "items": []
      }
    }
  ]
}
```

**`steps` 字段说明：**

步骤参数详见 [plan-create-api-schema.md](plan-create-api-schema.md#steps) 文档。

**`contentFields` 字段说明：**

当前 `plan create` 命令在 `--data` 模式下，现支持以下 identify：

| identify | value 格式 | 说明 |
|---|---|---|
| `description` | HTML 字符串 | 变更描述，如 `"<p>变更描述内容</p>"` |
| `effect` | **JSON 字符串** | 变更影响，格式：`{"hasEffect":false,"effect":"<p>影响说明</p>","effectScope":[]}`。`effectScope` 为影响的部门 OrgID 列表 |
| `testReport` | **JSON 字符串** | 测试结果，格式：`{"radioValue":true,"textValue":"<p>测试结论</p>"}` |
| `rollbackPlan` | **JSON 字符串** | 回滚方案，格式：`{"radioValue":true,"textValue":"<p>回滚方案</p>"}` |
| `grayPlan` | **JSON 字符串** | 灰度方案，格式：`{"radioValue":true,"textValue":"<p>灰度方案</p>"}` |
| `background` | HTML 字符串 | 变更背景说明 |
| `onesLink` | String | Ones需求链接，如 `https://ones.sankuai.com/xxx` |
| `onesIssue` | String | Ones工作项ID，如 `93823019` |
| `domain` | String | 变更域名，如 `mcm.mws.sankuai.com` |
| `gitAddr` | String | 代码仓库地址，如 `ssh://git@git.sankuai.com/xxx/xxx.git` |
| `verify` | HTML 字符串 | 发布验证步骤说明 |
| `sop` | String | 操作SOP文档链接或说明 |
| `checkList` | **JSON 字符串** | 通用自检项，格式：`[{"checked":true,"label":"检查项1"}]` |
| `checkListAfterChange` | **JSON 字符串** | 变更后检查项，格式同 `checkList` |
| `changeServiceDetail` | **JSON 字符串** | 变更服务详情，服务列表配置 |
| `nginxCluster` | String | Nginx集群名称，多个用逗号分隔 |
| `observationIndicators` | String | 观测指标配置 |
| `alarmMonitor` | **JSON 字符串** | 告警监控配置，格式：`{"type":"AUTO_BY_PLAN","levels":["P0","P1"],"enableAppKeyAlarm":true}` |

**注意**：`effect`、`testReport`、`rollbackPlan`、`grayPlan`、`alarmMonitor`、`checkList`、`checkListAfterChange`、`changeServiceDetail` 的 value 必须是 JSON 字符串（需序列化后传递），而非普通文本。

**`noticeFields` 字段说明：**

| identify | value 格式 | 说明 |
|---|---|---|
| `noticeObject` | String | 周知群 ID，多个用逗号分隔 |
| `noticeContent` | String | 变更内容说明 |
| `cc` | String | 抄送人 MIS，多个用逗号分隔 |
| `handleGroup` | String | 处理群策略：`"2"`=按计划建群，`"1"`=不建群 |

### 返回字段说明

返回创建成功的完整计划详情（同 [plan detail 返回字段](#返回字段说明-1)），关键字段：

| 字段名 | 类型 | 说明 |
|---|---|---|
| id | Integer | 创建的计划 ID |
| name | String | 计划名称 |
| status | Integer | 计划状态（创建后为 9=规划中） |
| templateId | Integer | 所用模板 ID |

### 示例

```bash
# 使用 --data 传入完整 JSON 请求体
mcm plan create --data '{"name":"应用发布-2026-03-17","templateId":123,"baseFields":[{"identify":"env","value":"prod"},{"identify":"riskLevel","value":"低风险"},{"identify":"changeType","value":"常规变更"},{"identify":"scene","value":"代码发布"},{"identify":"period","value":"2026-03-17 22:00:00,2026-03-17 23:00:00"}],"approveFields":[{"identify":"firstAuditor","value":"zhangsan"}],"noticeFields":[{"identify":"noticeContent","value":"发布说明"}],"contentFields":[{"identify":"description","value":"变更描述"}]}' -y

# 使用 --data 传入包含协同处理人的完整 JSON 请求体
mcm plan create --data '{"name":"应用发布-2026-03-17","templateId":123,"baseFields":[{"identify":"env","value":"prod"},{"identify":"riskLevel","value":"低风险"},{"identify":"changeType","value":"常规变更"},{"identify":"scene","value":"代码发布"},{"identify":"period","value":"2026-03-17 22:00:00,2026-03-17 23:00:00"}],"approveFields":[{"identify":"firstAuditor","value":"zhangsan"}],"noticeFields":[{"identify":"noticeContent","value":"发布说明"}],"contentFields":[{"identify":"description","value":"变更描述"}],"commonEditor":{"isAllowCommonEdit":true,"editor":[{"mis":"zhangsan"},{"mis":"lisi"}]}}' -y
```

> 📝 **协同处理人说明**：
> - `commonEditor` 字段可选，用于设置可以协同编辑该计划的人员
> - `isAllowCommonEdit` 默认为 `true`，允许协同处理人修改计划内容
> - `editor` 是一个数组，每个元素为 `{ "mis": "用户MIS号" }` 格式
> - 如果不需要设置协同处理人，可以省略 `commonEditor` 字段或传入空对象 `{}`

---

## plan update - 更新计划草稿

更新已存在的变更计划草稿，planId 必填，其余字段均可选。支持更新步骤配置（`--steps` 或 `--data` 模式下）。

```
mcm plan update -p <计划ID> [选项]
```

| 参数 | 说明 | 是否必填 | 默认值 |
|---|---|---|---|
| `-p, --plan-id <id>` | 计划 ID | 是 | - |
| `-n, --name <名称>` | 计划名称（最多 100 字符） | 否 | - |
| `--env <env>` | 变更环境（见[环境枚举](#环境枚举值)） | 否 | - |
| `--risk <risk>` | 风险等级（见[风险等级枚举](#风险等级枚举值)） | 否 | - |
| `--type <type>` | 变更类型（见[变更类型枚举](#变更类型枚举值)） | 否 | - |
| `--scene <scene>` | 变更场景，多个用逗号分隔（见[变更场景枚举](#变更场景枚举值)） | 否 | - |
| `--start <时间>` | 计划开始时间（yyyy-MM-dd HH:mm:ss），须与 `--end` 同时提供 | 否 | - |
| `--end <时间>` | 计划结束时间（yyyy-MM-dd HH:mm:ss），须与 `--start` 同时提供 | 否 | - |
| `--first-auditor <mis>` | 一级审批人 MIS，多个用逗号分隔 | 否 | - |
| `--second-auditor <mis>` | 二级审批人 MIS，多个用逗号分隔 | 否 | - |
| `--third-auditor <mis>` | 三级审批人 MIS，多个用逗号分隔 | 否 | - |
| `--notice-group <groupId>` | 周知群 ID，多个用逗号分隔 | 否 | - |
| `--notice-content <content>` | 变更内容周知 | 否 | - |
| `--cc <mis>` | 抄送人 MIS，多个用逗号分隔 | 否 | - |
| `--common-editor <mis>` | 协同处理人 MIS，多个用逗号分隔；`isAllowCommonEdit` 默认为 `true` | 否 | - |
| `--description <desc>` | 变更描述 | 否 | - |
| `--effect <effect>` | 变更影响，**必须是 JSON 字符串**格式：`{"hasEffect":false,"effect":"<p>影响说明</p>","effectScope":[]}` | 否 | - |
| `--rollback <plan>` | 回滚方案，**必须是 JSON 字符串**格式：`{"radioValue":true,"textValue":"<p>回滚方案说明</p>"}` | 否 | - |
| `--steps <json>` | 步骤列表 JSON 字符串（见[步骤参数文档](plan-create-api-schema.md#steps)） | 否 | - |
| `--data <json>` | 完整请求体 JSON 字符串（覆盖其他参数） | 否 | - |
| `-y, --yes` | 跳过交互式确认 | 否 | - |

### 请求体结构（`--data` 用法）

> ⚠️ **CLI 限制**：即使使用 `--data` 传入完整 JSON，`-p <计划ID>` 参数仍然**必须显式提供**。

与 `plan create` 结构相同。`--plan-id` 参数必填（会自动注入到请求体）。后端支持部分字段更新，未传递的字段将保留原有数据：

```json
{
  "name": "更新后的计划名称",
  "baseFields": [
    { "identify": "riskLevel", "value": "高风险" }
  ],
  "commonEditor": {
    "isAllowCommonEdit": true,
    "editor": [
      { "mis": "zhangsan" },
      { "mis": "lisi" }
    ]
  },
  "steps": [
    {
      "title": "更新后的步骤",
      "tool": "Plus",
      "stepType": "PLUS",
      "allowedOperator": ["SPONSOR"],
      "stepOperation": { "items": [] }
    }
  ]
}
```

### 示例

```bash
# 更新计划时间
mcm plan update -p 456 --start "2026-03-17 22:00:00" --end "2026-03-17 23:00:00" -y

# 更新风险等级和审批人
mcm plan update -p 456 --risk 高风险 --first-auditor zhangsan -y

# 更新协同处理人
mcm plan update -p 456 --common-editor "zhangsan,lisi" -y

# 使用 --data 更新步骤
mcm plan update -p 456 --data '{"steps":[{"title":"新步骤","tool":"Plus","stepType":"PLUS","allowedOperator":["SPONSOR"],"stepOperation":{"items":[]}}]}' -y

# 使用 --data 更新协同处理人配置
mcm plan update -p 456 --data '{"commonEditor":{"isAllowCommonEdit":true,"editor":[{"mis":"zhangsan"},{"mis":"lisi"}]}}' -y
```

---

## plan validate - 校验计划草稿

校验变更计划草稿是否符合要求，不会创建计划。

```
mcm plan validate --data <完整JSON>
```

> ⚠️ **注意**：`plan validate` 现在**仅支持 `--data` 模式**，`--data` 为必填参数。

### 参数

| 参数 | 说明 | 是否必填 | 默认值 |
|---|---|---|---|
| `--data <json>` | 完整请求体 JSON 字符串（见下方结构说明） | 是 | - |
| `-f, --format <格式>` | 输出格式 | 否 | json |

### 请求体结构（`--data` 必填）

与 `plan create` 相同，参考上方 `plan create` 章节的请求体结构说明。

### 返回字段说明

| 字段名 | 类型 | 说明 |
|---|---|---|
| passed / success / valid | Boolean | 是否通过校验 |
| message | String | 失败原因（如有） |
| errors | Array | 错误详情数组（如有） |

### 示例

```bash
# 使用 --data 校验完整请求体
mcm plan validate --data '{"name":"测试计划","templateId":123,"baseFields":[{"identify":"env","value":"prod"},{"identify":"riskLevel","value":"低风险"},{"identify":"changeType","value":"常规变更"},{"identify":"scene","value":"代码发布"},{"identify":"period","value":"2026-03-17 22:00:00,2026-03-17 23:00:00"}],"approveFields":[{"identify":"firstAuditor","value":"zhangsan"}],"noticeFields":[{"identify":"noticeContent","value":"发布说明"}],"contentFields":[{"identify":"description","value":"变更描述"}]}'
```

---

## plan submit - 提交变更计划

将变更计划从「规划中(PLANNING)」状态提交，进入「待审核(AUDITING)」流程。

```
mcm plan submit <id> [-y]
```

### 参数

| 参数 | 说明 | 是否必填 |
|---|---|---|
| id | 计划 ID | 是 |
| `-y, --yes` | 跳过交互式确认 | 否 |
| `-f, --format <格式>` | 输出格式（json/table/md） | 否 |

### 说明

- 计划必须处于**规划中(PLANNING)**状态才能提交，否则接口会返回错误
- 提交后计划状态变为**待审核(AUDITING)**，进入审批流程
- 提交前建议先用 `mcm plan validate` 校验计划草稿，确认无误后再提交

### 示例

```bash
# 提交计划（带确认提示）
mcm plan submit 12345

# 跳过确认直接提交
mcm plan submit 12345 -y

# 以 JSON 格式输出结果
mcm plan submit 12345 -y -f json
```

---

## template create - 创建模板

专用接口创建变更模板。`baseFields`、`approveFields`、`noticeFields`、`contentFields`、`steps` 等字段结构与 `plan create` 一致。

```
mcm template create -n <模板名称> [选项]
```

### 参数

> `--data` 用法：直接传递完整 JSON 请求体覆盖以上所有参数，见下方请求体结构说明。`name` 在 `--data` 模式下为必填。
> ⚠️ **CLI 限制**：即使使用 `--data` 传入完整 JSON，`-n <名称>` 参数仍然**必须显式提供**。

| 参数 | 说明 | 是否必填 | 默认值 |
|---|---|---|---|
| `-n, --name <名称>` | 模板名称（最多 100 字符） | 是 | - |
| `-d, --description <描述>` | 模板描述（最多 200 字符） | 否 | - |
| `--env <env>` | 变更环境（见[环境枚举](#环境枚举值)） | 否 | - |
| `--risk <risk>` | 风险等级（见[风险等级枚举](#风险等级枚举值)） | 否 | - |
| `--type <type>` | 变更类型（见[变更类型枚举](#变更类型枚举值)） | 否 | - |
| `--scene <scene>` | 变更场景，多个用逗号分隔（见[变更场景枚举](#变更场景枚举值)） | 否 | - |
| `--first-auditor <mis>` | 一级审批人 MIS，多个用逗号分隔 | 否 | - |
| `--second-auditor <mis>` | 二级审批人 MIS，多个用逗号分隔 | 否 | - |
| `--third-auditor <mis>` | 三级审批人 MIS，多个用逗号分隔 | 否 | - |
| `--notice-group <groupId>` | 周知群 ID，多个用逗号分隔 | 否 | - |
| `--notice-content <content>` | 变更内容周知 | 否 | - |
| `--cc <mis>` | 抄送人 MIS，多个用逗号分隔 | 否 | - |
| `--description-field <desc>` | 变更描述（注意区别于 `-d`） | 否 | - |
| `--effect <effect>` | 变更影响，**必须是 JSON 字符串**格式：`{"hasEffect":false,"effect":"<p>影响说明</p>","effectScope":[]}` | 否 | - |
| `--rollback <plan>` | 回滚方案，**必须是 JSON 字符串**格式：`{"radioValue":true,"textValue":"<p>回滚方案说明</p>"}` | 否 | - |
| `--steps <json>` | 步骤列表 JSON 字符串（见[步骤参数文档](plan-create-api-schema.md#steps)） | 否 | - |
| `--data <json>` | 完整请求体 JSON 字符串（覆盖其他参数） | 否 | - |
| `-y, --yes` | 跳过交互式确认 | 否 | - |

### 请求体结构（`--data` 用法）

与 `plan create` 相同，字段包括：`name`、`description`、`baseFields`、`approveFields`、`noticeFields`、`contentFields`、`steps`。

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| name | String | 是 | 模板名称（最多 100 字符） |
| description | String | 否 | 模板描述（最多 200 字符） |
| baseFields | Array | 否 | 基础信息字段数组（identify/value 格式） |
| approveFields | Array | 否 | 审批人字段数组 |
| noticeFields | Array | 否 | 周知字段数组 |
| contentFields | Array | 否 | 变更内容字段数组 |
| steps | Array | 否 | 步骤配置数组（见[步骤参数文档](plan-create-api-schema.md#steps)） |

### 示例

```bash
# 创建最简模板
mcm template create -n "代码发布模板" -d "标准代码发布模板" -y

# 使用 --data 创建带步骤的模板
mcm template create --data '{"name":"代码发布模板","description":"标准代码发布模板","baseFields":[{"identify":"env","value":"prod"},{"identify":"riskLevel","value":"低风险"},{"identify":"changeType","value":"常规变更"},{"identify":"scene","value":"代码发布"}],"steps":[{"title":"Plus发布","tool":"Plus","stepType":"PLUS","allowedOperator":["SPONSOR"],"stepOperation":{"items":[]}}]}' -y
```

---

## template update - 更新模板

更新已存在的变更模板，`--template-id` 为必填参数。支持通过 CLI 参数或 `--data` 传入完整请求体。

```
mcm template update --template-id <模板ID> [选项]
```

### 参数

> `--data` 用法：直接传递完整 JSON 请求体覆盖以上所有参数，见下方请求体结构说明。`templateId` 在 `--data` 模式下为必填。
> ⚠️ **CLI 限制**：即使使用 `--data` 传入完整 JSON，`--template-id <id>` 参数仍然**必须显式提供**。

| 参数 | 说明 | 是否必填 | 默认值 |
|---|---|---|---|
| `--template-id <id>` | 模板 ID | 是 | - |
| `-n, --name <名称>` | 模板名称（最多 100 字符） | 否 | - |
| `-d, --description <描述>` | 模板描述（最多 200 字符） | 否 | - |
| `--admins <mis>` | 模板管理员 MIS，多个用逗号分隔 | 否 | - |
| `--env <env>` | 变更环境（见[环境枚举](#环境枚举值)） | 否 | - |
| `--risk <risk>` | 风险等级（见[风险等级枚举](#风险等级枚举值)） | 否 | - |
| `--type <type>` | 变更类型（见[变更类型枚举](#变更类型枚举值)） | 否 | - |
| `--scene <scene>` | 变更场景，多个用逗号分隔（见[变更场景枚举](#变更场景枚举值)） | 否 | - |
| `--first-auditor <mis>` | 一级审批人 MIS，多个用逗号分隔 | 否 | - |
| `--second-auditor <mis>` | 二级审批人 MIS，多个用逗号分隔 | 否 | - |
| `--third-auditor <mis>` | 三级审批人 MIS，多个用逗号分隔 | 否 | - |
| `--notice-group <groupId>` | 周知群 ID，多个用逗号分隔 | 否 | - |
| `--notice-content <content>` | 变更内容周知 | 否 | - |
| `--cc <mis>` | 抄送人 MIS，多个用逗号分隔 | 否 | - |
| `--description-field <desc>` | 变更描述 | 否 | - |
| `--effect <effect>` | 变更影响，**必须是 JSON 字符串**格式：`{"hasEffect":false,"effect":"<p>影响说明</p>","effectScope":[]}` | 否 | - |
| `--rollback <plan>` | 回滚方案，**必须是 JSON 字符串**格式：`{"radioValue":true,"textValue":"<p>回滚方案说明</p>"}` | 否 | - |
| `--steps <json>` | 步骤列表 JSON 字符串（见[步骤参数文档](plan-create-api-schema.md#steps)） | 否 | - |
| `--data <json>` | 完整请求体 JSON 字符串（覆盖其他参数） | 否 | - |
| `-y, --yes` | 跳过交互式确认 | 否 | - |

### 请求体结构（`--data` 用法）

`--data` 直接传递完整 JSON 请求体，结构如下。`templateId` 为必填，其他字段可选：

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| templateId | Number | 是 | 模板 ID |
| name | String | 否 | 模板名称（最多 100 字符） |
| description | String | 否 | 模板描述（最多 200 字符） |
| admins | Array | 否 | 模板管理员 MIS 数组 |
| baseFields | Array | 否 | 基础信息字段数组（identify/value 格式） |
| approveFields | Array | 否 | 审批人字段数组 |
| noticeFields | Array | 否 | 周知字段数组 |
| contentFields | Array | 否 | 变更内容字段数组 |
| steps | Array | 否 | 步骤配置数组（见[步骤参数文档](plan-create-api-schema.md#steps)） |

**注意**：使用 `--data` 时，支持部分更新，未传递的字段将保持原值不变。

### 示例

```bash
# 更新模板名称和描述
mcm template update --template-id 123 -n "新模板名称" -d "新描述" -y

# 使用 --data 更新模板步骤
mcm template update --template-id 123 --data '{"steps":[{"title":"新步骤","tool":"Plus","stepType":"PLUS","allowedOperator":["SPONSOR"],"stepOperation":{"items":[]}}]}' -y
```

---

## step update - 更新变更步骤

更新变更计划中的**某一个**步骤。每次调用只能操作单个步骤，`-p` 和 `-s` 在两种模式下均为必填：

- **CLI 参数模式**（`-t`/`-a`/`-o`/`--start`）：只更新所传参数对应的字段，其他字段保持不变
- **`--data` 模式**：`--data` 与其他 CLI 参数**互斥**，以 `--data` 为准，会**全量覆盖**该步骤的字段；`-p`/`-s` 仍需传入，若 JSON 中未包含 `planId`/`stepId` 会自动从参数注入

```
mcm step update -p <计划ID> -s <步骤ID> [选项]
```

### 参数

| 参数 | 说明 | 是否必填 | 默认值 |
|---|---|---|---|
| `-p, --plan-id <planId>` | 计划 ID | 是 | - |
| `-s, --step-id <stepId>` | 步骤 ID | 是 | - |
| `-t, --title <title>` | 步骤标题（最多 100 字符） | 否 | - |
| `-a, --action <action>` | 操作详情/内容 | 否 | - |
| `-o, --allowed-operator <operator>` | 可执行人，多个用逗号分隔 | 否 | - |
| `--start <time>` | 预计开始时间（yyyy-MM-dd HH:mm:ss） | 否 | - |
| `--data <json>` | 完整请求体 JSON 字符串，与其他参数互斥，以此为准 | 否 | - |
| `-y, --yes` | 跳过交互式确认 | 否 | - |
| `-f, --format <格式>` | 输出格式 | 否 | json |

### 请求体结构（`--data` 模式）

> ⚠️ **注意**：即使使用 `--data`，`-p <计划ID>` 和 `-s <步骤ID>` 仍然**必须显式提供**；若 JSON 中未包含 `planId`/`stepId`，会自动从参数注入。

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `planId` | Number | 是 | 计划 ID（由 `-p` 自动注入） |
| `stepId` | Number | 是 | 步骤 ID |
| `title` | String | 否 | 步骤标题 |
| `action` | String | 否 | 操作详情/内容 |
| `allowedOperator` | String | 否 | 可执行人，多个用逗号分隔 |
| `estimateStartTime` | String | 否 | 预计开始时间（yyyy-MM-dd HH:mm:ss），可为空字符串 `""` |

### 返回字段说明

返回更新后的步骤详情（同 [plan steps 返回字段](#返回字段说明-2)）。

### 示例

```bash
# CLI 参数模式：仅更新指定步骤的标题和操作人
mcm step update -p 456 -s 789 -t "新步骤标题" -o "zhangsan,lisi" -y

# CLI 参数模式：更新预计开始时间
mcm step update -p 456 -s 789 --start "2026-03-17 22:00:00" -y

# --data 模式：覆盖该步骤全部字段（与 CLI 参数互斥，-p/-s 仍需传入）
mcm step update -p 456 -s 789 --data '{"planId":456,"stepId":789,"title":"新步骤标题","allowedOperator":"zhangsan","estimateStartTime":""}' -y
```

---

## 典型场景

### 场景 1：查看团队本周变更

```bash
# Step 1: 查询团队计划列表
mcm plan my -t ORG --start "2026-03-09 00:00:00" --end "2026-03-15 23:59:59" -s 100 -f json

# Step 2: 针对某个计划查看详情
mcm plan detail <计划ID> -f json
```

`-t` 可选：LAUNCHED（我发起的）、TODO（待我处理）、DONE（我已处理）、ORG（我团队的）、ALL（全部）

---

### 场景 2：分析被驳回的计划

```bash
# Step 1: 筛选已驳回的计划
mcm plan list --status REJECTED -s 50 -f json

# Step 2: 查看驳回理由
mcm plan progress <计划ID> -f json
# 驳回理由在返回数据的 userOperations[].comment 字段中，格式为 "驳回理由:xxx"
```

---

### 场景 3：按组织查变更日历

```bash
# --org、--start、--end 三个参数均为必填
mcm plan calendar --org "100046-150042-1573" --start "2026-03-01 00:00:00" --end "2026-03-31 23:59:59" -s 100 -f json
```

---

### 场景 4：查找特定用户的变更计划

```bash
mcm plan search -u zhangsan -t CREATED -f json
```

`-t` 可选：ALL（全部）、CREATED（该用户创建的）、OPERATING（该用户操作中的）、CC（抄送给该用户的）

---

## 附录：枚举值参考

### 计划状态枚举值

> `plan list` / `plan my` / `plan search` / `plan calendar` 的 `status` 字段返回字符串枚举值；`plan detail` 的 `status` 字段返回数字码。

| 枚举值 | 中文名称 | 数字码 |
|---|---|---|
| PLANNING | 规划中 | 9 |
| AUDITING | 待审核 | 1 |
| REJECTED | 已驳回 | 2 |
| WAIT_RUNNING | 待变更 | 5 |
| RUNNING | 变更中 | 6 |
| SUCCEED | 变更完成 | 8 |
| STOPPED | 变更终止 | 4 |
| FAILED | 变更失败 | 7 |

### 步骤状态枚举值

> `plan steps` 返回的 `status` 字段为数字码。

| 数字码 | 中文含义 |
|---|---|
| 0 | 未开始 |
| 1 | 待执行 |
| 2 | 执行中 |
| 3 | 执行成功 |
| 4 | 执行失败 |
| 5 | 已撤销 |

### 步骤类型枚举值

> `plan steps` / `template detail` 返回的 `stepType` 字段为字符串枚举值。

| 枚举值（name） | 数字码（value） | 中文说明 |
|---|---|---|
| Normal | 0 | 常规步骤（手动操作） |
| Lion | 1 | Lion 配置变更步骤 |
| Plus | 2 | Plus 代码发布步骤 |
| Rds | 3 | RDS 数据库变更步骤 |
| Terminal | 4 | 黑屏（终端命令行）变更步骤 |
| Crane | 5 | Crane 定时任务变更步骤 |
| Turing | 6 | 图灵算法包变更步骤 |
| Observation | 7 | 观测步骤 |

### 进展阶段状态枚举值

> `plan progress` 返回的 `status` 及 `userOperations[].status` 字段为字符串枚举值。

| 枚举值 | 中文名称 | 说明 |
|---|---|---|
| LAUNCHED | 已提交 | 计划已提交，非草稿状态 |
| AUDITING | 审核中 | 审核节点待审核 |
| ACCEPTED | 已通过 | 审核节点通过 |
| REJECTED | 已驳回 | 审核节点被驳回 |
| CANCELED | 已撤销 | 计划已撤销 |
| UN_START | 未开始 | 审批通过但未开始变更 |
| RUNNING | 进行中 | 变更步骤执行中 |
| FINISHED | 已完成 | 变更执行结束 |
| EXECUTE_SUCCEED | 执行成功 | 变更执行成功 |
| EXECUTE_FAILED | 执行失败 | 变更执行失败 |
| DRAFT_SAVED | 已保存 | 草稿状态 |

### 审批状态枚举值

> `plan detail` 中 `planApproves[].status` 字段。

| 数字码 | 枚举值 | 中文名称 |
|---|---|---|
| 0 | AUDITING | 待审核 |
| 1 | ACCEPTED | 审核通过 |
| 2 | REJECTED | 审核驳回 |

### 审批类型枚举值

> `plan progress` 返回的 `approveType` 字段，表示该审核阶段的通过规则。

| 值 | 说明 |
|---|---|
| OR | 任一审核人通过即可 |
| AND | 所有审核人均需通过 |

### 风险等级枚举值

| 值 | 说明 |
|---|---|
| 低风险 | 日常低风险变更 |
| 高风险 | 需要重点审批的高风险变更 |

### 环境枚举值

| 值 | 说明 |
|---|---|
| prod | 生产环境 |
| staging | 预发布环境 |
| test | 测试环境 |
| dev | 开发环境 |

### 变更场景枚举值

| 值 | 说明 |
|---|---|
| 代码发布 | 应用代码部署 |
| 配置变更 | 配置中心配置修改 |
| 数据变更 | 数据库数据修改 |
| 运维操作 | 运维脚本执行 |
| 定时任务 | 定时任务管理 |
| 算法模型 | 算法模型更新 |
| 业务运营 | 业务配置运营 |
| 特征变更 | 特征工程变更 |
| 实验变更 | 实验平台变更 |
| 黑屏变更 | 终端命令行变更 |
| 境外变更 | 海外地区变更 |

### 变更类型枚举值

| 值 | 说明 |
|---|---|
| 常规变更 | 按正常流程进行的变更 |
| 紧急变更 | 需要紧急处理的变更 |

### 变更方式枚举值

| 数字码 | 说明 |
|---|---|
| 1 | 仅白屏变更（通过 Web 界面操作） |
| 2 | 含黑屏变更（涉及终端命令行操作） |

### 模板类型枚举值

| 数字码 | 说明 |
|---|---|
| 1 | 自定义变更 |
| 2 | 运维变更 |
| 3 | Ones发布 |