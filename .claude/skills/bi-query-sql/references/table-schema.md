# 表结构获取

> 使用 `dsx` CLI 工具查询表结构，通过环境切换支持国内/海外。
>
> ⚠️ **所有 `dsx` 命令均须通过 shim 调用**，以确保在 CatDesk 环境下正确处理登录认证（patch open 模块）。
> 请将下文所有 `dsx <子命令>` 替换为 `node "<skill_dir>/scripts/dsx-shim.js" <子命令>`。
> 例如：`dsx table search` → `node "<skill_dir>/scripts/dsx-shim.js" table search`

## 0. 前置检查：确认 dsx 可用并切换环境

**每次进入本流程前必须执行，不可跳过。**

### 切换环境

根据当前任务的目标 region 执行对应命令：

- **国内**：`node "<skill_dir>/scripts/dsx-shim.js" env production --domestic`
- **海外**：`node "<skill_dir>/scripts/dsx-shim.js" env production --intl`

- 成功 → 继续执行
- 失败 → **停止**，提示用户检查 dsx 安装状态

### 确认登录状态

```bash
node "<skill_dir>/scripts/dsx-shim.js" login
```

**登录结果判断（唯一依据：exit code）**：
- 命令**成功退出（exit code 0）** → 登录成功，继续执行（stderr 中出现 `mtsso login failed, falling back to browser login` 属于正常降级日志，**不代表失败**，忽略即可）
- 命令**失败（exit code 非 0）** → **停止**，展示错误信息，提示用户重新登录

## 1. 搜索表

> **前置判断：用户是否已提供完整表名？**
>
> - 用户**明确提供了 `<db>.<table>`**（库名 + 表名均已知）→ **跳过本节，直接进入第 2 节「获取字段结构」**
> - 用户只提供了模糊关键词、表名片段或中文描述 → **执行下方搜索流程**

```bash
node "<skill_dir>/scripts/dsx-shim.js" table search "<关键词>" --size 10
```

带过滤条件（如只搜 Hive 表，或按库名精确匹配）：

```bash
node "<skill_dir>/scripts/dsx-shim.js" table search "<关键词>" --engine hive --size 10
node "<skill_dir>/scripts/dsx-shim.js" table search "<关键词>" --db <db_name> --size 10
```

**常用参数：**
- 位置参数 `<关键词>`：ES 文本相关性搜索，匹配表名、注释、字段等
- `--db <db>`：库名精确匹配
- `--table <table>`：表名模糊匹配
- `--column <column>`：字段名模糊匹配
- `--table-comment <comment>`：表注释分词匹配
- `--column-comment <comment>`：字段注释分词匹配
- `--engine <engines>`：存储引擎过滤，如 `hive`、`doris`（多个用逗号分隔）
- `--layer <layers>`：数仓分层过滤（多个用逗号分隔）
- `--owner <mis>`：按负责人 MIS 过滤
- `--project <project>`：按项目组过滤
- `--recommend`：仅返回推荐表
- `--page <page>`：页码，默认 1
- `--size <size>`：每页条数，默认 10

**返回数据解析（JSON）：**

表级信息（`data` 对象）：
- `total_count`：匹配总数
- `tables`：表列表，每个表包含：
  - `dsn`：数据源名
  - `db_name`：数据库名
  - `table_name`：表名，完整引用格式为 `<db_name>.<table_name>`
  - `engine`：存储引擎（如 `hive`、`doris`）
  - `comment`：表注释
  - `owner`：负责人列表
  - `project`：项目组
  - `layer`：数仓分层
  - `heat`：热度
  - `security_level`：安全等级

> 注意：`dsx table search` 只返回表级元信息，不含字段列表。确认目标表后，需通过 `table inspect` 获取字段结构（见第 2 节）。

## 2. 多表确认与字段结构获取

**确认目标表（经过搜索时）：**
- 搜索结果 **1 张表** → 直接进入字段结构获取
- 搜索结果 **多张表** → **必须列出所有结果让用户选择，禁止自动选择**（包括按热度猜测）
  - 原因：skill 面向全公司，不同团队对同名表需求不同，热度不代表用户真实意图
- 搜索结果 **0 张表** → 提示用户调整关键词后重新搜索，或确认完整的 `<db>.<table>` 名称

**获取字段结构：**

确认目标表后（或用户直接提供了完整表名时），执行：

```bash
node "<skill_dir>/scripts/dsx-shim.js" table inspect <db>.<table> --schema
```

**参数：**
- `<db>.<table>`：完整表引用，`db` 来自用户输入或搜索结果的 `db_name`，`table` 来自 `table_name`
- `--engine <engine>`：引擎类型，**默认 `hive`**；查询非 Hive 表（如 Doris）时必须指定，否则可能返回空结果；使用 `<dsn>.<db>.<table>` 格式时忽略此选项

**返回数据解析（JSON）：**

`data.summary`：表元信息（`db_name`、`table_name`、`engine`、`comment`、`owner`、`project`）

`data.schema`：
- `partition_columns`：分区字段列表，每项含 `name`、`type`、`comment`
- `data_columns`：普通字段列表，每项含 `name`、`type`、`comment`

## 3. 展示格式

**必须使用 Markdown 表格**：

| 字段名 | 类型 | 说明 |
|---|---|---|

规则：
- 先输出表元信息（表名、引擎、描述），再输出字段表格
- 普通字段（`data_columns`）在前，分区字段（`partition_columns`）排在末尾
- 分区字段在说明列末尾标注 `⚡分区`
- 末尾汇总：共 X 个字段，其中 X 个分区字段