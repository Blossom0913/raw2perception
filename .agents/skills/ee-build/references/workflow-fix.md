# 失败任务修复工作流

适用于"已有远端构建任务失败，基于该任务继续修复"的场景。

## 目标

- 使用已有 `job_id` 快速定位失败原因
- 在当前仓库完成修复并重新触发构建
- 将新任务结果反馈给用户

## 前置条件

- 已安装 build-cli（见 SKILL.md 前置依赖）
- 已登录：`build-cli login`
- 用户已提供 `job_id`（若未提供需先询问）
- 用户可提供 `release`（若未提供，需先让用户确认）
- 本地仓库可提交并推送代码

## 详细流程

### 1) 获取失败任务上下文

```bash
build-cli job detail -j "<job_id>"
```

输出示例：
```
ID: xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx
Status: [FAILED]
User: <username>
BuildTemplate: <template_name>
...
Steps:
  [SUCCESS] prepare: 0s
  [SUCCESS] checkout: 1s
  [FAILED] build: 29s [UseGoModuleCache]
```

关注字段：`Status`、`Build.Steps[].Status`、`Build.Commit`

**状态处理**：
- `Success`：告知用户已成功，无需修复
- `Running/Pending`：继续轮询，不进入修复
- `Failed`：进入步骤 2

### 2) 拉取诊断信息

1. **获取日志**：
   ```bash
   build-cli job log -j "<job_id>"
   ```
   
   日志可落盘到 `assets/.log/build-job-<job_id>.log` 供分析

2. **向用户汇总**：
   - 失败步骤
   - 关键报错摘要
   - 推荐修复方向

### 3) 代码修复与提交

**交互规则**：
- 修复前向用户确认：是否继续自动修复
- 确认是否允许 Agent 按缓存/默认分支策略自动处理分支并重建；**若后续走 `push_current` 且修复未提交，是否允许 Agent 先提交修复再继续**（只需确认一次，后续步骤由 Agent 自动执行）

修复步骤：
1. 分析日志定位问题
2. 实施代码修复
3. **检查本地变更与提交状态**（Agent 自动执行）：
   ```bash
   # 检查是否有未提交的变更
   git status --porcelain
   ```

   **变更告知（无需再次确认）：**
   - Agent 向用户展示变更的文件列表：`git status` 和 `git diff --stat`
   - 告知用户即将进入重建阶段，并按缓存/默认分支策略执行 `build-cli git sync` 或 `git push`
   - 若后续走 `build-cli git sync`：可携带当前未提交修复进入本次重建
   - 若后续走 `git push`：**必须先确保修复已提交**，否则未提交改动不会进入本次重建
   - **若修复前已获得相应授权，Agent 无需等待用户回复可直接执行；否则需先确认再继续**

4. **必要时先提交修复**：
   - 若后续分支策略为 `push_current`，且修复仍存在未提交改动：Agent 必须先将修复提交到当前分支，再执行 `git push`
   - 若尚未获得“允许先提交修复再继续”的授权：停止自动执行，先向用户确认
   - 若后续分支策略为 `temp_branch`：可直接进入重建阶段，由 `build-cli git sync` 处理当前修复

5. **进入重建阶段**：
   - 具体的 `build-cli git sync` / `git push` 选择见步骤 4.4
   - **例外情况（需要再次确认）：**
     - 变更涉及删除大量文件（>10 个）
     - 变更涉及敏感文件（如配置文件、密钥文件）
     - 用户之前明确要求每一步都确认

### 4) 重新发起构建（上下文复用）

本步骤复用失败任务的配置，合并分支检查和环境变量确认。

#### 4.1 上下文复用规则

**发布项/模板**：默认沿用失败任务的配置，无需再次确认。

**源码选择方式**：
- fix 流程默认且仅支持 `branch` 路径
- 若用户明确要求使用 `tag`：说明该 tag 对应固定发布内容，应转回完整构建流程而非继续 fix

**环境变量覆盖**：
- 当前会话中，若用户刚在 `workflow-build` 明确给过环境变量覆盖值：可展示给用户并确认是否沿用
- 直接开始 `fix` 流程: 首次执行需要用户确认环境变量
- 环境变量覆盖值**不来自缓存文件**，仅可复用当前会话中已明确确认过的用户输入

**分支行为**：从 `<SKILL_DIR>/assets/.cache/selected-release-template.json` 读取 `branch_behavior`：
- `"temp_branch"`: 默认创建临时分支
- `"push_current"`: 默认先推送当前分支
- 缺失：默认按 `"temp_branch"` 处理
- 若之前构建因“工作区干净且当前分支与远端一致”而直接使用当前分支，该即时策略**不会写入缓存**，fix 流程仍按上述规则处理

