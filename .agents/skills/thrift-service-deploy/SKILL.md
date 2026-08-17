---
name: thrift-service-deploy
description: Thrift策略服务全流程部署。覆盖从创建代码仓库、申请Appkey、编写模板代码、创建ONES工作项、上传代码PR、构建发布部署到配置Horus能力的完整七步流程。当用户提到"部署thrift服务"、"新建策略服务"、"服务上线全流程"、"thrift部署"、"创建thrift服务"、"策略服务部署"时使用。
---

# Thrift 策略服务全流程部署

自动完成 thrift 策略服务从零到上线的完整七步流程。

---

## ⚠️ Dr. Pie 运行环境适配（必读，优先级最高）

本 skill 在 Dr. Pie 桌面端内运行，与原始命令行环境有两点关键差异。**下文凡是与本节冲突的写法，一律以本节为准。**

### A. 轮询/定时：禁用 CronCreate，改用「文件通道」自调度

Dr. Pie 的 agent **没有** `CronCreate / CronList / CronDelete`（调用无效）。下文所有「设置 CronCreate 每 N 分钟轮询」**全部**按以下文件通道执行：

1. 提交/启动某个需要等待的异步操作后，用 **`Write` 工具**写文件 `.bigpie/wakeup/$BIGPIE_THREAD_ID.json`，内容：
   ```json
   {"delaySeconds": <间隔秒数>, "prompt": "<下次唤醒时要重新发给你自己的指令：说明检查哪个环节、用什么命令查、通过则进入哪一步、未通过则再写一个新的 wakeup 文件继续轮询>", "reason": "<简短原因>"}
   ```
   - `$BIGPIE_THREAD_ID` 直接用 env 里的值，**不要猜**。
   - `delaySeconds` 用原文的轮询间隔：5 分钟 = `300`，2 分钟 = `120`。
2. 写完即**结束本回合**。Dr. Pie 在 `delaySeconds` 后会把 `prompt` 作为新的一轮用户消息重新发给你，并删除该文件。
3. 被唤醒后执行检查：
   - **通过** → 不再写 wakeup 文件（等于取消轮询）→ 直接进入下一步。
   - **未通过/仍在进行** → 再写一个**新的** wakeup 文件（旧的已被消费，每次都要重写）继续轮询。
   - **失败/驳回** → 不再写 wakeup 文件 → 通知用户处理。

### B. 浏览器自动化：用 chrome-devtools-mcp，不是 claude-in-chrome

下文所有「Chrome 浏览器操作 / claude-in-chrome」，在 Dr. Pie 中改用内置的 **chrome-devtools-mcp**（工具名形如 `mcp__chrome-devtools__new_page` / `navigate_page` / `take_snapshot` / `click` / `fill` 等）。

> ⚠️ 打开网页（`new_page` / `navigate_page`）会弹出 Dr. Pie 的**授权确认框**，需用户点「允许」后才会真正打开。被拒绝时工具返回错误，应向用户说明原因后再决定是否重试。

> 注：该浏览器能力随 `chrome-devtools-mcp` 集成上线；若当前构建尚未具备 `mcp__chrome-devtools__*` 工具，相关步骤（1 / 4.3 / 6.4 / 7）请提示用户手动在浏览器完成。
>
> ⚠️ **唯一例外（不可"照常自动执行"）：步骤 4.3（ONES 注册仓库为应用）是步骤 4.4 分支关联、进而是步骤 5 建 PR 的硬前置。** 浏览器不可用时，**必须**在此停下、提示用户手动注册并确认完成后再继续，**严禁跳过 4.3/4.4 直接进入步骤 5 建 PR**（否则分支未关联 ONES，PR 会被 `requireIssueAssociated` 阻断，且造成"先建 PR 再补 ONES"的错误顺序）。其余与建 PR 无依赖关系的浏览器步骤（6.4 灰度、7 Horus）才可在用户手动完成后继续。

---

## 前置信息收集

开始前，向用户收集以下必要信息：

| 信息 | 示例 | 说明 |
|------|------|------|
| 服务名称 | `tagcv-serving-xxx-rr` | 用于仓库名和代码目录 |
| 服务用途简述 | "图像标签识别服务" | 用于 appkey 描述和 Horus 能力描述 |
| 是否有参考服务 | `tagcv-serving-shangzeng-jidarecog-rr` | 可克隆其代码结构和 appkey 配置 |
| CodeLab 项目路径 | `/mnt/dolphinfs/hdd_pool/docker/user/hadoop-tagcv/renrui/service_pytorch_serving/` | 代码存放目录 |

