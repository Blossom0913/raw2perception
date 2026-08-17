# SQL 模板管理

> 当前仅支持魔数 **2.0** 版本。若用户提到魔数 1.0，告知暂不支持并停止。

---

## 前置：SQL-CLI 检查

> ⚠️ **重要**：本文档中所有 `sql` 命令均须通过 shim 调用，以确保在 CatDesk 环境下正确处理登录认证。
> 请将下文所有 `sql <子命令>` 替换为 `node "<skill_dir>/scripts/sql-shim.js" <子命令>`。

---

## 前置：切换线上环境与区域

**每次进入本流程前必须执行，不可跳过。**

根据国内/海外意图，直接执行（同时完成切换到 product 环境和区域）：

- **国内**：`node "<skill_dir>/scripts/sql-shim.js" env product --region cn 2>&1`
- **海外**：`node "<skill_dir>/scripts/sql-shim.js" env product --region intl 2>&1`

切换成功后继续（命令执行无报错即为成功）。

---

## 前置：确认目标空间（项目组）

若用户**未在请求中指定**空间，需先引导选择：

**步骤 1：列出可用空间**

```bash
node "<skill_dir>/scripts/sql-shim.js" project list -o json
```

返回 `data[]` 为顶层分类数组（`id: 1` 个人空间、`id: 3` 项目组空间），每项的 `children[]` 才是真正的可选空间，`children[].id` 即后续步骤要传入的 `projectId`。

展示所有 `children` 项（含 `id`、`name`、`description`），请用户选择。

**步骤 2：切换到目标空间**

```bash
node "<skill_dir>/scripts/sql-shim.js" project <projectId> -o json
```

切换成功后继续进入功能路由。

---

## 功能路由

根据用户意图选择以下子流程之一：

### G-1 搜索 SQL 模板（关键词 / ID）

**按关键词模糊搜索**（名称匹配）：

```bash
node "<skill_dir>/scripts/sql-shim.js" template search -q "<关键词>" -o json
```

支持额外过滤参数（可与 `-q` 组合）：
- `--managed true`：只看我管理的模板
- `--shared true`：只看分享给我的模板

**按 ID 查找**（用户直接给出模板 ID 时）：

`-q` 只支持名称关键词搜索，无法按 ID 直接过滤。先执行不带 `-q` 的全量搜索（或带名称关键词缩小范围），再在返回结果中找 `resources[].id === <id>` 的项：

```bash
node "<skill_dir>/scripts/sql-shim.js" template search -o json
```

**返回结果处理**：

结果结构为 `data.folders[]`，每个 folder 包含：

| 字段 | 说明 |
|---|---|
| `folderId` | 文件夹 ID |
| `folderName` | 文件夹名称 |
| `children[]` | 子文件夹（递归相同结构） |
| `resources[]` | 该文件夹下的模板列表 |

`resources[]` 每项关键字段：

| 字段 | 说明 |
|---|---|
| `id` | 模板 ID |
| `name` | 模板名称 |
| `verNo` | 当前版本号 |
| `creatorMis` | 创建人 MIS |
| `creator.name` | 创建人姓名 |
| `createTime` | 创建时间（毫秒时间戳） |
| `modifyTime` | 最近更新时间（毫秒时间戳） |
| `lastModifierMis` | 最近编辑人 MIS |
| `dsName` | 数据源名称 |

**展示格式**：以表格列出命中的模板（`模板 ID`、`模板名称`、`所在文件夹`、`版本号`、`数据源`），提示用户选择某个模板以查看详情。

- 若 ID 精准匹配到唯一结果 → 直接进入 **G-4 查看模板详情**
- 若无结果 → 提示未找到，建议改用文件夹浏览（G-2）

---

### G-2 查看文件夹结构

```bash
node "<skill_dir>/scripts/sql-shim.js" template search -o json
```

不带 `-q` 时返回当前空间的**完整文件夹树**。

**展示格式**（树形缩进）：

```
📁 上线核心流程回归case (folderId: 86346)  [7 个模板]
📁 董帅 (folderId: 100507)                [14 个模板]
  📁 子分组A (folderId: xxx)              [3 个模板]
📁 魔数2.0 - SQL (folderId: 107)          [23 个模板]
  📁 子分组B (folderId: xxx)              [5 个模板]
```

