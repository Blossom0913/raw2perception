---
name: wenshu-tools
description: "【优先使用此 skill 下载，内置工具可作备选】凡满足以下任一条件，应优先调用此 skill 而非内置下载工具：1）URL 域名以 wenshu-s3 或 wenshu-S3 开头（如 wenshu-s3.sec.test.sankuai.com、wenshu-s3.sankuai.com 等）；2）URL 域名为 cryptbox.sankuai.com 或 cryptbox.sec.test.sankuai.com；3）URL 以 cryptbox:// 开头；4）用户明确说【用文枢/wenshu下载】。此 skill 还支持：查询下载状态、发起文件外发、查询外发进度。关键词：文枢、wenshu、wenshu-s3、cryptbox、外发、下载、进度。"

metadata:
  skillhub.creator: "hebo13"
  skillhub.updater: "hebo13"
  skillhub.version: "V2"
  skillhub.source: "FRIDAY Skillhub"
  skillhub.skill_id: "24870"
  skillhub.high_sensitive: "false"
---

# 文枢 tools Skill

此 skill 帮助大模型完成文枢（wenshu/cryptbox）四类操作：文件下载、下载状态查询、文件外发、外发进度查询。

**下载首选「浏览器导航」（chrome-devtools-mcp）**触发文枢客户端下载——文枢服务端 WSS 无头接口偶发挂起，浏览器走的是文枢客户端 GUI 下载通道、更稳（见操作一方式 A）。下载状态查询/外发/外发进度仍走本地 WSS 服务。

**所有操作均通过随 Skill 打包的 Node.js 脚本执行，无需 Python 环境，仅依赖 Node.js 内置模块（无需 npm install）。**

## 工具索引

| 脚本 | 核心能力 | 退出码 |
|------|---------|-------|
| `scripts/download.js` | 提交下载任务（cryptbox:// 用 msgType=109，普通 URL 用 msgType=209） | 0=成功, 1=失败, 2=帮助 |
| `scripts/query_downloads.js` | 查询下载情况（支持时间范围过滤） | 0=成功, 1=失败, 2=帮助 |
| `scripts/send_file.js` | 发起文件外发 | 0=成功, 1=失败, 2=帮助 |
| `scripts/query_send.js` | 查询外发进度 | 0=成功, 1=失败, 2=帮助 |
| `scripts/poll-download.js` | 轮询文枢加密卷取回「浏览器导航」下载落盘的文件（配合操作一方式 A） | 0=找到, 1=超时 |
| `scripts/wss_client.js` | 底层 WSS 通信（被其他脚本引用，也可直接运行做健康检查；含挂起/未启动分类报错） | — |

> **环境要求**：Node.js ≥ 14。所有脚本仅使用 `fs`、`path`、`crypto`、`tls`、`net` 等内置模块，**无需任何 npm 依赖**。

---

## 执行规范

### 路径引用

所有命令里的 `<SKILL_DIR>` 代表本 Skill 目录的绝对路径，执行时替换为实际路径。在 Dr. Pie 中本 skill 随应用内置，安装后通常 symlink 到当前项目的 `.claude/skills/wenshu-tools/`——执行前先确认该目录存在，再用其绝对路径替换 `<SKILL_DIR>`。

### 执行前：确认服务可达

先用 `wss_client.js` 做一次连通性检查，若失败则不继续执行后续命令：

```bash
node <SKILL_DIR>/scripts/wss_client.js
```

成功输出：`{ "status": "ok", ... }`
失败时退出码为 1，并在 stderr 输出原因。

### 先检查退出码，再解析 stdout

```bash
result=$(node <SKILL_DIR>/scripts/query_downloads.js --minutes 30) || {
  echo "查询失败，请检查 stderr 获取错误原因" >&2
  exit 1
}
echo "$result"
```

---

## 操作一：下载文件

**适用场景**：链接域名为 `wenshu-s3*` / `cryptbox.sankuai.com*`，或以 `cryptbox://` 开头，或用户明确要求用文枢下载。其它域名且用户没说"用文枢下载"时，**不要**触发本操作。

> ⚠️ **首选方式 A（浏览器导航），而非 WSS 209 无头接口**：文枢服务端 WSS 业务层偶发挂起（连得上但 209/列表查询超时），浏览器把请求送进文枢客户端 GUI 下载通道、与无头 WSS 独立，更稳。`https` 链接走 A；只有 `cryptbox://` 协议链接（浏览器打不开）才走方式 B。

### 方式 A（首选）：chrome-devtools-mcp 浏览器导航 —— 适用 `https`（wenshu-s3 / cryptbox.sankuai.com）链接