如果用户没提供参考服务，默认使用 `tagcv-serving-shangzeng-jidarecog-rr` 作为模板。

---

## 流程总览

```
步骤1: 新建代码仓库 (dev.sankuai.com)           ← Chrome 浏览器
    ↓
步骤2: 申请服务 Appkey (Avatar 平台)            ← avatar skill
    ↓
步骤3: 本地代码编写及测试 (CodeLab30)            ← SSH
    ↓
步骤4: 新建 ONES 工作项，关联服务和分支          ← ee-ones skill + Chrome
    ↓
步骤5: 代码上传 & PR 合并                       ← ee-code skill
    ↓
步骤6: 服务构建与发布                           ← ee-build + mcm-cli + Chrome
    ↓
步骤7: 新建 Horus 能力 (Horus 平台)             ← Chrome 浏览器
```

每步完成后向用户确认再进入下一步。用户可以指定从某一步开始（如已有仓库，可跳过步骤1）。

> ⚠️ **顺序铁律（ONES → 分支关联 → PR，不可颠倒）**：步骤 4（建 ONES 工作项 + 注册应用 + 关联分支）**必须完整完成并经校验**，才能进入步骤 5 建 PR。**严禁先建 PR 再补绑 ONES**。原因：MCode 仓库一般开启 `requireIssueAssociated`，分支未关联 ONES 工作项时建 PR 会被阻断；即便侥幸建成，也违背"分支与 ONES 关联后再提交 PR"的规范。步骤 5 开头设有**前置门禁**（见步骤五 5.0），用 `ones branch-workitems` 校验分支已关联，未关联则回退到步骤 4，不得建 PR。

---

## 步骤一：新建空的代码仓库

👉 详细操作见 [step1-create-repo.md](references/step1-create-repo.md)

**平台**：dev.sankuai.com  
**仓库组**：`vision-imageunderstanding`  
**仓库名规范**：`tagcv-xxx`（由用户提供的服务名称决定）

**自动化方式**：chrome-devtools-mcp（`mcp__chrome-devtools__*`，见顶部适配 B）

**产出**：
- Git 仓库地址（SSH），如 `ssh://git@git.sankuai.com/vision-imageunderstanding/tagcv-serving-xxx-rr.git`
- 仓库页面 URL

---

## 步骤二：申请服务 Appkey

**调用 `avatar` skill（avatar-appkey-create 子 Skill）**。

调用方式：触发 avatar skill，告知需要新增服务，提供以下信息：
- 应用名：`visionagent`（或用户指定的项目组）
- 服务名构成：`com.sankuai.{应用名}.{模块名}.{服务名}`
- 代码仓库：步骤一产出的 git 地址
- 服务描述：用户提供的服务用途

**avatar skill 会交互式引导完成：**
1. 选择应用
2. 选择服务树节点
3. 填写服务名
4. 选择技术栈（Python 类型）
5. 提交申请

### 2.1 Cron 轮询 Appkey 审批（5分钟）
Appkey 申请提交后，用**文件通道**（见顶部适配 A，`delaySeconds=300`）每 5 分钟自调度查询审批状态：
- 调用 `avatar` skill（avatar-flow 子 Skill）查询流程状态
- **审批通过** → 取消 cron → 自动进入 2.2 申请机器
- **审批驳回** → 取消 cron → 通知用户处理
- **仍在审批中** → 静默等待下次轮询

### 2.2 申请服务机器
appkey 审批通过后，调用 avatar skill 的 `avatar-host-scale` 子 Skill 申请服务机器：
- 至少申请 **2 台**机器
- 地域需要**均衡**分布
- 发布方式选择**"无需发布"**

### 2.3 Cron 轮询机器申请审批（5分钟）
机器申请提交后，用**文件通道**（见顶部适配 A，`delaySeconds=300`）每 5 分钟自调度查询审批状态：
- 调用 `avatar` skill（avatar-flow 子 Skill）查询流程状态
- **审批通过** → 取消 cron → 通知用户 → 自动进入步骤三
- **审批驳回** → 取消 cron → 通知用户处理
- **仍在审批中** → 静默等待下次轮询