展示后询问用户是否要查看某个文件夹下的所有模板（进入 G-3）或搜索关键词（进入 G-1）。

---

### G-3 获取指定文件夹下所有模板

用户指定文件夹后，从已有的 `template search -o json` 结果（G-1 或 G-2 已执行过则直接复用，否则先执行一次）中找到对应 `folderId` 的 folder，列出其 `resources[]`（含子文件夹的递归模板），无需额外发请求。

**展示格式**：表格列出 `模板 ID`、`模板名称`、`版本号`、`数据源`、`创建人`、`最近更新时间`。

展示后提示用户选择某个模板以查看详情。

---

### G-4 查看 SQL 模板详情

用户选定模板（获得 `id` 和 `verNo`）后：

```bash
node "<skill_dir>/scripts/sql-shim.js" template get <id> <verNo> -o json
```

**返回结果关键字段**：

| 字段 | 展示名 |
|---|---|
| `id` | 模板 ID |
| `name` | 模板名称 |
| `verNo` | 版本号 |
| `createTime` | 创建时间（毫秒转换为可读格式） |
| `createMis` | 创建人 |
| `modifyTime` | 最近更新时间（毫秒转换为可读格式） |
| `lastModifierMis` | 最近编辑人 |
| `dsName` | 数据源 |
| `statement` | SQL 内容 |

**展示格式**：

1. 元信息块（表格或列表）：模板 ID、名称、版本、创建人、创建时间、最近编辑人、最近更新时间、数据源
2. SQL 内容：使用 `sql` 代码块展示 `statement` 字段，保留原始换行格式

**模板变量处理**（执行前必须完成）：

> SQL 模板中的 `$$变量名` 分为两类：
> - **系统自动变量**：`$$today`、`$$yesterday`、`$$today_compact` 等，`query resolve` 执行时会自动展开，无需传 `--var`
> - **需赋值变量**：`query vars` 返回的即为此类（系统自动变量已被过滤），包含日期类（AI 可从上下文推断）和自定义类（必须询问用户）

**阶段一：解析需赋值的变量**

```bash
node "<skill_dir>/scripts/sql-shim.js" template vars <id> <verNo>
```

stdout 输出一行 JSON：

```json
{ "status": "ok", "vars": [...], "varsError": "<可选，vars解析失败时>" }
```

- `varsError` 存在时表示变量解析失败（如网络问题），`vars` 降级为空数组，`status` 仍为 `ok`
- 需要同时获取原始 SQL 时加 `--with-statement`，输出中会附加 `"statement"` 字段

`vars[]` 每项仅包含 LLM 决策所需字段：

| 字段 | 说明 |
|---|---|
| `name` | 变量名（如 `$$begindatekey`） |
| `inputType` | `date`（日期）/ `month`（月份）/ `input`（自定义） |
| `dateFormat` | 日期格式，仅 `date`/`month` 类型有值（如 `YYYYMMDD`、`YYYYMM`、`YYYY-MM-DD`） |
| `defaultValue` | 默认值，有值时可直接采用（无默认值时不含此字段） |

**根据 `vars` 结果分支**：

- `vars` 为空数组（或 `varsError` 存在但 `status=ok`）→ 直接进入阶段二（不传任何 `--var`）
- `vars` 非空 → 按 `inputType` 分别处理：

| `inputType` | 处理方式 |
|---|---|
| `date` | 若对话上下文中有明确时间线索（如"昨天""上周""4月1日""2026-04-28"），则按线索推断并**转换为 `dateFormat` 指定的目标格式**（例如用户说"2026-04-28"而 `dateFormat` 为 `YYYYMMDD`，则转换为 `20260428`），**无需询问用户**；若上下文**无任何时间线索**，且变量有 `defaultValue` 则采用默认值，否则**必须询问用户**；用户明确提供日期值但格式与 `dateFormat` 不一致时，同样自动转换，不报错 |
| `month` | 若对话上下文中有明确时间线索（如"上个月""3月""2026-04"），则按线索推断并**转换为 `dateFormat` 指定的目标格式**（例如用户说"2026-04"而 `dateFormat` 为 `YYYYMM`，则转换为 `202604`），**无需询问用户**；若上下文**无任何时间线索**，且变量有 `defaultValue` 则采用默认值，否则**必须询问用户**；用户明确提供月份值但格式与 `dateFormat` 不一致时，同样自动转换，不报错 |
| `input` | 语义未知，**必须向用户明确询问**后填入 |