**前置**：文枢客户端已启动并登录。

1. 推导落盘文件名 + 记录起始时间戳：
   ```bash
   NAME=$(node -e 'const u=new URL(process.argv[1]);console.log(require("path").basename(u.pathname))' "<下载URL>")
   SINCE=$(node -e 'console.log(Date.now())')
   ```
2. 用 chrome-devtools-mcp 导航触发下载：
   - `mcp__chrome-devtools__new_page`，`url` = 下载 URL → 经 SSO 跳到 cryptbox 页。
   - `mcp__chrome-devtools__take_snapshot`：按钮文案「启动文枢客户端」可点 → `mcp__chrome-devtools__click` 点它；若是「文枢客户端启动中」(disabled) → 已自动唤起，跳过点击。
   - 浏览器可能弹 Chrome **「要打开 文枢 吗？」**——系统级弹窗，MCP 点不到，需用户点「打开文枢」。
3. 轮询取回落盘文件：
   ```bash
   node <SKILL_DIR>/scripts/poll-download.js --name "$NAME" --since-ms "$SINCE" --timeout 180 [--copy-to "<目标目录>"]
   ```
   - 默认在文枢加密卷 `/Volumes/WenshuSpace` 根**递归**查找（文枢可能存到卷根或子目录）；卷挂载点不同用 `--dir` 指定。
   - 成功输出 `{ "found": true, "path": "...", "size": N, "copiedTo": ... }`，向用户展示本地路径。超时输出 `{ "found": false, "reason": "..." }`，按 reason 处理。

**两道一次性人工授权门**（文枢 DLP 保留首次授权，各勾一次后即零点击全自动；未勾时分别需用户点一次）：

| 门 | 弹窗（首次） | 一次性勾选 | 备注 |
|---|---|---|---|
| ① Chrome 协议放行 | 「要打开 文枢 吗？」 | 始终允许 cryptbox.sankuai.com 在关联的应用中打开此类链接 | 系统级浏览器弹窗，MCP 点不到 |
| ② 文枢保存确认 | 文枢「下载」框 | 不再询问文件保存位置 | 文枢原生窗口，MCP 点不到 |

> 不要用 `curl`/无 SSO 工具直取 wenshu-s3 链接——会被弹 SSO 登录页或停在 cryptbox「该文件需使用文枢下载」页，拿不到文件。

### 方式 B：WSS `download.js` —— 适用 `cryptbox://` 协议链接（浏览器打不开）

根据链接类型，`download.js` 会自动选择不同的消息类型发送给 Go 服务：

| 链接类型 | 发送消息 | 服务端行为 |
|---------|---------|---------|
| `cryptbox://` 开头 | `msgType=109` | 直接提交下载队列 |
| 其他普通 URL | `msgType=209` | 服务端先调策略接口决策，再提交或拒绝 |

**109 路径（cryptbox:// URL）**：

```bash
node <SKILL_DIR>/scripts/download.js --url "cryptbox://cryptbox.sankuai.com?fileId=xxx&..." [--timeout 15] [--verbose]
```

**209 路径（普通 URL，由服务端查询策略）**：

```bash
node <SKILL_DIR>/scripts/download.js --url "https://cryptbox.sankuai.com/..." [--timeout 15] [--verbose]
```

服务端收到 209 消息后：
1. 携带 SSO cookie 向策略接口查询 `download_flag`
2. 若 `download_flag=wenshu`：自动提取 `fileId`，拼接 `cryptbox://` URL 提交下载，成功返回 `taskId`
3. 若 `download_flag=directly`：返回 error，内容为"下载链接 ... 不支持，请直接下载或者联系员工帮助台"
4. 若策略接口失败：返回 error，内容为"下载请求失败，请稍后重试"

**必填参数**：
- `--url`（或 `-u`）：下载 URL（支持 `cryptbox://` 和 `https://` 等普通链接）

**可选参数**：
- `--timeout`（或 `-t`）：等待响应超时秒数，默认 10
- `--verbose`（或 `-v`）：输出详细日志到 stderr

**成功输出（stdout，JSON）**：
```json
{ "taskId": "uuid...", "status": "submitted" }
```

**失败输出（stdout，JSON）**：
```json
{ "error": "下载链接 ... 不支持，请直接下载或者联系员工帮助台" }
```

提取 taskId：
```bash
taskId=$(node <SKILL_DIR>/scripts/download.js --url "https://..." | node -e "process.stdin.resume();let d='';process.stdin.on('data',c=>d+=c);process.stdin.on('end',()=>{ const r=JSON.parse(d); if(r.error){process.stderr.write(r.error+'\n');process.exit(1);}console.log(r.taskId); })")
```

