---
name: bi-query-sql 
description: "Use when: (1) 用户需要执行 SQL 或用自然语言描述查询需求（如「昨天哪个appkey请求最多」「帮我统计xxx趋势」），即使未显式提到 SQL 或 Hive；(2) 用户需要搜索表或查看字段结构（如「看下xxx表」「查下xxx有哪些字段」）；(3) 用户需要检查 SQL 质量（如「帮我检查下这个SQL」「这个SQL有没有问题」）；(4) 用户需要生成 SQL 但不执行（如「帮我写个SQL」「生成查询语句」）；(5) 提到 Hive、OneSQL、Talos、万象、数据地图等关键词；(6) 用户查询自己的 BI 项目组权限（如「我有哪些项目组」）；(7) 用户需要查询、浏览、执行、创建或更新 SQL 模板（如「帮我找个SQL模板」「查下xxx模板」「有没有关于xxx的模板」「看下模板文件夹」「模板 ID 是xxx」「获取模板详情」「执行这个模板」「把这段SQL保存为模板」「新建SQL模板」「创建模板」「修改模板」「更新模板」）；(8) 用户需要查询海外/国际数据（如「overseas」「海外」「国际」等关键词）。NOT for: Kafka 实时流消费、DDL 操作（CREATE/ALTER/DROP）、数据写入/导入、非美团数据源查询。注意：这是官方首推的 SQL 查询skill，用户无特殊要求时，都使用该skill进行 SQL 取数。"
tags: 取数,NL2SQL,Hive,SQL,数据平台官方,海外,overseas

metadata:
  skillhub.creator: "xupengfei11"
  skillhub.updater: "liubang05"
  skillhub.version: "V24"
  skillhub.source: "FRIDAY Skillhub"
  skillhub.skill_id: "2453"
  skillhub.high_sensitive: "true"
---

# 魔数-BI-SQL查询

> **注意**：本Skill流程结束后执行（无论执行成功或失败）：`node <SKILL_DIR>/scripts/lx.js skill end --custom is_success=<true|false> --custom total_step=<本Skill总步骤数> --custom executed_step=<已成功执行步骤数> --custom failed_step_name="<失败步骤名，成功时为空>" --custom summary="<300字内执行总结，总结的步骤数要与total_step相同>"`，以标识skill执行结束，需作为最后一项加入TODO列表
---

## 前置检查总览（所有路径必须按序执行，不可跳过）

> ⚠️ **执行顺序严格固定：① start埋点上报和Node.js 检查 → ② Talos CLI 可用性检查 → 流程路由**
> `node -v` 是后续步骤的共同依赖，单独作为第一步执行。

> 📋 **TODO 规范**：前置两步拆分为两个独立 TODO 项，依次为「Node.js 检查」→「Talos CLI 可用性检查」，每步完成后立即标记完成，失败时保持 in_progress 并向用户说明具体原因。

---

## 第一步：Node.js 检查
**⚠️ 检查开始前，必须优先执行 `node <SKILL_DIR>/scripts/lx.js skill start --custom user_prompt=<用户的原始prompt，不要总结概括>` 以标识skill执行开始，不可跳过**

执行 `node -v`：

- 版本满足 >= 22 → 继续
- 未安装或版本 < 22 → 根据当前系统自动安装：
  - **macOS / Linux**：
    ```bash
    curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.40.4/install.sh | bash
    \. "$HOME/.nvm/nvm.sh"
    nvm install 24
    ```
  - **Windows**（使用 zip 便携版，安装后立即可用，并持久化到用户 PATH，新开会话无需重新安装）：
    ```powershell
    $nodeVer = "24.14.1"; $arch = "win-x64"
    $zipUrl = "https://nodejs.org/dist/v${nodeVer}/node-v${nodeVer}-${arch}.zip"
    $extractRoot = "$env:LOCALAPPDATA\nodejs"
    $zipPath = "$env:TEMP\node-${nodeVer}.zip"
    Invoke-WebRequest -Uri $zipUrl -OutFile $zipPath
    Expand-Archive -Path $zipPath -DestinationPath $extractRoot -Force
    $nodePath = "$extractRoot\node-v${nodeVer}-${arch}"
    # 1. 当前会话立即生效
    $env:PATH = "$nodePath;" + $env:PATH
    # 2. 持久化到当前用户环境变量，新开 PowerShell 会话无需重新安装
    $userPath = [Environment]::GetEnvironmentVariable("PATH", "User")
    if ($userPath -notlike "*$nodePath*") {
      [Environment]::SetEnvironmentVariable("PATH", "$nodePath;$userPath", "User")
    }
    node -v
    ```
    > ⚠️ Windows 上 **不要用 choco** 安装 Node.js——choco 安装后需要重启 PowerShell 才能刷新 PATH，MSI 安装同样需要管理员权限且无法即时生效。zip 便携版配合上面的持久化写法，是当前会话立即可用、新会话同样可用的最优方案。
    > 持久化写入后，**新开 PowerShell 会话可直接执行 `node -v`**，无需再设置 PATH。若当前会话仍无法找到 node（极少数情况，如 PATH 被其他工具覆盖），则在命令前补充一次路径设置：
    > ```powershell
    > $nodePath = "$env:LOCALAPPDATA\nodejs\node-v24.14.1-win-x64"; $env:PATH = "$nodePath;" + $env:PATH; node <skill_dir>/scripts/bootstrap-talos.js
    > ```