所有 `input` 类型变量收集完毕后，进入阶段二。

**阶段二：渲染 SQL 并输出文件**

```bash
node "<skill_dir>/scripts/sql-shim.js" template resolve <id> <verNo> \
  --var begindatekey=20260401 \
  --var enddatekey=20260416 \
  --work-dir "<work_dir>"
```

- `--work-dir` 传入工作目录（即 `work_dir`），脚本自动生成 `<work_dir>/bi-query-sql/sql/<timestamp>_<random>.sql`，与普通 SQL 文件路径规范一致
- `--var` 仅传 `vars` 中出现的需赋值变量（系统自动变量不需要传）
- 无需赋值变量时同样执行此命令（不带任何 `--var`），系统变量会被自动展开

stdout 输出一行 JSON：

```json
{ "status": "ok", "vars": [...], "outputPath": "/absolute/path/to/xxx.sql" }
```

- `status === "error"` → 按错误处理表处理
- `status === "ok"` → `outputPath` 即为渲染后可执行 SQL 的文件路径

**后续引导**：将 `outputPath` 通过 `--sql-file` 传入执行流程（路径 A：SQL 检查 → 执行）。

---

### G-8 创建 SQL 模板

> **触发条件**：用户明确表示要「保存 / 创建 SQL 模板」「把这段 SQL 保存为模板」等意图时进入本流程。

**步骤 1：确认目标空间**

若前置「确认目标空间」流程尚未执行，先执行之（`project list` → 用户选择 → `project <projectId>`）。

**步骤 2：询问文件夹**

创建模板必须指定目标文件夹。如果用户未提供，先列出当前空间的文件夹结构（复用 G-2 结果或重新执行），然后**向用户询问**将模板保存到哪个文件夹，获得 `folderId`。

> 若用户指定的是文件夹名称，从搜索结果的 `folders[].folderId` / `folders[].folderName` 中匹配，确认唯一后使用其 `folderId`。

**步骤 3：确认模板元信息**

在执行创建命令前，向用户确认以下信息（若对话中已给出则无需再问）：

| 参数 | 是否必须 | 说明 |
|---|---|---|
| 模板名称 | ✅ 必须 | 显示在模板列表中的名称 |
| SQL 内容 | ✅ 必须 | 即要保存的 `statement` |
| 数据源名 `-d` | ✅ 必须 | 如 `hive`、`fra_hive` 等 |
| 文件夹 ID `-f` | ✅ 必须 | 步骤 2 已确认 |
| 引擎类型 `--engine` | ⭕ 可选 | 不填由平台默认推断 |
| 模板描述 `--desc` | ⭕ 可选 | 不填可留空 |

**步骤 4：执行创建**

```bash
node "<skill_dir>/scripts/sql-shim.js" template create \
  "<模板名称>" \
  "<SQL内容>" \
  -f <folderId> \
  -d <dsName> \
  [--engine <type>] \
  [--desc "<描述>"] \
  -o json
```

> **SQL 较长时**：可将 SQL 写入临时文件，使用 `--file` 参数传入 JSON 文件（格式见帮助），避免 shell 转义问题：
>
> ```bash
> node "<skill_dir>/scripts/sql-shim.js" template create --file /tmp/tpl.json -o json
> ```
>
> JSON 文件格式：`{ "name": "模板名", "statement": "SELECT ...", "folderId": 123, "dsName": "hive" }`

**返回结果处理**：

成功时返回新创建模板的信息，展示给用户：

| 字段 | 展示名 |
|---|---|
| `id` | 新模板 ID |
| `name` | 模板名称 |
| `verNo` | 初始版本号 |
| `folderId` | 所在文件夹 ID |
| `dsName` | 数据源 |

创建成功后提示用户可通过模板 ID 直接执行（进入 G-4 → 模板变量处理 → 提交执行）。

---

### G-9 更新 SQL 模板

> **触发条件**：用户明确表示要「修改 / 更新某个模板」「改一下模板的 SQL / 名称 / 数据源」等意图时进入本流程。