---

## 步骤三：本地代码编写及调用

👉 详细操作见 [step3-code-template.md](references/step3-code-template.md)

**执行环境**：SSH CodeLab30

**操作流程**：
1. 克隆步骤一的空仓库到 CodeLab 项目路径
2. 从参考服务复制代码框架（server.py、local_test.py、cmd/、manifest.yaml 等）
3. 修改 server.py 中的 appkey 和业务逻辑
4. 编辑 cmd/requirement.txt 确保依赖完整
5. 本地运行 `local_test.py` 进行调用测试，**测试通过后**再进入下一步
6. 提交代码到 feature 分支并推送（**必须在本地测试通过后才能推送**）

**关键注意事项**：
- `requestData` 和 `responseData` 中的内容**必须是字符串形式**
- `requirement.txt` 中不需要的库要删除，缺少的要补上
- 代码中不需要的 `import` 必须删除，否则机器上会找不到包

**推送命令**：
```bash
ssh CodeLab30 "cd {项目路径}/{repo_name} && git checkout -b feature/{功能描述} && git add . && git commit -m 'init: 初始化服务代码' && GIT_SSH_COMMAND='ssh -i ~/.ssh/keys_renrui06 -o StrictHostKeyChecking=no' git push origin feature/{功能描述}"
```

---

## 步骤四：新建 ONES 工作项，关联服务和分支

👉 详细操作见 [step4-ones-bindwork.md](references/step4-ones-bindwork.md)

**调用 `ee-ones` skill + Chrome 浏览器**

代码编写完成并推送后，创建 ONES 工作项并关联服务和分支，为后续 PR 和发布提供工作项支撑。

**操作流程**：

### 4.1 创建需求工作项
调用 `ee-ones` skill：
- 类型：需求（REQUIREMENT）
- 标题：「{服务名称} 服务上线」
- 描述：服务用途简述

### 4.2 关联服务（Appkey）
调用 `ee-ones` skill：
- 将步骤二申请的 appkey 作为资产关联到工作项

### 4.3 在 ONES 空间注册新仓库为应用（⚠️ 关键前置步骤）

> **新建的代码仓库不会自动出现在 ONES 空间应用列表中，必须手动注册后才能关联分支。跳过此步骤会导致分支关联失败，进而可能阻断 PR 创建。**

通过 **Chrome 浏览器** 操作：
1. 导航到 `https://ones.sankuai.com/ones/product/{spaceId}/servicelist`
2. 点击「添加应用」，搜索并添加新仓库
3. 用 `ones apps -p {spaceId} -n "{repo_name}"` 验证注册成功，记录返回的**应用 ID**

### 4.4 关联代码分支
调用 `ee-ones` skill：
- 使用 4.3 获取的**应用 ID**（`-a {appId}`）
- 关联 feature 分支和 master 分支到工作项

**产出**：
- ONES 工作项 ID（供步骤五创建 PR 时关联）
- 工作项已绑定 appkey + 代码分支

---

## 步骤五：代码上传 & PR 合并

👉 详细操作见 [step5-code-pr.md](references/step5-code-pr.md)

**调用 `ee-code` skill（PR 全生命周期）**

**操作流程**：

### 5.0 前置门禁：校验分支已关联 ONES（不通过则禁止建 PR）

> **建 PR 之前的硬门禁。** 落实"先绑 ONES、分支关联后再提交 PR"的顺序铁律——确认步骤 4 真的做完了，而不是被跳过。

调用 `ee-ones` skill 校验 feature 分支是否已关联到步骤 4 创建的工作项：

```bash
ones branch-workitems -r "ssh://git@git.sankuai.com/vision-imageunderstanding/{repo_name}.git" -b "feature/{功能描述}" --json
```

- **返回包含步骤 4 的工作项 ID** → 校验通过，进入 5.1 创建 PR。
- **返回为空 / 查不到工作项** → 分支尚未关联 ONES，**禁止建 PR**：回退到步骤 4（多半是 4.3 注册应用或 4.4 关联分支被跳过——常见于浏览器不可用时被略过），补做并重新校验，通过后才进入 5.1。

### 5.1 创建 PR（ee-code skill）
调用 `ee-code` skill：
- 使用 `code-cli pr create` 创建 PR（feature → master）
- 自动添加评审人：`duyuanchao`, `wangzhiling02`, `duanyiting`
- 关联步骤四创建的 ONES 工作项