#### 4.2 检查修复后状态

修复代码后自动执行：

```bash
# 本地变更检查
git status --porcelain

# 当前分支相对远端状态检查
git fetch origin --quiet
git status -sb
```

> **说明**：若当前分支未配置 upstream，`git status -sb` 无法准确比较相对远端状态；此时应明确提示用户当前无法判断与远端的 ahead / behind 差异。

#### 4.3 综合确认展示

**场景 A: 已授权自动修复与重建（修复流程开始时已确认）**

适用条件：
- 分支策略可按缓存/默认规则直接确定
- 环境变量已在当前会话中确认，或本次无需覆盖环境变量

```
重建配置汇总
──────────────────────────────────
发布项: <release_name> [沿用失败任务]
模板:   <template_name> [沿用失败任务]
──────────────────────────────────
分支状态:
  本地变更: 修复后的 <N> 个文件
  分支行为: <temp_branch|push_current> [缓存/默认]
──────────────────────────────────
环境变量:
  <env_key>: "<value>" [当前会话已确认/沿用默认]
──────────────────────────────────
默认继续重建（已获授权）
```

→ Agent 可直接执行（已在修复前获得授权），无需等待用户回复；若用户此前明确要求关键步骤再次确认，或当前仍缺少“允许先提交修复再继续”的授权，则改为显式询问后再继续。

**场景 B: 需要再次确认（例外情况）**

触发条件：
- `push_current` 路径下需要先提交修复，但尚未获得提交授权
- 环境变量覆盖值尚未确认
- 变更删除 >10 个文件
- 变更涉及敏感文件（`.env`, `config/secrets.*`, `*key*`, `*secret*`）
- 用户明确要求每步确认

```
重建配置汇总
──────────────────────────────────
(同场景 A)
──────────────────────────────────
⚠️ 检测到敏感变更：
  - 删除 <N> 个文件
  - 或修改敏感配置文件
──────────────────────────────────
是否继续重建？[Y/n]
```

#### 4.4 执行重建

**命令组装**：

```bash
# 默认 branch 路径（沿用失败任务的 release/template）
build-cli build -r "<release_name>" -t "<template_name>" \
  --commit "<commit>" --branch "<branch>"

# 默认 branch 路径（有环境变量覆盖时）
build-cli build -r "<release_name>" -t "<template_name>" \
  --commit "<commit>" --branch "<branch>" \
  --overwrite-env "KEY1=VALUE1" \
  --overwrite-env "KEY2=VALUE2"

```

**分支处理**：
- `branch_behavior = "temp_branch"`: 执行 `build-cli git sync`，可携带当前未提交修复；使用返回的 `temp_branch`
- `branch_behavior = "push_current"`: 先确保修复已提交到当前分支，再执行 `git push`；本方式只会使用**已提交并已推送**的内容重建

记录新 `job_id`。

### 5) 监控新任务结果

发起重建后同样**先给出 `job_id` 与任务详情链接**，再监控。

轮询命令：
```bash
build-cli job wait -j "<new_job_id>" --interval 10 --timeout 30
```

若 `wait` 无法跑满（环境超时等），改为多次 `job detail` 或请用户打开平台链接。

直接查询：
```bash
build-cli job detail -j "<new_job_id>"
```

**结果处理**：
- 成功：输出任务链接与结果摘要
- 再次失败：回到步骤 2，继续诊断或请用户决策是否停止

## 交互清单

修复流程中以下节点**必须**与用户确认：

| 节点 | 确认内容 | 例外情况 |
|------|----------|----------|
| 修复前 | 是否继续自动修复、是否允许按缓存/默认分支策略自动处理分支并重建 | 已在步骤开始时确认，后续无需重复确认 |
| 构建前 | 分支状态、环境变量覆盖 | 已在修复前授权且环境变量已确认时，Agent 可直接执行；环境变量未确认、删除>10文件/敏感文件变更时需再次确认 |

**上下文复用规则**：
- 发布项/模板：默认沿用失败任务配置
- 环境变量：仅可复用当前会话中已明确确认过的覆盖值；否则首次确认
- 分支行为：从缓存读取 `branch_behavior`；若缺失则默认 `temp_branch`

## 相关文档

- build-cli 用法：`references/build-cli-usage.md`
- 完整构建流程：`references/workflow-build.md`
- 缓存约定：`references/cache-structure.md`
