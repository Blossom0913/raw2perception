---
name: skill-manager
description: "通过 mtskills CLI 搜索、安装、更新、卸载 Friday 广场的 Skill。当用户提到搜索 skill、安装 skill、找 skill、有没有 XX 的 skill、skill 广场、技能广场、skill 市场、卸载 skill、删除 skill、更新 skill、skill 列表、查看已装 skill、拉取更新、mtskills 时使用。"
version: 1.0.0
tag: [skill, friday, 技能广场, 安装, 搜索, 卸载, 更新, mtskills]
---

# Skill Manager

帮用户从美团 Friday Skills 广场搜索、安装、更新、卸载 skill。用户只需描述需求，你来完成全部操作。

仅在用户主动要求时触发（搜索/安装/更新/卸载/查看 skill），不做主动发现。

## ⚠️ 前置检查（本次对话首次调用时执行一次）

### 工具检查

1. 执行 `which mtskills` 检查是否可用。
2. 若不存在，告知用户需要安装一个美团官方辅助工具，用于从 Friday 平台下载 skills，这是一次性安装，安装后无需再操作。等用户确认后执行：
   ```bash
   NPM_CONFIG_CACHE=/tmp/npm-cache-tmp npm i -g @mtfe/mtskills --registry=http://r.npm.sankuai.com
   ```
   用户拒绝则告知 skill 搜索和安装功能暂时不可用，建议用户自行安装后重试。
3. 安装后再次 `which mtskills` 验证。若仍失败，告知用户安装未成功并说明原因，询问是否需要协助排查。
4. 检查通过后，本次对话后续调用不再重复检查。

### 升级冲突检查

检查当前项目的 `.bigpie/skill-conflicts.json` 是否存在且包含冲突记录。若有，说明 App 升级后新增的系统内置 skill 与用户已安装的同名 skill 冲突。主动告知用户：

> "检测到你安装的 skill「`<name>`」与系统新增的内置 skill 重名，当前生效的是你安装的版本，系统内置版本未启用。我可以帮你把已安装的版本重命名为「`<name>-custom`」（或你指定的名字），这样两个 skill 都能使用。是否需要处理？"

用户确认新名字后：
1. 重命名目录：`mv .claude/skills/<name> .claude/skills/<新名字>`
2. 修改 `.claude/skills/<新名字>/SKILL.md` 中 frontmatter 的 `name:` 字段为新名字
3. 告知用户："已重命名为「`<新名字>`」，系统内置的「`<name>`」会在下次打开项目时自动恢复。"

注意：无需手动修改 `.bigpie/skill-conflicts.json`，App 会在下次打开项目时自动检测到冲突已解决并清除记录。

### SSO 认证

- `mtskills` 使用美团 SSO 认证，token 缓存在 `~/.mtskills_sso_config/`，有效期 14 天。
- 大多数情况下认证自动完成，用户无感知。
- 若输出中出现 SSO 授权/认证相关提示，告知用户："需要在大象 App 确认一下授权，请在手机上点击确认后告诉我。"等待用户回复后重试。
- ⚠️ 若连续两次重试仍失败，停止操作并建议用户排查 SSO 状态或联系管理员。
- 认证完成后 14 天内无需再次授权。

## 核心流程

### 搜索

用户说"找/搜索/有没有 XX 的 skill"时：

1. 从用户描述中提取核心关键词（"需要 sql 相关的 skill" → 关键词 `sql`）。
2. 执行 `mtskills search "<关键词>"`（纯文本格式，不加 `--json`，避免 SSO 信息混入）。
3. 从结果中筛选最相关的 3-5 个，按以下格式展示：

```
找到以下相关 skill：

1. **citadel**（学城文档）✅ 官方认证
   > 提供读取文档信息和内容、获取模板内容、读取文档目录...

2. **citadel-database**（学城多维表格）✅ 官方认证
   > 支持多维表格文档创建删除、数据表创建删除恢复重命名排序...

3. **mt-data-tools**（数据工具包）
   > 数据查询与分析工具集...

回复数字即可安装，或换个关键词重新搜索。
```