### 5.2 Cron 轮询审批 → 自动合并 → 自动进入步骤六
PR 创建后，用**文件通道**（见顶部适配 A，`delaySeconds=120`）每 2 分钟自调度检查一次 PR 状态：
- 调用 `ee-code` skill 查询 PR 审批状态（`code-cli pr list --json`）
- **全部通过**（Approve ✅ + CI ✅ + 无冲突）→ 自动合并 PR（`code-cli pr merge`）→ 取消 cron → **自动进入步骤六（构建与发布）**
- **未通过** → 等待下次轮询
- **被拒绝/有需修复的评论** → 取消 cron → 通知用户处理

> 整个过程无需用户等待，PR 通过后会自动衔接后续的构建和发布流程。

**Git SSH Key**：`~/.ssh/keys_renrui06`

---

## 步骤六：服务构建与发布

👉 详细操作见 [step6-service-release.md](references/step6-service-release.md)

**调用 `avatar` skill（高峰期检查）+ `ee-build` skill（远程构建）+ `mcm-cli` skill（MCM变更）+ Chrome 浏览器（灰度发布）**

**操作流程**：

### 6.1 远程构建（ee-build skill）
> 高峰期**可以构建**，不受限制。

调用 `ee-build` skill：
- 选择发布项（appkey）
- 选择构建模板（描述文件路径：**需先通过 SSH 查看代码中 manifest.yaml 的实际相对路径**，部署目标：HulkPlus）
- 指定 master 分支
- 启动构建任务，获取 `job_id`

**Cron 轮询构建状态（2分钟）**：
构建提交后，用**文件通道**（见顶部适配 A，`delaySeconds=120`）每 2 分钟自调度查询构建状态：
- 使用 `build-cli job detail -j "{job_id}"` 查询
- **构建成功** → 取消 cron → 获取构建包信息 → 自动进入 6.2 高峰期检查
- **构建失败** → 取消 cron → 通知用户，附 `build-cli job log` 日志
- **仍在构建中** → 静默等待下次轮询

### 6.2 高峰期检查（avatar skill）— 发布前置门禁
构建完成后、发布前**必须**检查是否处于高峰期（高峰期可构建，**不可发布**）：
- 调用 `avatar` skill 查询 appkey 的高峰期状态（avatar-busy-period 子 Skill）
- **非高峰期** → 直接进入 6.3 MCM 变更计划
- **高峰期** → 通知用户，并用**文件通道**（见顶部适配 A，`delaySeconds=300`）每 5 分钟自调度轮询一次：
  - 仍处于高峰期 → 静默等待下次轮询
  - 高峰期结束 → 取消 cron → 通知用户 → 自动进入 6.3 MCM 变更计划

### 6.3 申请 MCM 变更计划（mcm-cli skill）
灰度发布前**必须**先创建并审批通过 MCM 变更计划。

调用 `mcm-cli` skill，通过 `mcm` CLI 完成：
1. **创建变更计划草稿**：`mcm plan create --data <JSON>`
   - 一级审核人：**`duyuanchao`、`duanyiting`**
   - 变更服务：appkey
   - 变更场景：代码发布
   - 关联 Ones 工作项（步骤四创建的）
   - 变更步骤第2步：「关联PLUS发布项」
2. **校验草稿**：`mcm plan validate <planId>`
3. **提交审核**：`mcm plan submit <planId>`
4. **轮询 MCM 审批状态（2分钟）**：提交后用**文件通道**（见顶部适配 A，`delaySeconds=120`）每 2 分钟自调度查询：
   - 使用 `mcm plan progress <planId>` 查看审批进度
   - **审批通过**（WAIT_RUNNING）→ 取消 cron → 获取 `change_plan_id` → 自动进入 6.4 灰度发布
   - **审批驳回**（REJECTED）→ 取消 cron → 通知用户处理
   - **仍在审批中**（AUDITING）→ 静默等待下次轮询

### 6.4 灰度发布（Chrome 浏览器）

**自动化方式**：chrome-devtools-mcp（`mcp__chrome-devtools__*`，见顶部适配 B），按以下流程执行：