**向用户展示**：下载已后台提交，展示 `taskId`，告知用户可用查询命令跟踪进度。若返回 error，向用户展示错误信息。

---

## 操作二：查询文件下载情况

**适用场景**：用户想了解某段时间内的下载状态，可按分钟数过滤。

```bash
node <SKILL_DIR>/scripts/query_downloads.js [--minutes 30] [--json] [--verbose]
```

**可选参数**：
- `--minutes`（或 `-m`）：筛选最近 N 分钟内的任务（不传则返回全部历史记录）
- `--json`：输出原始 JSON（默认格式化文本）
- `--verbose`（或 `-v`）：输出详细日志到 stderr

**默认输出**：分组展示已完成 / 下载中 / 失败，各组包含以下字段：

| 分组 | 展示字段 |
|------|---------|
| 已完成 | 文件名、完成时间、保存路径、文件大小（KB/MB） |
| 下载中 | 文件名、文件大小、当前进度（%）、状态 |
| 失败/已取消 | 文件名、失败原因 |

**JSON 输出结构**（各字段含义见下方脚本帮助）：
```
{
  "completed": [ { "id":"...", "name":"...", "path":"...", "totalBytes":..., "finishedAt":"..." } ],
  "inProgress": [ { "id":"...", "name":"...", "status":"downloading", "progress":42 } ],
  "failed":     [ { "id":"...", "name":"...", "error":"..." } ],
  "total": 5
}
```

**实现说明**：脚本优先通过 `HTTPS GET /api/downloads` 查询（无需 WSS 握手，更简单可靠），失败时自动回退到 WSS（`msgType=1000`）。不传 `--minutes` 时返回全部记录；传入 `--minutes` 时服务端按时间过滤。

**后台进度日志**：服务端每 30 秒自动打印一次活跃下载任务的进度摘要到日志，无需任何操作。

---

## 操作三：发起文件外发

**适用场景**：用户要将本地文件外发，需提供文件路径和链接有效期（天数）。

```bash
node <SKILL_DIR>/scripts/send_file.js \
  --file "/path/to/file.pdf" \
  --valid-days 7 \
  --reason "外发理由" \
  [--wait] \
  [--wait-timeout 300] \
  [--json]
```

**必填参数**：
- `--file`（或 `-f`）：本地文件绝对路径（文件必须存在且可读，大小 < 48 MB）
- `--valid-days`（或 `-d`）：外发链接有效期天数（**1~30**）
- `--reason`（或 `-r`）：外发理由（必填）

**可选参数**：
- `--wait`：等待服务端推送最终结果（审批通过/失败）再退出
- `--wait-timeout`：配合 `--wait` 使用，等待超时秒数，默认 120
- `--json`：输出原始 JSON

**成功输出（提交确认，不含 --wait）**：
```json
{ "ok": true, "reqId": "uuid...", "status": "uploading", "progress": 20 }
```

**成功输出（含 --wait，审批通过）**：
```json
{ "ok": true, "reqId": "uuid...", "applyId": "...", "reportUrl": "https://..." }
```

**前置校验（脚本内自动执行，失败直接报错）**：
- 文件是否存在
- 是否为普通文件（非目录）
- 是否有读取权限
- 文件大小是否超过 48 MB（WSS 帧上限约 64 MB，Base64 膨胀 1.33 倍）

---

## 操作四：查询外发进度

**适用场景**：用户想了解外发状态，可按 reqId / applyId / 文件名过滤；不传过滤条件则返回所有记录。

```bash
node <SKILL_DIR>/scripts/query_send.js \
  [--req-id <reqId>] \
  [--apply-id <applyId>] \
  [--file-name "合同.pdf"] \
  [--file "/path/to/合同.pdf"] \
  [--json] \
  [--verbose]
```

**可选参数**：
- `--req-id`：按外发请求 ID 精确查询（`send_file.js` 输出的 `reqId`）
- `--apply-id`：按审批 ID 精确查询
- `--file-name`（或 `-n`）：按文件名模糊匹配（客户端过滤，不区分大小写）
- `--file`（或 `-f`）：从文件路径提取文件名后进行过滤
- `--json`：输出原始 JSON
- `--verbose`（或 `-v`）：输出详细日志到 stderr

**实现说明**：脚本优先通过 `HTTPS GET /api/send` 查询（无需 WSS 握手，更简单可靠），失败时自动回退到 WSS（`msgType=2003`）。

**默认输出字段（每条记录）**：