4. 用户回复数字后直接安装对应 skill，无需再次确认。
5. 若搜索无结果，回复："未找到与「XX」相关的 skill。你可以换个关键词试试，或者如果你有 skill 文件（压缩包、文件夹、Git 仓库地址），直接发给我，我来帮你安装。"

### 安装

用户说"安装 XX"时：

| 用户输入 | 处理方式 |
|---------|---------|
| 明确名称（如"安装 citadel"） | 先搜索确认存在，精确匹配则直接安装 |
| 模糊描述（如"装个文档相关的"） | 走搜索流程，展示候选列表让用户选择 |
| Friday URL（如 `friday.sankuai.com/...?id=1420`） | 提取 `id=` 参数值，按 ID 安装 |
| Git 仓库地址 | 执行 `mtskills i <git-url> --skill <name> -y` |

命令速查：

| 方式 | 命令 | 说明 |
|------|------|------|
| 按名称（推荐） | `mtskills i <name> -y` | |
| 按数字 ID | `mtskills i mt --id <数字ID> -y` | `mt` 为 Friday 平台固定命名空间前缀，必须填写 |
| 指定版本 | `mtskills i <name>@<版本> -y` | |
| 从 Git 仓库 | `mtskills i <git-url> --skill <name> -y` | |

⚠️ **安装前冲突检查**：确定要安装的 skill 名称后、执行 `mtskills i` 前，检查该名称是否与系统内置 skill 冲突（判断方法见「系统内置 skill 判断」）。若 `.claude/skills/<name>` 已是 symlink（系统内置），告知用户：

> "你要安装的「`<name>`」与系统内置 skill 同名，直接安装会覆盖系统版本。我建议安装为「`<name>-custom`」（或你喜欢的名字），这样两个 skill 都能使用。你想用什么名字？"

用户确认新名字后：
1. 正常执行 `mtskills i <原名> -y` 安装
2. 重命名目录：`mv .claude/skills/<原名> .claude/skills/<新名字>`
3. 修改 `.claude/skills/<新名字>/SKILL.md` 中 frontmatter 的 `name:` 字段为新名字
4. 告知用户已安装为新名字，系统内置版本会在下次打开项目时自动恢复

安装完成后：
1. 执行 `mtskills list`，确认 `<name>` 出现在列表中后再告知用户安装成功。若列表中未出现，报告安装可能失败。
2. 告知用户："已安装 **<name>**（<alias>），新 skill 将在你发送下一条消息时自动生效。"

### 更新

| 用户意图 | 命令 | 说明 |
|---------|------|------|
| 更新指定 skill | `mtskills pull <name>` | |
| 更新全部 | `mtskills pull --all` | 仅更新当前项目 `.claude/skills/` 中已安装的 skill |

⚠️ **更新前必须检查目标是否为系统内置 skill**（判断方法见下方「系统内置 skill 判断」）。⛔ 禁止对系统内置 skill 执行 `mtskills pull`——若 pull 将 symlink 替换为真实目录，会触发系统保护机制导致项目 skill 初始化永久失败。

**`mtskills pull --all` 安全执行步骤**：
1. 先执行 `ls -la .claude/skills/` 列出所有条目
2. 筛选出以 `l` 开头的条目（symlink，即系统内置 skill），记录这些名称
3. 改为逐一执行 `mtskills pull <name>`，只 pull 非 symlink 的 skill，跳过系统内置

完成后告知更新结果。

### 卸载

1. ⛔ **系统内置 skill 禁止卸载**（判断方法见下方「系统内置 skill 判断」）。若用户要求卸载系统 skill，告知："这是系统内置 skill，无法卸载。"
2. 仅允许卸载用户自行安装的 skill（真实目录，非 symlink）。
3. 执行 `mtskills list` 确认该 skill 已安装且非系统内置。
4. 执行 `mtskills remove <name>`。
5. 告知用户卸载完成。

### 系统内置 skill 判断

