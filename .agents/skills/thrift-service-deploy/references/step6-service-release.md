# 步骤六：服务构建与发布

> **⚠️ Dr. Pie 适配**：本文档「claude-in-chrome / Chrome 浏览器操作」改用 chrome-devtools-mcp（`mcp__chrome-devtools__*`）；「CronCreate / CronDelete 轮询」改用文件通道（`.bigpie/wakeup/$BIGPIE_THREAD_ID.json`，"取消 cron" = 不再写新文件）。详见 SKILL.md 顶部「Dr. Pie 运行环境适配」，冲突处以其为准。

## 前置条件

- 步骤五已完成，代码已合并到 master 分支
- appkey 已知（步骤二产出）
- 仓库名已知（步骤一产出）
- ONES 工作项 ID 已知（步骤四产出）

## 工具分工

| 子步骤 | 工具 | 说明 |
|--------|------|------|
| 6.1 远程构建 | `ee-build` skill | build-cli 触发构建（高峰期**可以**构建） |
| 6.2 高峰期检查 | `avatar` skill | 构建完成后、发布前检查高峰期，高峰期则 cron 轮询等待 |
| 6.3 MCM 变更计划 | `mcm-cli` skill | mcm CLI 创建/校验/提交变更计划，审核人：duyuanchao、duanyiting |
| 6.4 灰度发布 | Chrome 浏览器 (claude-in-chrome) | 发布平台页面操作：配置部署参数、新建灰度任务、逐分组发布 |
| 6.5 发布验证 | SSH CodeLab30 | 远程调用测试 |

---

## 6.1 远程构建（ee-build skill）

> 高峰期**可以构建**，不受限制。

构建前**必须先确认 manifest.yaml 的实际路径**：

```bash
ssh CodeLab30 "find {项目路径}/{repo_name} -name 'manifest.yaml' -type f"
```

确认路径后（如 `manifest.yaml`、`cmd/manifest.yaml` 等），告知 ee-build skill：
- 发布项：`{appkey}`（步骤二申请的 appkey）
- 构建配置：
  - 描述文件路径：**按上面查到的实际相对路径填写**（不要硬写 `manifest.yaml`）
  - **部署目标：必须选择 `DeployType` 为 `HulkPlus` 的构建模板**
- 分支：`master`
- 环境：`prod`

### ee-build skill 会执行

1. 查询并确认发布项
2. 查询构建模板列表（`build-cli template list`）
3. **选择模板时，必须选择 DeployType 为 HulkPlus 的模板**。如有多个模板，通过 `build-cli template detail` 查看 `DeployType` 字段，确认为 `HulkPlus` 后再选择
4. 确认分支和环境变量
5. 执行 `build-cli build` 提交构建任务
6. 获取 `job_id`

### Cron 轮询构建状态（2分钟）

构建提交后，设置 `CronCreate` 每 2 分钟查询构建状态：
- 使用 `build-cli job detail -j "{job_id}"` 查询
- **构建成功** → 取消 cron → 获取构建包信息 → 自动进入 6.2
- **构建失败** → 取消 cron → 通知用户，附 `build-cli job log` 日志
- **仍在构建中** → 静默等待下次轮询

### 构建失败处理

如果构建失败：
- 调用 `build-cli job log` 查看错误日志
- 常见原因：requirement.txt 依赖问题、import 错误
- 修复后重新提交代码（回到步骤五），再重新构建

---

## 6.2 高峰期检查（avatar skill）— 发布前置门禁

构建完成后、发布前**必须**检查高峰期状态。高峰期内**可以构建，不可以发布**。

### 检查方式

调用 `avatar` skill 的 `avatar-busy-period` 子 Skill，查询 appkey 的高峰期状态。

### 处理逻辑

```
调用 avatar skill 查询 appkey 高峰期状态
    │
    ├─ 非高峰期 → 直接进入 6.3 MCM 变更计划
    │
    └─ 高峰期 → 通知用户：「构建已完成，但当前处于高峰期，禁止发布，已设置自动轮询等待」
               → CronCreate 每 5 分钟检查一次高峰期状态：
                   │
                   ├─ 仍处于高峰期 → 静默等待，下次轮询再检查
                   │
                   └─ 高峰期结束 → 取消 cron（CronDelete）
                                → 通知用户：「高峰期已结束，开始申请 MCM 变更计划」
                                → 自动进入 6.3 MCM 变更计划
```

### Cron 任务上下文

| 变量 | 说明 |
|------|------|
| `appkey` | 服务 appkey |
| `repo_name` | 仓库名 |
| `project_path` | CodeLab 项目路径 |
| `ones_work_item_id` | ONES 工作项 ID |
| `job_id` | 构建任务 ID（6.1 产出） |
| `package_id` | 构建包 ID（6.1 产出） |

---

## 6.3 申请 MCM 变更计划（mcm-cli skill）

高峰期检查通过后，**先申请 MCM 变更计划，审批通过后再执行灰度发布**。

调用 `mcm-cli` skill，通过 `mcm` CLI 全程命令行完成，无需 Chrome 浏览器。

### 第一步：查询变更模板

```bash
mcm template list
```

