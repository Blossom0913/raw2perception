# 步骤五：代码上传 & PR 合并

> **⚠️ Dr. Pie 适配**：本文档「claude-in-chrome / Chrome 浏览器操作」改用 chrome-devtools-mcp（`mcp__chrome-devtools__*`）；「CronCreate / CronDelete 轮询」改用文件通道（`.bigpie/wakeup/$BIGPIE_THREAD_ID.json`，"取消 cron" = 不再写新文件）。详见 SKILL.md 顶部「Dr. Pie 运行环境适配」，冲突处以其为准。

## 前置条件

- 步骤三已完成，代码已推送到 feature 分支
- 步骤四已完成，ONES 工作项已创建并关联服务和分支
- 仓库名、分支名、ONES 工作项 ID 已知

## 工具

调用 `ee-code` skill（`code-cli`），全程命令行操作；5.0 门禁额外调用 `ee-ones` skill（`ones`）。

---

## 5.0 前置门禁：校验分支已关联 ONES（不通过则禁止建 PR）

> **顺序铁律落地**：建 PR 前必须确认"分支已与 ONES 关联"，确保步骤四真的做完，而非被跳过（浏览器不可用时 4.3/4.4 易被略过 → 直冲建 PR → 顺序颠倒）。

调用 `ee-ones` skill 校验：

```bash
ones branch-workitems -r "ssh://git@git.sankuai.com/vision-imageunderstanding/{repo_name}.git" -b "{feature_branch}" --json
```

- **返回含步骤四的工作项 ID** → 通过，进入 5.1。
- **为空 / 查不到** → **禁止建 PR**，回退步骤四补做 4.3 注册应用 + 4.4 关联分支，重新校验通过后再进入 5.1。

---

## 5.1 创建 PR（ee-code skill）

调用 `ee-code` skill 完成 PR 创建：

### 调用方式

告知 ee-code skill：
- 在仓库 `vision-imageunderstanding/{repo_name}` 中创建 PR
- 源分支：`{feature_branch}`
- 目标分支：`master`
- 评审人：`duyuanchao`, `wangzhiling02`, `duanyiting`（或用户指定）
- 关联 ONES 工作项（步骤四创建的工作项 ID）

### ee-code skill 会执行

```bash
code-cli pr create -t "{PR标题}" -B master -r duyuanchao -r wangzhiling02 -r duanyiting
```

如果遇到 ONES 工作项绑定要求的提示，由于步骤四已关联分支，应自动通过检查。

---

## 5.2 Cron 轮询审批 → 自动合并 → 自动进入步骤六

PR 创建完成后，**不阻塞等待**，而是创建 cron 定时任务每 2 分钟轮询一次。

### 创建 Cron 任务

使用 `CronCreate` 创建定时任务，参数：

- **间隔**：2 分钟（`*/2 * * * *`）
- **任务内容**：检查 PR 状态，根据结果自动处理

### Cron 任务执行逻辑

每次触发时按以下流程执行：

```
1. 调用 ee-code skill 查询 PR #{pr_id} 状态
   → code-cli pr list -H {feature_branch} -s open --json

2. 检查合并条件：
   - Approve 检查 ✅（**至少一位**评审人已通过即可）
   - mergeable ✅（无冲突）

3. 根据结果分支处理：

   ┌─ 条件满足（≥1人 Approve 且可合并）──────────┐
   │ a) 调用 ee-code skill 合并 PR                │
   │    → code-cli pr merge {pr_id}               │
   │ b) 取消本 cron 任务（CronDelete）            │
   │ c) 通知用户：PR 已自动合并                    │
   │ d) 自动进入步骤六：服务构建与发布             │
   │    → 调用 ee-build skill 开始构建              │
   └───────────────────────────────────────────────┘

   ┌─ 未通过（仍在等待审批）─────────────────────┐
   │ 静默等待，下次轮询再检查                     │
   └───────────────────────────────────────────────┘

   ┌─ 被拒绝 / 有需修复的评论 ──────────────────┐
   │ a) 取消本 cron 任务（CronDelete）            │
   │ b) 通知用户：PR 审批未通过，需要处理         │
   │    → 列出被拒原因或待解决评论                │
   └───────────────────────────────────────────────┘

   ┌─ PR 已不存在（被手动关闭等）───────────────┐
   │ a) 取消本 cron 任务（CronDelete）            │
   │ b) 通知用户：PR 已关闭                       │
   └───────────────────────────────────────────────┘
```

### Cron 任务的上下文传递

创建 cron 时需携带以下上下文信息，以便后续步骤自动衔接：

| 变量 | 说明 | 示例 |
|------|------|------|
| `pr_id` | PR 编号 | `42` |
| `repo_name` | 仓库名 | `tagcv-serving-xxx` |
| `appkey` | 服务 appkey | `com.xxx.xxx.xxx.xxx` |
| `feature_branch` | 特性分支名 | `feature/init` |
| `project_path` | CodeLab 项目路径 | `/mnt/dolphinfs/.../tagcv-serving-xxx` |
| `ones_work_item_id` | ONES 工作项 ID | 步骤四产出 |

### 自动衔接步骤六

当 PR 合并成功后，cron 任务会自动触发步骤六的流程：

1. 调用 `ee-build` skill 启动远程构建（appkey + master 分支 + manifest.yaml）
2. 构建完成后调用灰度发布流程
3. 每步结果通过 `PushNotification` 通知用户

> 用户只需在 PR 创建后等待通知，无需手动介入。如果任何环节失败，会通知用户处理。

---

## 产出

- PR 已自动合并到 master 分支
- 自动进入步骤六（构建与发布）