在项目根目录下执行以下命令检查是否为 symlink（注意：必须先确认 CWD 在项目根目录，即 `.claude/` 目录的父目录）：

```bash
ls -ld .claude/skills/<name>
```

- **输出以 `l` 开头**（如 `lrwxr-xr-x ... <name> -> /Applications/...`）→ **系统内置 skill**，由 App 通过 symlink 自动管理，⛔ 禁止卸载或 pull。
- **输出以 `d` 开头**（如 `drwxr-xr-x ... <name>`）→ **用户安装的 skill**，可正常卸载和更新。
- **No such file or directory** → skill 不存在（注意区分：若 CWD 不在项目根，也会出现此输出，请先确认路径正确）。

### 查看已安装

执行 `mtskills list` 并展示结果。

## 用户提供 skill 文件

当 Friday 上找不到、或用户直接提供了 skill 文件时（此场景是硬性约束"所有操作仅通过 mtskills CLI"的例外，因为 mtskills 不支持本地文件安装）：

⚠️ **写入前必须先检查目标路径是否已被系统内置 skill 占用**（判断方法见「系统内置 skill 判断」）。若 `.claude/skills/<name>` 已是 symlink（系统内置），告知用户该名称与系统内置 skill 重名，建议使用「`<name>-custom`」或用户指定的名字，确认后以新名字写入。

| 用户提供 | 处理方式 |
|---------|---------|
| 压缩包（zip/tar.gz） | 解压到 `.claude/skills/<name>/` |
| 文件夹 | 移动到 `.claude/skills/<name>/` |
| Git 仓库地址 | `mtskills i <git-url> --skill <name> -y`（此路径仍走 mtskills） |

安装后检查 `.claude/skills/<name>/SKILL.md` 是否存在。若缺失，提醒用户该 skill 可能不完整，需要补充 SKILL.md 文件才能被系统识别。

## 错误处理

| 错误场景 | 处理方式 |
|---------|---------|
| mtskills 安装失败 | 报告具体错误，询问用户是否需要协助排查环境 |
| SSO 认证过期 | 告知用户在大象 App 确认授权，等待回复后重试（最多两次） |
| SSO 连续两次失败 | 停止操作，建议用户排查 SSO 状态或联系管理员 |
| 搜索无结果 | 建议换关键词，或提供 skill 文件由你来安装 |
| 安装命令失败 | 报告执行的命令和错误信息，不切换到其他安装方式 |
| 网络不通 | 告知用户检查网络连接（如 VPN），skill 管理功能暂不可用 |

## ⛔ 标识符规则

防止安装错误的 skill，以下规则必须严格遵守：

- 安装时只使用搜索结果中的 `name` 或 `id` 字段。⛔ 禁止使用 `alias`、`description` 等其他字段。
- 安装用的 `name` 和 `id` 必须来自同一条搜索结果。⛔ 禁止从不同结果中混用。
- 如果上次搜索已隔数轮对话，必须重新搜索获取最新结果。⛔ 禁止复用旧数据。
- 多个候选无法确定时，展示列表让用户选择。⛔ 禁止自行猜测。

## ⛔ 硬性约束

- 通过 Friday 广场安装 skill 时，所有操作仅通过 `mtskills` CLI 执行。⛔ 禁止使用 curl、API、浏览器等替代方式。（例外：用户提供本地压缩包/文件夹时，因 mtskills 不支持本地文件安装，可直接操作文件系统。）
- 安装 skill 时只安装到当前项目的 `.claude/skills/` 目录。⛔ 禁止使用 `mtskills i <name> -g` 或 `mtskills i <name> -u` 将 skill 安装到全局或通用目录。（前置检查中用 `npm i -g` 安装 mtskills CLI 工具本身不受此限制。）
- ⛔ 禁止使用 pipe、redirect 或 command substitution 包装 mtskills 命令。
- ⛔ 禁止执行 `mtskills sync`。
- ⚠️ 安装前必须先搜索确认 skill 存在，禁止凭记忆或猜测直接安装。
- `mtskills` 命令失败时报告错误原因并停止，不切换到其他安装方式。