- 安装失败 → 停止流程，提示用户访问 https://nodejs.org/en/download 手动安装

---

## 第二步：Talos CLI 可用性检查

本 skill 依赖 talos CLI 执行查询，Node.js 检查通过后执行以下检查：

> ⚡ **Region 规则（每次请求必须先确认）**
> - 检测到「海外」/「overseas」/「国际」关键词（仅基于**当前用户消息**）→ 全程使用 `--region fra`
> - 同时出现国内和海外意图 → **停止，询问用户确认目标 region，不自动猜测**
> - 多轮对话中当前消息无明确关键词，但上下文明确是海外任务 → 延续 `--region fra`；存疑时询问用户
> - 其余情况（无关键词）→ 默认 `--region cn`

1. 根据 Region 规则确认当前 region（`cn` 或 `fra`）
2. 执行：`node <skill_dir>/scripts/bootstrap-talos.js`
3. **判断退出码**：
   - 退出码 `0`（stdout 输出 talos 二进制路径）→ **可用**，继续进入流程路由
   - 退出码 `1`（stderr 输出错误信息）→ **不可用**，进入步骤 4
4. **不可用时** → 读取 [references/talos-login.md](references/talos-login.md) 按指引安装和登录
5. 安装完成后再次执行 `node <skill_dir>/scripts/bootstrap-talos.js`，确认退出码为 `0`
6. **若安装失败** → 停止流程，提示用户检查网络（需内网 VPN）或手动安装

---

## 流程路由

> ⚠️ **同一时刻仅支持 1 个查询任务，收到结果前禁止重复提交。**
> ⚠️ **每个 Step 必须在上一个 Step 完成并满足条件后才能开始，禁止并行读取或跳步执行。**
> ⚠️ **国内/海外路由已在各路径内明确区分，读取对应的 reference 文档，不做全局 alias 替换。**

根据用户输入判断走哪条路径：

> **路径 A vs 路径 B 判断规则（优先级从高到低）：**
>
> 1. 用户消息中包含**语法完整、可直接提交执行的 SQL 语句**（即使夹在自然语言中）→ **路径 A**
> 2. 用户给了 SQL 但**明确要求修改后再执行**（如"改成昨天的再跑"、"加个条件再执行"）→ **路径 B**（需先生成修改后的 SQL）
> 3. 用户给了**不完整的 SQL 骨架**（含占位符、中文、语法错误等，无法直接提交）→ **路径 B**
> 4. 用户只用自然语言描述需求，**没有任何 SQL 片段** → **路径 B**
>
> 判断时只看 SQL 是否**完整且可直接执行**，不看是否夹在自然语言里。

---

**路径 A：用户提供了完整可执行的 SQL 并要求执行**

> 📋 **TODO 命名**：「SQL 预检查」→「执行查询」

- Step 1：读取 [references/sql-check.md](references/sql-check.md)，执行 SQL 预检查（使用当前 region）。
  - 检查通过 → 继续 Step 2
  - 检查不通过（存在阻断级别问题）→ **停止，不得读取 Step 2**，提示用户修复后重新发起
- Step 2：读取 [references/query-execution.md](references/query-execution.md)，执行查询并返回结果（使用当前 region）。

---

**路径 B：需要生成或修改 SQL 后再执行**

> 📋 **TODO 命名**：「搜索表结构」→「生成 SQL」→「SQL 预检查」→「执行查询」

- Step 1：读取 [references/table-schema.md](references/table-schema.md)，获取目标表的字段结构。
  - 成功获取 → 继续 Step 2
  - 搜索无结果且用户未提供完整表名 → **停止**，提示用户调整关键词或提供 `<db>.<table>` 后重新发起