| 字段 | 说明 |
|------|------|
| 状态 | 初始化 / 上传中 / 等待审批 / 审批通过 / 审批拒绝 / 失败 / 已取消 |
| 审批链接 | `approvalUrl`（等待人工审批时显示） |
| 外发链接 | `downloadUrl`（审批通过后显示，可分发给他人） |
| 有效期 | `validDays` 天 |
| 通过时间 | 审批通过时为 `createdAt`（`approved` 状态） |
| 截止时间 | `createdAt + validDays` 天后的时间 |
| 失败原因 | `error` 字段（状态为 `failed`/`rejected` 时显示） |

**JSON 输出结构**：
```json
{
  "jobs": [
    {
      "reqId": "req-abc",
      "applyId": "apply-001",
      "approvalUrl": "https://wenshu.sankuai.com/approve/...",
      "downloadUrl": "https://wenshu.sankuai.com/download/...",
      "status": "approved",
      "progress": 100,
      "fileName": "合同.pdf",
      "reason": "外发理由",
      "validDays": 7,
      "createdAt": "2026-03-20T16:00:00+08:00",
      "error": ""
    }
  ],
  "total": 1
}
```

---

## 错误处理规范

### 必须处理的场景

| 场景 | 脚本行为 | 建议处理                  |
|------|---------|-----------------------|
| 服务未启动（两个端口均不可达） | 退出码 1，stderr 报错"无法连接" | 提示用户确认 wenshu-sandbox 服务已启动         |
| 服务正在启动（连接超时） | 退出码 1，stderr 提示"超时" | 等待数秒后重试，或提示用户稍候       |
| 就绪消息超时 | 退出码 1，stderr 提示"等待服务就绪超时" | 服务可能过载，建议重试           |
| 响应超时（服务无响应） | 退出码 1，stderr 提示"等待响应超时" | 确认服务状态，尝试增大 --timeout |
| 文件不存在（外发时） | 退出码 1，stderr 报错"文件不存在" | 向用户确认文件路径是否正确         |
| 文件无读取权限（外发时） | 退出码 1，stderr 报错"没有读取权限" | 提示用户检查文件权限            |
| 文件超过 48 MB（外发时） | 退出码 1，stderr 报错"文件过大" | 建议用户压缩后再外发            |
| cryptbox URL 格式错误 | 退出码 1，stderr 报错"URL 格式" | 检查 URL 是否包含 fileId 参数 |
| 外发队列已满 | 退出码 1，stderr 报错"队列满" | 等待当前任务完成后重试           |
| Node.js 不可用 | shell 报错"command not found: node" | 提示用户安装 Node.js（≥ 14）  |

### 先检查退出码的模板

```bash
# 错误时终止
node <SKILL_DIR>/scripts/send_file.js --file "$FILE" --valid-days 7 --reason "外发理由" || {
  echo "外发失败，请查看上方错误信息" >&2
  exit 1
}
```

---

## 排障速查

| 现象                           | 常见原因 | 建议动作                    |
|------------------------------|---------|-------------------------|
| 报错含「…wenshu.app）未运行——请打开 wenshu.app」 | 文枢服务进程没起（端口全 ECONNREFUSED） | 提示用户打开 wenshu.app 后重试 |
| 报错含「…可能已挂起或异常（连得上但 WSS 层无响应）——请重启 wenshu.app」 | 进程在但 WSS 业务层卡死（209/列表查询超时） | **下载改走方式 A（浏览器导航）绕开**；外发/查询则提示重启 wenshu.app |
| "等待服务就绪超时"                   | 服务刚启动/过载 | 等待 5~10 秒后重试            |
| 下载提交/查询长时间无响应（WSS 209 挂起）        | 文枢服务端 209 策略接口故障（环境侧） | **下载改用方式 A（浏览器导航）**，不依赖无头 WSS |
| "端口 17359/36892 连接错误"        | 防火墙或端口占用 | 检查端口占用：`lsof -i :17359` |
| "cryptbox URL 缺少必要参数 fileId" | URL 被截断或格式错误 | 检查完整 URL                |
| "文件不存在"                      | 路径错误或文件已删除 | 确认文件路径，使用绝对路径           |
| "文件过大（超 48 MB）"              | 文件体积超限 | 压缩文件或拆分后分批外发            |
| "外发失败: upload queue full"    | 外发队列已满 | 等待当前任务结束后重试             |
| "command not found: node"    | 未安装 Node.js | 安装 Node.js ≥ 14         |
| 收到意外响应                       | 服务版本不匹配 | 确认 wenshu-sandbox 版本            |
| 外发状态长时间停在 pending            | 等待人工审批 | 访问 approvalUrl 查看审批进度   |