选择合适的模板（可参考模板 ID 从已有变更计划中获取），记录 `templateId`。

### 第二步：创建变更计划草稿

调用 `mcm-cli` skill，使用 `mcm plan create --data <JSON>` 创建草稿，关键字段：

| 字段 | 值 | 说明 |
|------|-----|------|
| `name` | 「{服务名称} 服务上线发布」 | 计划名称，≤100字 |
| `templateId` | 第一步获取的模板 ID | 变更模板 |
| `baseFields.env` | `prod` | 变更环境 |
| `baseFields.riskLevel` | `低风险` | 风险等级 |
| `baseFields.changeType` | `常规变更` | 变更类型 |
| `baseFields.scene` | `代码发布` | 变更场景 |
| `baseFields.period` | 计划发布时间范围 | 格式：`yyyy-MM-dd HH:mm:ss,yyyy-MM-dd HH:mm:ss` |
| **`approveFields.firstAuditor`** | **`duyuanchao,duanyiting`** | **一级审核人** |
| `contentFields.description` | 服务发布描述（HTML） | 变更内容 |
| `noticeFields.noticeContent` | 变更通知内容 | 通知描述 |
| `steps` | 至少包含「关联PLUS发布项」步骤 | 变更步骤 |

创建成功后获取 `planId`。

### 第三步：校验草稿

```bash
mcm plan validate {planId}
```

校验通过后进入下一步；校验失败则根据错误信息修正后重新校验。

### 第四步：提交审核

```bash
mcm plan submit {planId}
```

计划状态变为「待审核」（AUDITING），等待 `duyuanchao` 和 `duanyiting` 审批。

### 第五步：Cron 轮询审批状态（2分钟）

设置 `CronCreate` 每 2 分钟查询审批进度：

```bash
mcm plan progress {planId}
```

- **审批通过**（WAIT_RUNNING）→ 取消 cron → 获取 `change_plan_id`（即 `planId`），传给下一步灰度发布
- **审批驳回**（REJECTED）→ 取消 cron → 通知用户处理
- **仍在审批中**（AUDITING）→ 静默等待下次轮询

---

## 6.4 灰度发布（Chrome 浏览器）

> **前置条件**：6.3 MCM 变更计划已审批通过。

**自动化方式**：Chrome 浏览器操作（claude-in-chrome）。

如果跳转到 SSO 登录页，提示用户用**大象扫码登录**。

### 步骤 A：进入发布系统

导航到 appkey 的发布页面：
```
https://dev.sankuai.com/services/{appkey}/to-deploy/
```

### 步骤 B：新增部署参数 `__deploy_strategy__`

1. 最上面导航栏点击「发布」→「部署任务」→「设置」
2. 在部署配置中添加：
   - Key：`__deploy_strategy__`
   - Value：`inplace_image_update`
3. 点击「保存」

> ⚠️ 此参数必须在创建灰度任务**之前**配置好，否则部署方式不正确。

### 步骤 C：新建灰度发布任务

1. 最上面导航栏点击「发布」→「灰度任务」→「新建灰度发布任务」
2. **选择部署包**：选中步骤 6.1 构建完成的包
3. **关联 MCM 变更计划**：页面会自动检测到 6.3 已提交的 MCM 变更计划，确认关联

> ⚠️ **禁止 1 个批次全量发布**。灰度任务必须分多批次（分组），逐批发布。

### 步骤 D：逐分组执行「检查 → 发布」

灰度任务创建后，一直点「下一步」，逐分组执行发布：

```
分组1: 检查(check) → 发布 → 等待完成
  ↓
分组2: 检查(check) → 发布 → 等待完成
  ↓
...
  ↓
分组N: 检查(check) → 发布 → 等待完成 → 全部发布完成
```

每个分组的执行流程：
1. 页面显示当前分组的**检查**（pre-check），等待检查通过
2. 检查通过后点击**发布/下一步**按钮
3. 等待该分组发布完成后，自动进入下一分组

### 步骤 E：Cron 轮询发布状态（5分钟）

设置 `CronCreate` 每 5 分钟截图检查发布页面状态：

- **当前分组发布完成** → 自动点击下一分组的检查并发布
- **全部分组发布成功** → 取消 cron → 通知用户 → 自动进入 6.5 发布后验证
- **某分组 check 失败或发布失败** → 取消 cron → 通知用户排查
- **仍在发布中** → 静默等待下次轮询

### check 阶段失败排查

如果发布过程中 check 阶段失败，排查步骤：
1. 检查 `server.py` 中 appkey 是否写对
2. 检查 `requirement.txt` 和代码 import 是否对应
3. 检查 `responseData` 中的输出是否均为 `str`
4. 登录机器排查：
```bash
sudo -iu sankuai
cd /opt/meituan/code
venv/bin/python server.py 0
```

---

## 6.5 发布后验证

发布完成后，修改 `local_test.py` 的 `call_type` 为 `PLUS`，进行远程调用测试：

```bash
ssh CodeLab30 "cd {项目路径}/{repo_name} && python local_test.py"
```

验证通过则步骤六完成。

---

## 产出

- 服务已构建并部署到线上
- 可通过 PLUS 方式远程调用
- 远程调用测试通过