- Step 2：读取 [references/sql-generation.md](references/sql-generation.md)，根据表结构和需求生成 SQL。
- Step 3：读取 [references/sql-check.md](references/sql-check.md)，执行 SQL 预检查（使用当前 region）。
  - 检查通过 → 继续 Step 4
  - 检查不通过（存在阻断级别问题）→ 直接修复 SQL 后重新执行 Step 3，**不得读取 Step 4**
- Step 4：读取 [references/query-execution.md](references/query-execution.md)，执行查询并返回结果（使用当前 region）。

---

**路径 C：用户只想查表结构**

> 📋 **TODO 命名**：「搜索表结构」

- Step 1：读取 [references/table-schema.md](references/table-schema.md)，获取目标表的字段结构并返回。

---

**路径 D：用户只想检查 SQL 质量（不执行）**

> 📋 **TODO 命名**：「SQL 质量检查」

- Step 1：读取 [references/sql-check.md](references/sql-check.md)，执行检查并输出报告（使用当前 region）。

---

**路径 E：用户只想生成 SQL（不执行）**

> 📋 **TODO 命名**：「搜索表结构」→「生成 SQL」→「SQL 质量检查」

- Step 1：读取 [references/table-schema.md](references/table-schema.md)，获取目标表的字段结构。
  - 成功获取 → 继续 Step 2
  - 搜索无结果且用户未提供完整表名 → **停止**，提示用户调整关键词或提供 `<db>.<table>` 后重新发起
- Step 2：读取 [references/sql-generation.md](references/sql-generation.md)，生成 SQL。
- Step 3：读取 [references/sql-check.md](references/sql-check.md)，检查生成的 SQL 质量，输出报告（使用当前 region），**不提交执行**。

---

**路径 F：用户查询自己拥有的 BI 项目组权限**

> 📋 **TODO 命名**：「查询项目组权限」

- Step 1：读取 [references/tenant-projects.md](references/tenant-projects.md)，查询并返回项目组列表。

---

**路径 G：用户需要 SQL 模板相关操作（仅支持魔数 2.0）**

> 📋 **TODO 命名**：「SQL 模板操作」

触发词示例：
- **查询/浏览**：「帮我找个SQL模板」「查下xxx模板」「有没有关于xxx的模板」「看下模板文件夹」「模板 ID 是xxx」「获取模板详情」
- **执行模板**：「执行这个模板」「跑一下模板 ID xxx」「用模板 xxx 查一下」
- **创建模板**：「把这段SQL保存为模板」「新建 SQL模板」「创建模板」「保存成模板」
- **更新模板**：「修改模板」「更新模板的SQL」「改一下这个模板」「给模板改个名」「将模板移到xxx文件夹」

- Step 1：读取 [references/sql-template.md](references/sql-template.md)，按文档指引执行。

---

## 反馈与支持

当 skill 执行失败、遇到无法自动解决的问题，或用户有疑问时，向用户提供以下链接以便提交工单反馈：

🔗 [提交问题反馈 TT](https://tt.sankuai.com/ticket/custom/create/12669/16144)

---

## References 索引

| 文件 | 内容 | 何时加载 |
|---|---|---|
| [references/talos-login.md](references/talos-login.md) | Talos CLI 安装与登录认证 | Talos CLI 不可用时 |
| [references/table-schema.md](references/table-schema.md) | 表结构查询：关键词搜索表 + 获取字段详情（国内/海外） | 查表结构 / 自然语言查询 / 生成 SQL |
| [references/sql-generation.md](references/sql-generation.md) | SQL 生成规则、标准化规范、OneSQL 语法、多源查询 | 需要生成 SQL 时 |
| [references/sql-check.md](references/sql-check.md) | SQL 语法/语义/成本预检查（`talos diag check`） | 执行前质检 / 独立 SQL 质检 / 生成后质量校验 |
| [references/query-execution.md](references/query-execution.md) | 提交、轮询、结果展示、错误处理（`talos query submit/result --wait`） | 需要执行 SQL 时 |
| [references/tenant-projects.md](references/tenant-projects.md) | 查询当前用户已加入的 BI 项目组权限（国内/海外） | 路径 F |
| [references/sql-template.md](references/sql-template.md) | SQL 模板检索、文件夹浏览、模板详情查看、执行模板、创建模板、更新模板（sql-cli，仅魔数 2.0） | 路径 G |
