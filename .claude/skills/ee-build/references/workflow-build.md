# 完整远端构建工作流

适用于"从当前仓库发起一次单次远端构建任务"的场景。

## 目标

- 定位当前仓库可用发布项
- 让用户确认发布项与构建模板
- 发起构建并稳定监控到最终结果

## 前置条件

- 已安装 build-cli（见 SKILL.md 前置依赖）
- 已登录：`build-cli login`
- 可用命令：`build-cli`

## 详细流程

### 1) 读取仓库并优先命中缓存

1. 获取当前仓库地址：`git remote get-url origin`
2. 读取缓存文件（若存在）：
   - `<SKILL_DIR>/assets/.cache/repo-release-template.json`
   - `<SKILL_DIR>/assets/.cache/selected-release-template.json`
3. 命中策略：
   - 缓存命中且用户未要求刷新：优先展示缓存候选
   - 未命中或用户明确要求刷新：进入步骤 2 调用 API

### 2) 查询发布项列表

```bash
build-cli release search -u "$REPO_URL"
```

**交互规则**：
- 多个发布项：**必须**让用户确认
- 单个发布项：可自动选中并告知用户
- 无发布项：中断流程，提示先在平台创建发布项

将查询结果写回缓存文件。

### 3) 查询并确认构建模板（合并确认）

本步骤将**模板选择、详情展示、本地变更检查、分支行为选择、环境变量覆盖**合并为一次综合确认。

#### 3.1 用户选择模板

```bash
build-cli template list -r "<release_id>"
```

**交互规则**：
- 单个模板：自动选中，告知用户
- 多个模板：让用户选择（输入序号或名称）
- 必须基于 `template list` 最新返回，不沿用旧缓存

#### 3.1.1 检查部署目标类型

获取模板详情后，检查 `DeployType` 字段：

```bash
build-cli template detail -r "<release_id>" -t "<template_id>"
```

从输出中提取 `DeployType` 字段值：

- `DeployType: Maven` → 调用 `references/workflow-maven-deploy.md` 提取 Maven 产物坐标，再回到当前文档的综合确认步骤：
  - 按该文档提取 Maven 产物坐标
  - 将 Maven 信息回填到当前步骤 3.4 的 📦 Maven 发布信息区域
  - 将 `deploy_type` 写入缓存（`selected-release-template.json`）
- `DeployType: AutoDeploy` 或其他 → 继续当前文档的常规构建流程（步骤 3.2 及后续）

#### 3.1.2 确定构建引用方式

- 若用户**明确指定 `tag`**：本次构建进入 `tag` 路径
- 否则：继续默认 `branch` 路径

> `tag` 路径表示“直接使用远端固定发布 tag 发起完整构建”，不执行 `build-cli git sync` / `git push`。

#### 3.2 自动收集信息

若本次未明确指定 `tag`，用户选择模板后立即自动执行：

```bash
# 模板详情
build-cli template detail -r "<release_id>" -t "<template_id>"

# 本地变更检查
git status --porcelain

# 当前分支相对远端状态检查
git fetch origin --quiet
git status -sb
```

> **说明**：若当前分支未配置 upstream，`git status -sb` 无法准确比较相对远端状态；此时应明确提示用户当前无法判断与远端的 ahead / behind 差异。

#### 3.3 读取分支行为缓存

仅在默认 `branch` 路径下，从 `<SKILL_DIR>/assets/.cache/selected-release-template.json` 读取当前仓库的 `branch_behavior`：
- `"temp_branch"`（默认）：创建临时分支
- `"push_current"`：先推送当前分支
- 缺失：使用 `"temp_branch"`

#### 3.4 综合确认展示

根据检查结果，一次性展示并获取用户确认。本次综合确认只确认一次：

- 明确指定 `tag`：确认远端 tag 校验结果、环境变量、Maven 信息（如有）
- 默认 `branch` 路径：确认分支状态、环境变量、Maven 信息（如有）

可先使用统一的基础模板，再按情况追加 Maven 信息块或分支处理提示。

**基础模板**

```
构建配置汇总
──────────────────────────────────
发布项: <release_name>
模板:   <template_name>
环境:   <env>
──────────────────────────────────
分支状态:
  当前: <current_branch>
  本地变更: <local_change_count>
  远端差异: <ahead_count>
──────────────────────────────────
环境变量（可选覆盖/新增）:
  <env_key_1>: "<current_value_1>"
  <env_key_2>: "<current_value_2>"
```

**情况 T: 用户明确指定 `tag`**

先校验远端 tag（以远端仓库为准）：

