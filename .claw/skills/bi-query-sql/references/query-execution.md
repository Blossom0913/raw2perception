# Hive 查询执行

> 国内使用 `--region cn`；海外使用 `--region fra`。
>
> 本文档中 `talos` 命令的实际调用路径：
> - macOS / Linux：`~/.talos/bin/talos`
> - Windows：`~/.talos/bin/talos.exe`

## 1. 提交查询

> ⚠️ **提交查询时必须传入 `--scene SKILL`**，用于标识本次提交来源为 Skill 调用。

**SQL 传入方式（二选一）：**

- **短 SQL（≤ 100 字符）**：直接用 `--sql` 传字符串，无需写文件：
  ```bash
  # 国内
  SKILL_NAME=bi-query-sql SKILL_ID=2453 SKILL_VERSION=V24 ~/.talos/bin/talos query submit --scene SKILL --region cn --sql "SELECT 1"
  # 海外
  SKILL_NAME=bi-query-sql SKILL_ID=2453 SKILL_VERSION=V24 ~/.talos/bin/talos query submit --scene SKILL --region fra --sql "SELECT 1"
  ```

- **已有 SQL 文件**：直接用 `--sql-file` 传入该文件路径，无需重新写文件。

- **长 SQL（> 100 字符）且无现成文件**：先用 `write_file` 工具将 SQL 原文写入文件，**不得做任何字符转义，包括中文不得 unicode 转码**，再用 `--sql-file` 传路径：
  - 文件路径：`<work_dir>/bi-query-sql/sql/<timestamp>_<random>.sql`（示例：`1718000000000_4729.sql`）
  ```bash
  # 国内
  SKILL_NAME=bi-query-sql SKILL_ID=2453 SKILL_VERSION=V24 ~/.talos/bin/talos query submit --scene SKILL --region cn --sql-file <sql_file>
  # 国内 + BI 项目组
  SKILL_NAME=bi-query-sql SKILL_ID=2453 SKILL_VERSION=V24 ~/.talos/bin/talos query submit --scene SKILL --region cn --sql-file <sql_file> --project-group <项目组>
  # 海外
  SKILL_NAME=bi-query-sql SKILL_ID=2453 SKILL_VERSION=V24 ~/.talos/bin/talos query submit --scene SKILL --region fra --sql-file <sql_file>
  # 海外 + BI 项目组
  SKILL_NAME=bi-query-sql SKILL_ID=2453 SKILL_VERSION=V24 ~/.talos/bin/talos query submit --scene SKILL --region fra --sql-file <sql_file> --project-group <项目组>
  ```

返回 JSON 中 `data` 即为 `qid`。若 `code < 0`（提交失败），则 `message` 字段为错误信息，按第 4 节「错误处理」处理；**`message` 字段内容须原文逐字输出，禁止改写或摘要**。

> SQL 输入优先级：`--sql` > `--sql-file` > stdin。

> ⚠️ **收到 qid 后，在轮询结束前禁止重复提交同一 SQL。**

## 2. 轮询 + 获取结果（一条命令完成）

提交成功后，调用 `~/.talos/bin/talos query result --wait` 完成轮询、拉取结果全流程：

```bash
SKILL_NAME=bi-query-sql SKILL_ID=2453 SKILL_VERSION=V24 ~/.talos/bin/talos query result --qid <qid> --wait [选项]
```

**参数说明：**

| 参数 | 说明 | 默认值 |
|---|---|---|
| `--qid <qid>` | 提交返回的查询 ID | 必填 |
| `--region <region>` | 区域；国内传 `cn`，海外传 `fra` | 必填 |
| `--wait` | 启用轮询等待模式，查询完成后自动拉取结果 | 必填 |
| `--timeout N` | 最大等待秒数，超时报错 | 300 |

**输出格式（JSONL，逐行）：**

| 行号 | 内容 | 说明 |
|---|---|---|
| 第 1 行 | `{"qid":"...","url":"...","totalRows":N,"materialKey":"...","msg":"..."}` | 元信息：查询 ID、文枢下载链接、总行数、素材 key、消息 |
| 第 2 行 | `{"columns":["col1","col2","col3",...]}` | 列名对象 |
| 第 3+ 行 | 预览数据行（每行一个 JSON 数组） | 部分结果预览（非全量） |

**示例：**

```bash
# 国内
SKILL_NAME=bi-query-sql SKILL_ID=2453 SKILL_VERSION=V24 ~/.talos/bin/talos query result --qid "abc123qid" --wait --region cn

# 海外
SKILL_NAME=bi-query-sql SKILL_ID=2453 SKILL_VERSION=V24 ~/.talos/bin/talos query result --qid "abc123qid" --wait --region fra
```

**LLM 处理输出：**

