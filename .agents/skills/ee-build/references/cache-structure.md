# ee-build 缓存结构说明

`ee-build` 使用本地缓存减少重复查询，并持久化用户上一次确认的发布项/模板选择。

## SKILL_DIR 与多份副本

- 下文 `<SKILL_DIR>` 指**当前会话实际加载的 ee-build skill 根目录**。
- **同一次流程中**，读取与写入缓存必须落在**同一** `SKILL_DIR` 下，否则会出现「写了缓存却读不到」。

## 缓存目录

```
<SKILL_DIR>/assets/.cache/
├── repo-release-template.json       # 仓库 -> 发布项列表 + 模板候选
└── selected-release-template.json   # 仓库 -> 用户确认选择
```

## 1) 仓库维度缓存

文件：`<SKILL_DIR>/assets/.cache/repo-release-template.json`

```json
{
  "repos": [
    {
      "repository": "ssh://git@git.sankuai.com/<org>/<repo>.git",
      "releases": [
        {
          "id": <release_id>,
          "name": "<release_name>",
          "appkey": "<appkey>",
          "build_templates": [
            { "id": <template_id>, "name": "<template_name>", "env": "<env>" }
          ]
        }
      ],
      "last_updated": "2026-02-25T08:20:00Z"
    }
  ]
}
```

### 写入规则

- 由工作流在调用 `release search` 后写入
- 使用 `repository` 作为唯一键
- 已存在仓库：覆盖 `releases` 并更新 `last_updated`
- 新仓库：追加新条目

### 读取方式

- 直接读取 `<SKILL_DIR>/assets/.cache/repo-release-template.json`
- 根据 `repository` 字段匹配当前仓库

## 2) 用户选择缓存

文件：`<SKILL_DIR>/assets/.cache/selected-release-template.json`

```json
{
  "selections": [
    {
      "repository": "ssh://git@git.sankuai.com/<org>/<repo>.git",
      "release": {
          "id": <release_id>,
          "name": "<release_name>"
      },
      "template": {
        "id": <template_id>,
        "name": "<template_name>",
        "env": "<env>"
      },
      "branch_behavior": "temp_branch",
      "deploy_type": "Maven",
      "last_updated": "2026-02-25T08:21:00Z",
      "last_build_job_id": "uuid-after-user-confirmed-build",
      "last_build_at": "2026-02-25T08:25:00Z"
    }
  ]
}
```

### 字段说明

| 字段 | 类型 | 说明 |
|------|------|------|
| `repository` | string | 仓库地址，作为主键 |
| `release` | object | 用户确认的发布项（id, name） |
| `template` | object | 用户确认的模板（id, name, env） |
| `branch_behavior` | string | 分支行为选择：`"temp_branch"` 或 `"push_current"`。仅记录用户显式选择的偏好 |
| `deploy_type` | string | 可选，部署目标类型：`"Maven"` / `"AutoDeploy"` / 其他。从 `build-cli template detail` 的 `DeployType` 字段获取 |
| `last_updated` | string | 最后更新时间（ISO 8601） |
| `last_build_job_id` | string | 可选，最近一次构建任务 ID |
| `last_build_at` | string | 可选，最近一次构建时间 |

**`branch_behavior` 说明**：
- `"temp_branch"`（默认）：用户选择创建临时分支（`build-cli git sync`）
- `"push_current"`：用户选择先推送当前分支（`git push`）
- 用于在 workflow-build 和 workflow-fix 中保持用户偏好
- 若构建时因“工作区干净且当前分支与远端一致”而直接使用当前分支，该路径属于即时执行策略，**不写入新的 `branch_behavior`**

**`deploy_type` 说明**：
- `"Maven"`：用户选择了 Maven 发布类型的模板。后续构建流程需要进入 Maven 发布工作流（见 `references/workflow-maven-deploy.md`）
- 其他值或缺失：默认走常规构建流程
- 写入时机：用户确认模板选择后，从 `build-cli template detail` 输出的 `DeployType` 字段获取并写入

**`last_build_job_id` / `last_build_at`**：
- 可选：在 **`build-cli build` 成功返回任务号** 之后写入
- 便于追溯最近一次构建
- 是否写入由执行方按需决定（见 `SKILL.md` 自动化要点）

### 写入规则

- 由工作流在用户确认后显式写入
- 使用 `repository` 作为唯一键
- 同仓库重复写入会覆盖之前选择，并刷新 `last_updated`
- **branch_behavior**: 仅在用户显式选择分支处理方式时写入（`"temp_branch"` 或 `"push_current"`）
- **deploy_type**: 从 `build-cli template detail` 输出的 `DeployType` 字段获取并写入
- 发起构建成功后更新 `last_build_job_id` 与 `last_build_at`（可与 `last_updated` 同为一次原子写入）

### 读写方式

- 读取 `assets/.cache/selected-release-template.json`
- 写入时按 `repository` 作为主键进行更新或追加（建议临时文件 + 原子替换）

## 缓存更新建议

- 用户未要求刷新时：优先读取仓库缓存
- 用户说“刷新/更新/重新获取”时：强制执行 `release search`
- 每次用户完成发布项+模板确认后：更新 `selected-release-template.json`，同时写入 `deploy_type` 字段（从 `DeployType` 获取）
- 构建成功后可选更新 `last_build_job_id` / `last_build_at`，与模板确认策略无强制绑定