1. **进入发布系统**：导航到 `https://dev.sankuai.com/services/{appkey}/to-deploy/`
2. **新增部署参数**：导航栏点击「发布」→「部署任务」→「设置」，添加部署配置：
   - Key：`__deploy_strategy__`
   - Value：`inplace_image_update`
   - 保存配置
3. **新建灰度发布任务**：导航栏点击「发布」→「灰度任务」→「新建灰度发布任务」
4. **选择部署包**：选中步骤 6.1 构建产出的包
5. **关联 MCM 变更计划**：页面会检测到 6.3 已关联的 MCM 变更计划
   > ⚠️ **禁止 1 个批次全量发布**，必须分多批次灰度。
6. **逐分组执行发布**：一直点「下一步」，逐分组执行「检查 → 发布」，每个分组完成后进入下一个分组，直到所有分组发布完成

**Cron 轮询发布状态（5分钟）**：
灰度发布启动后，用**文件通道**（见顶部适配 A，`delaySeconds=300`）每 5 分钟自调度截图检查发布页面状态：
- **当前分组发布完成** → 自动点击下一分组的检查并发布
- **全部分组发布成功** → 取消 cron → 通知用户 → 自动进入 6.5 发布后验证
- **某分组发布失败/check 失败** → 取消 cron → 通知用户排查
- **仍在发布中** → 静默等待下次轮询

### 6.5 发布后验证
本地 `local_test.py` 的 `call_type` 改为 `PLUS` 进行远程调用测试：
```bash
ssh CodeLab30 "cd {项目路径}/{repo_name} && python local_test.py"
```

---

## 步骤七：新建 Horus 能力

👉 详细操作见 [step7-horus-setup.md](references/step7-horus-setup.md)

**自动化方式**：chrome-devtools-mcp（`mcp__chrome-devtools__*`，见顶部适配 B）

参考「策略服务搭建流程」文档配置 Horus 代理层能力。

---

## 常见问题排查

### 发布 check 阶段失败
1. 检查 `server.py` 中 appkey 是否正确
2. 检查 `requirement.txt` 和代码 import 是否对应
3. 检查 `responseData` 输出是否均为 `str` 类型
4. 登录机器排查：
```bash
sudo -iu sankuai
cd /opt/meituan/code
venv/bin/python server.py 0
```

### Git 推送权限失败
确保使用 `GIT_SSH_COMMAND='ssh -i ~/.ssh/keys_renrui06 -o StrictHostKeyChecking=no'`。

---

## 工具依赖

| 工具/Skill | 用途 | 步骤 |
|-----------|------|------|
| chrome-devtools-mcp (`mcp__chrome-devtools__*`) | 创建仓库、ONES注册应用、灰度发布、Horus 配置（见顶部适配 B） | 1, 4.3, 6.4, 7 |
| SSH CodeLab30 | 代码编写、git 操作 | 3 |
| `avatar` skill | Appkey 申请、机器申请、高峰期检查 | 2, 6.2 |
| `ee-ones` skill | ONES 工作项创建、关联服务和分支 | 4 |
| `ee-code` skill | PR 创建、审批查询、合并 | 5 |
| `ee-build` skill | 远程构建任务 | 6.1 |
| `mcm-cli` skill | MCM 变更计划创建、校验、提交、审批查询 | 6.3 |
| 文件通道 (`.bigpie/wakeup/$BIGPIE_THREAD_ID.json`) | 定时轮询各环节状态（替代 CronCreate，见顶部适配 A + 下表） | 2, 5, 6 |
| `PushNotification` | 通知用户各环节结果 | 2, 5, 6 |

### 轮询汇总（均用顶部适配 A 的文件通道实现）

| 等待环节 | 轮询间隔 | 步骤 | 通过后自动衔接 |
|---------|---------|------|---------------|
| Appkey 审批 | 5 分钟 | 2.1 | → 2.2 申请机器 |
| 机器申请审批 | 5 分钟 | 2.3 | → 步骤三 |
| PR 审批 | 2 分钟 | 5.2 | → 步骤六构建 |
| 构建任务 | 2 分钟 | 6.1 | → 6.2 高峰期检查 |
| 高峰期等待 | 5 分钟 | 6.2 | → 6.3 MCM 变更 |
| MCM 审批 | 2 分钟 | 6.3 | → 6.4 灰度发布 |
| 灰度发布 | 5 分钟 | 6.4 | → 6.5 发布验证 |