```bash
git ls-remote --tags origin "refs/tags/<tag_name>" "refs/tags/<tag_name>^{}"
```

- 有输出：视为 tag 存在，可继续构建
- 无输出：中断流程，提示用户 tag 不存在；**不自动回退到 branch 路径**

在基础模板后追加：

```
构建引用:
  方式: tag
  标签: <tag_name>
  校验: 已在远端仓库中找到
──────────────────────────────────
说明:
  - 本次构建直接使用远端固定发布 tag
  - 不执行临时分支或 push 当前分支

环境变量覆盖/新增（留空使用默认值）：KEY=VALUE 或直接回车
确认构建？[Y/n]
```

**情况 A: 有本地未提交变更，或当前分支与远端存在差异**

在基础模板后追加：

```
说明:
  - 选择“创建临时分支并构建”时，可携带本地未提交变更进入本次构建
  - 选择“先推送当前分支，再构建”时，仅会使用当前分支上已提交并已推送的内容
──────────────────────────────────
请选择分支处理方式：
  1. 创建临时分支并构建 [默认/上次选择]
  2. 先推送当前分支，再构建
  3. 取消

环境变量覆盖/新增（留空使用默认值）：KEY=VALUE 或直接回车
```

**情况 B: 本地无未提交变更，且当前分支与远端一致**

无需再让用户选择临时分支或 push 当前分支，直接使用当前分支发起构建；只需要确认环境变量，以及 Maven 发布项的产物坐标（若适用）：

```
说明:
  - 工作区干净，且当前分支与远端一致
  - 本次构建直接使用当前分支，无需额外确认分支处理方式

环境变量覆盖/新增（留空使用默认值）：KEY=VALUE 或直接回车
确认构建？[Y/n]
```

> **当 `DeployType: Maven` 时**，只需在基础模板中增加下面的 📦 Maven 发布信息区域，用于确认即将发布的 jar 包坐标是否符合预期：
>
> ```
> 📦 Maven 发布信息:
>    产物坐标: <group_id>:<artifact_id>:<version>
>    pom_path: <pom_path>  (Maven -pl 参数)
>    work_dir: <work_dir>  (mvn 执行目录)
>    坐标已识别（来源: <直接声明|属性展开|parent继承|Maven求值|用户确认>）
>    若 version 为 release 版本（非 `-SNAPSHOT`），必须显式提醒：
>      - release 版本包不可覆盖
>      - 同一版本通常只能 deploy 一次
>      - 必须让用户再次确认版本号无误
> ```
>
> 详细的 Maven 工作流见 `references/workflow-maven-deploy.md`。

#### 3.5 环境变量处理

**展示所有环境变量及其当前值**：

在综合确认环节，列出模板中所有的 `BuildEnv` 字段及其当前值，由用户确认：
- 哪些需要修改（覆盖）
- 是否需要新增模板中没有的环境变量

**使用 `--overwrite-env` 覆盖或新增**：

> 说明：`--overwrite-env` 既可以覆盖模板中已有的环境变量，也可以新增模板中没有的环境变量。环境变量**不缓存**，仅本次构建有效。

#### 3.6 用户选择处理

**分支行为处理**：
- 若本次为明确 `tag` 构建：跳过分支行为选择，不写入新的 `branch_behavior`
- 若本地无未提交变更，且当前分支与远端一致：直接使用当前分支构建，无需选择分支处理方式；该路径属于即时执行策略，**不写入新的 `branch_behavior`**
- 选择 1 或按回车: 设置 `branch_behavior = "temp_branch"`，后续在步骤 4 执行 `build-cli git sync`
- 选择 2: 设置 `branch_behavior = "push_current"`，后续在步骤 4 执行 `git push origin $(git branch --show-current)`
- 选择 3: 取消流程

环境变量处理见 3.5 节。

**缓存更新示例（存在显式分支选择时）**：
```json
{
  "selections": [
    {
      "repository": "ssh://git@git.sankuai.com/<org>/<repo>.git",
      "release": { "id": 234137, "name": "<release_name>" },
      "template": { "id": 1260584, "name": "<template_name>", "env": "<env>" },
      "branch_behavior": "temp_branch",
      "deploy_type": "Maven",
      "last_updated": "2026-04-03T11:30:00Z"
    }
  ]
}
```

#### 3.7 用户确认后落盘

综合确认完成后，先落盘用户最终选择，再进入后续执行步骤。

