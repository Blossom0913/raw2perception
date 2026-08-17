# build-cli 使用指南

`build-cli`（`@ee/build-cli`）是 ee-build Skill 的核心 CLI 工具。

## 安装

```bash
npm install -g @ee/build-cli --registry=http://r.npm.sankuai.com
```

## 命令参考

### 认证相关

```bash
# 登录
build-cli login

# 查看登录状态
build-cli status

# 查看当前用户
build-cli whoami

# 登出
build-cli logout
```

### 发布项与模板

```bash
# 搜索仓库关联的发布项
build-cli release search -u "ssh://git@git.sankuai.com/<org>/<repo>.git"

# 列出构建模板
build-cli template list -r <release_id>

# 查询模板详情
build-cli template detail -r <release_id> -t <template_id>
```

### 构建任务

```bash
# 发起构建
build-cli build -r "<release_name>" -t "<template_name>" --commit "<commit_hash>" --branch "<branch_name>" --tag "<tag_name>"

# 发起构建并覆盖模板环境变量（可多次指定）
build-cli build -r "<release_name>" -t "<template_name>" --overwrite-env "KEY1=VALUE1" --overwrite-env "KEY2=VALUE2"

# 查询任务详情
build-cli job detail -j <job_id>

# 获取任务日志
build-cli job log -j <job_id>

# 轮询等待任务完成
build-cli job wait -j <job_id> --interval 10 --timeout 30
```

### Git 同步

```bash
# 同步当前工作区到临时分支
build-cli git sync [repo_path]
```

输出：
```json
{
  "changed": true,
  "commit": "<commit_hash>",
  "temp_branch": "temp/build-skill/bs-<timestamp>-<pid>"
}
```

## 输出格式

所有命令默认输出简洁格式，加 `--json` 查看原始响应。

## 构建源码选择

`build-cli build` 支持同时传 `--branch`、`--tag`、`--commit`。当同时传入多个参数时，CLI 会按 `branch > tag > commit` 选择一个生效，并输出提示说明忽略了哪些参数。

### release search

```
Found 2 release(s):
  ID: 123 Name: my-project
  ID: 456 Name: my-project-test
```

### template list

```
Found 3 template(s):
  ID: 100 Name: build-dev Env: test
  ID: 101 Name: build-prod Env: production
  ID: 102 Name: build-staging Env: staging
```

### template detail

```
Name: build-dev
Env: test
Description: Development build template
BuildEnv:
  KEY1: "value1"
  KEY2: "value2"
BuildOptions:
  KEY3: "value3"
  KEY4: "value4"
```

### build

```
JobID: xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx
URL: https://<domain>/job/xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx
```

### job detail

```
ID: xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx
Status: [SUCCESS]
User: <username>
BuildTemplate: <template_name>
Repository: ssh://git@git.sankuai.com/<org>/<repo>.git
Created: 2026-04-01 08:18:35
Finished: 2026-04-01 08:19:18
Duration: 43s
Steps:
  [SUCCESS] prepare: 0s
  [SUCCESS] checkout: 1s
  [SUCCESS] select: 0s
  [SUCCESS] image: 1s [ImageLocalCache,ImageCache]
  [SUCCESS] build: 29s [UseGoModuleCache]
  [SUCCESS] pack: 1s
  [SUCCESS] collect: 0s
Package: <package_name> (<package_id>)
```

### job wait

轮询输出：
```
[RUNNING] Step 5/7
[SUCCESS] Step 7/7
```

完成时输出与 `job detail` 相同。

## DeployType 字段说明

`DeployType` 字段表示模板的部署目标类型：

| 值 | 含义 |
|------|------|
| `Maven` | Maven 发布（发包到 Maven 仓库） |
| `AutoDeploy` | 自动部署（默认） |
| 其他 | 其他部署类型 |

当 `DeployType: Maven` 时，输出中会出现专门的 `MavenOptions` 段落。

## MavenOptions 字段说明

当 `DeployType: Maven` 时，模板详情会包含 `MavenOptions` 段落。

- `MavenOptions` 的**完整参数说明**见 `references/workflow-maven-deploy.md`
- Maven 场景下如何根据 `MavenOptions` 识别产物坐标，也统一见 `references/workflow-maven-deploy.md`
- 本文仅保留输出示例，避免与 Maven 专项流程重复维护

### Maven 模板输出示例

```
Name: <template_name>
Env: <env>
Description: <template_description>
DeployType: Maven
BuildEnv:
  <field_1>: <value_or_placeholder_1>
  <field_2>: <value_or_placeholder_2>
  <field_3>: <value_or_placeholder_3>
MavenOptions:
  java_version: <java_version>
  maven_offline: <true_or_false>
  pom_path: <pom_path>
```

## 全局选项

| 选项 | 说明 |
|------|------|
| `--json` | 以 JSON 格式输出（支持：release, template, build, job detail, job wait） |
| `--ciba` | 强制使用 CIBA 认证 |
| `--browser` | 强制使用浏览器 SSO 登录 |
| `--tag <name>` | 指定构建使用的 Git tag |
| `--interval <seconds>` | 轮询间隔（仅 job wait，默认 10 秒） |
| `--timeout <minutes>` | 等待超时（仅 job wait，默认 30 分钟） |
| `--overwrite-env <KEY=VALUE>` | 覆盖或新增环境变量（可多次指定，也可用于新增模板中没有的环境变量） |