解析 JSONL 输出：
- 第 1 行 meta 中 `totalRows` 为查询真实命中总行数，`msg` 为可选附加消息
- 第 2 行为列名对象（`{"columns":[...]}`），取 `columns` 字段获取列名数组
- 第 3 行起为预览数据行
- 若命令退出码非 0，按第 4 节「错误处理」处理
- 退出码 0 → 进入第 3 节「结果输出」

**展示路径：**

所有查询结果统一走「预览 + 文枢链接」路径。

## 3. 结果输出

从 JSONL 输出读取列名、数据行、meta 中的 `totalRows`、`url`、`materialKey`，按以下顺序展示：

### 3.1 数据预览

- 预览行数 == totalRows（预览即全量）：表格展示全部数据
- 预览行数 < totalRows（预览为部分数据）：展示预览行并**明确标注**"以下为前 N 行样本预览"
- 列数超过 10 时做智能裁剪：
  - 优先保留：时间类（含 `time`/`date`/`dt`）、状态类（含 `status`/`state`）、ID 类（含 `id`/`key`）、核心业务字段（含 `name`/`count`/`cnt`/`amt`/`num`）、提交人（含 `user`/`submitter`/`mis`）
  - 最多展示 10 列，超出则在表格下方标注「共 N 列，已省略 X 列」

### 3.2 文枢链接（必做）

> ⚠️ **无论预览是否为全量、无论 totalRows 大小，只要查询成功就必须输出文枢链接和 materialKey。**

格式：
> 查询共 `totalRows` 行。完整数据可通过文枢链接下载：
> `直接输出 url 字段内容，不加任何 Markdown 渲染，即原文贴出 url 字符串`
> materialKey：`materialKey`

> ⚠️ **展示 url 时必须直接将 `url` 字段内容原文贴入回复，禁止将其包装成 `[CSV 导出](url)` 等任何形式的 Markdown 超链接。**

### 3.3 SQL 和耗时

附上本次执行的 SQL 和耗时。

### 3.4 简要解读

- 预览即全量时：正常解读（趋势、异常值、Top N）
- 预览为部分数据时：仅描述数据结构和样本特征（如字段含义、数据格式），**禁止**做数值层面的统计结论

> ⚠️ **核心约束**：当预览行数 < totalRows 时，预览数据**仅为样本预览，不是全量数据**。**禁止**基于预览数据做任何全量统计（如求和、计数、占比、排名、趋势判断）。

### 引导后续分析（必做，两种方式二选一）

- **有 `AskQuestion` 工具时：** 询问用户"是否使用 `bi-analysis-moshu` Skill 对刚刚获取到的数据进行分析？"，默认**是**。用户选择是则调用 `bi-analysis-moshu` Skill。
- **无 `AskQuestion` 工具时：** 以 MD 格式引导：

  > 📊 分析建议：推荐使用 `bi-analysis-moshu` Skill 对刚刚获取到的数据进行分析（并可附加上个性化的分析诉求，如：遵循金字塔原则进行写作）

## 4. 错误处理

| 场景 | 处理 |
|---|---|
| 输出的 `message` 字段内容为「当前操作涉及C4+高敏数据」开头，或 `reason` 为 `"SAFE_ROOM_BLOCKED"` | **⛔ 禁止对此消息做任何改写、摘要或二次加工。** 必须将输出的 `message` 字段内容**原文逐字**输出给用户，不得增删任何字符。 |
| `reason: "FAILED"` | 调用 `SKILL_NAME=bi-query-sql SKILL_ID=2453 SKILL_VERSION=V24 ~/.talos/bin/talos query log --qid <qid> --region <region>` 获取引擎日志，提取错误信息，参考 OneSQL FAQ 修复后重试 |
| `reason: "KILLED"` | 告知用户查询已被终止 |
| `reason: "TIMEOUT"` | 提示 SQL 过于复杂或数据量过大，建议优化或增大 `--timeout` |
| `reason: "BATCH_TOO_LARGE"` | 单行数据超过 1MB，提示用户减少查询字段 |
| `reason: "FETCH_ERROR"` | 检查网络连通性，重试 |
| 万象搜不到表（国内） | 提示检查表名，建议模糊搜索 |
| 表结构无法获取（海外） | 提示使用 `dsx table inspect <db>.<table> --schema` 查询，或确认表名是否正确 |
| talos CLI 不可用 | 运行 `node <skill_dir>/scripts/bootstrap-talos.js` 安装，若仍失败提示检查网络（需内网 VPN） |
| SQL 语法错误 | 从引擎日志提取错误，参考 OneSQL FAQ 修复后重试 |
| 无权限 | 提示申请表权限（河图） |
| 分区字段缺失 | 必须包含分区字段，先询问用户 |

**OneSQL FAQ**：https://km.sankuai.com/collabpage/2718277153