**写入缓存**：
- `selected-release-template.json`: 更新 release/template；若本次存在显式分支选择，再更新 `branch_behavior`
- 若本次为明确 `tag` 构建：不写入新的 `branch_behavior`
- 若本次因“工作区干净且当前分支与远端一致”而直接使用当前分支，则无需写入新的 `branch_behavior`
- `build-cli build` 成功返回 `job_id` 后，可选更新 `last_build_job_id` / `last_build_at`

### 4) 准备构建分支

若本次为明确 `tag` 构建，跳过本步骤，直接进入步骤 5。

默认 `branch` 路径下，本步骤只执行步骤 3 已确认的分支处理方式，**不再重复向用户确认**。

#### 4.1 工作区干净，直接使用当前分支

满足以下条件时，无需执行额外分支操作：

- 本地无未提交变更
- 当前分支与远端一致

直接在步骤 5 使用当前 `HEAD` 与当前分支发起构建。

#### 4.2 用户选择临时分支构建

```bash
build-cli git sync [repo_path]
```

**解析输出：**
- `changed=false`：无本地变更，继续使用当前分支
- `changed=true`：使用返回的 `temp_branch` 与 `commit` 发起构建

#### 4.3 用户选择推送当前分支构建

```bash
git push origin "$(git branch --show-current)"
```

说明：
- 本方式只会使用当前分支上**已提交并已推送**的内容发起构建
- 若综合确认时存在本地未提交变更，应明确提醒这些变更不会进入本次构建

### 5) 发起构建

根据构建引用方式，确定本次构建使用的生效源码参数：

- 明确指定 `tag`：只使用 `<tag_name>` 发起完整构建
- 工作区干净，且当前分支与远端一致：使用当前 `HEAD` 与当前分支
- 临时分支模式，且 `build-cli git sync` 返回 `changed=true`：使用 `<sync.commit>` 和 `<sync.temp_branch>`
- 临时分支模式，且 `changed=false`：使用当前 `HEAD` 与当前分支
- 推送当前分支模式：使用当前 `HEAD` 与当前分支

**命令组装**：
```bash
# 明确指定 tag 时
build-cli build -r "<release_name>" -t "<template_name>" \
  --tag "<tag_name>"

# 默认 branch 路径（无环境变量覆盖时）
build-cli build -r "<release_name>" -t "<template_name>" \
  --commit "<commit>" --branch "<branch>"

# 默认 branch 路径（有环境变量覆盖/新增时）
build-cli build -r "<release_name>" -t "<template_name>" \
  --commit "<commit>" --branch "<branch>" \
  --overwrite-env "<field_1>=<value_1>" \
  --overwrite-env "<field_2>=<value_2>" \
  --overwrite-env "<new_field>=<new_value>"

# 明确指定 tag 且有环境变量覆盖/新增时
build-cli build -r "<release_name>" -t "<template_name>" \
  --tag "<tag_name>" \
  --overwrite-env "<field_1>=<value_1>" \
  --overwrite-env "<field_2>=<value_2>" \
  --overwrite-env "<new_field>=<new_value>"
```

### 6) 监控任务执行

发起构建后，**先把 `job_id` 以及响应里的 `job_detail_url`（或平台任务链接）提供给用户**，再监控。

首选轮询：
```bash
build-cli job wait -j "<job_id>" --interval 10 --timeout 30
```

轮询时输出示例：
```
[Running] Step 5/7
```

完成时输出示例：
```
ID: xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx
Status: [SUCCESS]
User: <username>
BuildTemplate: <template_name>
...
```

**降级**（`wait` 被环境中断、工具超时）：

- 多次执行 `build-cli job detail -j "<job_id>"`（适当间隔），直到状态为终态
- 或请用户直接打开任务详情链接查看

直接查询：
```bash
build-cli job detail -j "<job_id>"
```

可选诊断命令：
```bash
build-cli job log -j "<job_id>"
```

### 7) 结果处理

任务详情里状态字段在后端多为 **`Status`（首字母大写）**；`build-cli` 已兼容 `status` / `Status`。

| 状态 | 输出 | 后续 |
|------|------|------|
| `Success` | 任务链接、关键步骤结果、构建摘要 | 结束或继续其他操作 |
| `Failed` | 失败步骤、核心报错 | 询问用户是否转入修复流程 |

> **Maven 发布**：当 `DeployType: Maven` 时，成功结果若返回 Maven 仓库坐标（groupId:artifactId:version），应一并展示给用户。

## 相关文档

- build-cli 用法：`references/build-cli-usage.md`
- 失败修复流程：`references/workflow-fix.md`
- 缓存约定：`references/cache-structure.md`