**步骤 1：确认目标模板**

若用户未直接提供 `templateId`，先引导通过 G-1（搜索）或 G-2/G-3（文件夹浏览）定位模板，获得 `templateId`。

**步骤 2：确认要更新的字段**

向用户确认本次要修改哪些字段（若对话中已给出则无需再问）：

| 参数 | 说明 |
|---|---|
| `--name <name>` | 新模板名称 |
| `--statement <sql>` / `--file <path>` | 新 SQL 内容（SQL 较长时用 `--file` 传 JSON 文件） |
| `-d, --ds <dsName>` | 新数据源名 |
| `-f, --folder <id>` | 移入新文件夹（需提供 `folderId`） |
| `-e, --engine <type>` | 新引擎类型 |
| `--desc <text>` | 新模板描述 |

> 所有参数均为**可选**，只需传入实际要修改的字段；未传入的字段保持原值不变。
> 至少需要提供一个要修改的字段，否则无需执行命令。

**步骤 3：执行更新**

```bash
node "<skill_dir>/scripts/sql-shim.js" template update <templateId> \
  [--name "<新名称>"] \
  [--statement "<新SQL>"] \
  [-d <dsName>] \
  [-f <folderId>] \
  [-e <type>] \
  [--desc "<描述>"] \
  -o json
```

> **SQL 较长时**：将更新参数写入临时 JSON 文件，通过 `--file` 传入，避免 shell 转义问题：
>
> ```bash
> node "<skill_dir>/scripts/sql-shim.js" template update <templateId> --file /tmp/tpl_update.json -o json
> ```
>
> JSON 文件格式（仅含要修改的字段）：`{ "name": "新名称", "statement": "SELECT ..." }`

**返回结果处理**：

成功时展示更新后模板的信息：

| 字段 | 展示名 |
|---|---|
| `id` | 模板 ID |
| `name` | 模板名称 |
| `verNo` | 新版本号（每次更新后递增） |
| `folderId` | 所在文件夹 ID |
| `dsName` | 数据源 |

更新成功后提示用户可立即执行新版本（进入 G-4，使用最新 `verNo`）。

---

## 错误处理

| 场景 | 处理 |
|---|---|
| sql-cli 安装/更新失败 | 提示用户手动执行 `npm install -g @datafe/sql-cli --registry=http://r.npm.sankuai.com` |
| 登录失败（exit code 非 0） | 提示用户手动执行 `node "<skill_dir>/scripts/sql-shim.js" login` 重新登录（CatDesk 下会先尝试 MOA 换票，失败后自动降级走浏览器 SSO，exit code 0 即为成功） |
| `sql project list` 返回空列表 | 提示用户当前账号无可用空间 |
| `sql template search` 结果为空 | 提示无匹配模板，建议换关键词或浏览文件夹 |
| `sql template get` 返回错误 | 展示错误信息，提示检查 id/verNo 是否正确 |
| `sql template create` 返回错误（如文件夹 ID 不存在、数据源名称无效） | 展示错误信息，提示用户检查 `-f`（folderId）与 `-d`（dsName）是否正确 |
| `sql template create` 返回错误（权限不足） | 提示用户当前账号对该文件夹无写入权限，建议切换到个人空间或联系管理员 |
| `sql template update` 返回错误（模板 ID 不存在） | 展示错误信息，提示检查 templateId 是否正确 |
| `sql template update` 返回错误（权限不足） | 提示用户当前账号对该模板无编辑权限，建议确认是否为模板管理员 |
| `template vars` 返回 `status=error, step=get` | template get 失败，提示检查模板 id/verNo 是否正确 |
| `template vars` 返回 `varsError` 字段（但 `status=ok`） | vars 解析失败（如网络问题），继续进入阶段二，不传 `--var`（系统变量会被自动展开） |
| `template resolve` 返回 `status=error, step=resolve`，message 含"不存在该系统变量" | SQL 中含不被支持的 `$$变量名`，提示用户手动修改 SQL 后再执行 |
| `template resolve` 返回 `status=error, step=resolve`，message 含缺少变量值 | `--var` 传入不完整，检查 `vars` 结果并补全 `input` 类型变量的值 |
| 用户指定魔数 1.0 | 告知当前仅支持魔数 2.0，停止流程 |