---
name: hope-job-submit
description: |
  提交 / 重提 / 停止 / kill hope 训练任务（提交hope任务、提交训练任务、跑实验、hope run、hope stop、把训练跑起来）——
  这是把 GPU 训练任务提交到美团 hope ML 平台的首选 skill；干净提交也走这里，不要自己手拼 hope run。
  Submit / re-submit / stop / kill GPU training jobs on Meituan's hope ML platform (hope CLI). THIS is the canonical
  way to launch a hope job — use it for a plain "提交一个训练任务" too, NOT only for error recovery.
  PRIMARY trigger: the user wants to submit (or re-submit) a hope training job, or stop/kill a running one.
  ALSO handles: 提交 P0 / 高优 / 抢占任务、设优先级、走资源计划/实验计划（编排队列 P0/P1/P2，
  -Dmlp.sche.priority / -Dhope.resource.experiment），改运行中任务优先级（hope chpr）；
  以及 hope CLI blocks on "HOPE登录认证" / Daxiang confirmation, keeps re-prompting login, or the token
  file is corrupted by PID injection. Covers the happy-path submit flow (pre-flight → team conventions →
  strip-pids + token check → submit + arm 30-min monitor → report), priority/编排队列 submit, token auth,
  corruption fix, and stop/run syntax.
  Includes a bundled, runnable template SET (train.hope + train.sh + json_parser.py + ds_config) under assets/ for
  when no existing .hope file can be discovered — so a user with NOTHING on disk can still submit a training job.
author: Claude Code
version: 2.8.0
date: 2026-06-25
---

# Hope Job Submit/Kill (Meituan ML Platform)

## Mandatory audited mutation lifecycle

For a new submit/re-submit or any training code/config/hyperparameter change, complete this lifecycle before declaring success:

1. **方案** — state 目标 / 改动 / baseline / 评估指标 / 风险 / 回滚策略.
2. **方案审核** — use Friday GLM review when available; otherwise an `Agent` reviewer using the same rubric. Rework on rejection.
3. **最小修改** — implement only the reviewed plan.
4. **Diff 审核** — provide the relevant diff/snippets and verify plan consistency and unintended changes.
5. **评测** — collect the committed metric and compare it with the baseline; `SUCCEEDED` alone is not evidence.
6. **结果审核** — review the result table and the accept/iterate decision; record plan and verdicts in `runs/<run_id>/AUDIT_LOG.md`.

Read-only status/log diagnostics skip this lifecycle. An emergency stop may stop first, then must write a short post-mortem. Never shorten or fabricate an audit merely because the submit looks routine.

## Quick Reference — Happy Path

> **Follow these 5 steps IN ORDER. Do NOT skip any step.**

| Step | Action | Gate |
|------|--------|------|
| **1. Pre-flight** | Verify env vars + SSH connectivity | `$BIGPIE_REMOTE_HOST` is set, SSH returns exit 0 |
| **2. Discover conventions** | Find existing `.hope` file for queue/docker/conda; none found → bundled template SET (assets/) | `.hope` found, OR template's 【必填】 fields all confirmed |
| **3. Strip pids + check token** | strip-pids helper, THEN `hope ls 2>&1 \| head -5` | Output has NO `Token expired` / `login` / `EOFError` |
| **4. Submit + arm monitor** | `hope run *.hope` → capture appId → write wakeup file | `appId` captured AND wakeup file written |
| **5. Report** | Tell user appId, app_url, monitor armed | Done |

If any gate FAILs, see the **Troubleshooting** section at the bottom.
要 **P0 / 高优 / 抢占 / 资源计划** 提交（非默认）→ 见 [任务优先级与编排队列](#任务优先级与编排队列p0p1p2-提交)。

---

## SSH Helper Pattern

**Use `/remote-ssh` for the platform-specific connection pattern before running SSH commands in this skill.** The snippets below are the macOS/Linux shell form. On Windows PowerShell, do not copy these `drpie-ssh ...${BIGPIE_REMOTE_PORT:+ ...}` snippets; use the direct `plink.exe` pattern from `/remote-ssh` instead.

```bash
# Non-interactive (default for most commands):
drpie-ssh -o StrictHostKeyChecking=no${BIGPIE_REMOTE_PORT:+ -p $BIGPIE_REMOTE_PORT} \
  "$BIGPIE_REMOTE_USER@$BIGPIE_REMOTE_HOST" \
  "bash -l -c '<COMMAND>'"

# Interactive (ONLY for hope login — requires TTY):
drpie-ssh -t -o StrictHostKeyChecking=no${BIGPIE_REMOTE_PORT:+ -p $BIGPIE_REMOTE_PORT} \
  "$BIGPIE_REMOTE_USER@$BIGPIE_REMOTE_HOST" \
  "bash -l -c 'hope login <MISID>'"
```

Key rules:
- macOS/Linux: use the `drpie-ssh` pattern below.
- Windows PowerShell: use bundled `plink.exe -ssh -batch ...`; include `-hostkey SHA256:...` when available or extract it from plink stderr as described in `/remote-ssh`.
- Always `bash -l -c` (login shell — hope binary only in login PATH)
- Always `drpie-ssh` (it reads the Dr. Pie auth mode and password environment safely)
- Never use `sshpass -p 'PASSWORD'` (hardcoded passwords)
- `-t` flag ONLY for `hope login` (needs pseudo-TTY for Daxiang prompt)

### strip-pids helper (run BEFORE every `hope ls` / `hope run`)

> **⚠️ This is the #1 fix for the multi-session "token keeps re-authenticating" bug.** See the [Multi-Session Concurrency](#multi-session-concurrency) section for why. Stripping `pids` is idempotent, cheap (~50ms), and SAFE to run anytime — it never touches the actual token or `expire_time`. **Always strip pids immediately before any hope CLI command, not just after submit.**

```bash
drpie-ssh -o StrictHostKeyChecking=no${BIGPIE_REMOTE_PORT:+ -p $BIGPIE_REMOTE_PORT} \
  "$BIGPIE_REMOTE_USER@$BIGPIE_REMOTE_HOST" \
  "python3 - /workdir/$BIGPIE_REMOTE_USER/.hope/.token <<'PY'
import json, sys
p = sys.argv[1]
try:
    d = json.load(open(p))
except Exception:
    sys.exit(0)  # no token file yet → nothing to strip
changed = False
# Remove pids from every user entry; also drop any corrupted non-dict top-level keys
for k in list(d.keys()):
    if not isinstance(d[k], dict):
        del d[k]; changed = True
    elif 'pids' in d[k]:
        d[k].pop('pids', None); changed = True
if changed:
    json.dump(d, open(p, 'w'), indent=4)
PY"
```

---

## Step 1: Pre-flight Check

**Verify that the required env vars exist and SSH works.** Run these two checks; if either fails, STOP and tell the user.

```bash
# Check env vars (all 3 must be non-empty)
echo "HOST=$BIGPIE_REMOTE_HOST USER=$BIGPIE_REMOTE_USER SSHPASS=${SSHPASS:+SET}"
```

Expected: all three are non-empty. If any is empty → STOP: "远程服务器未配置，请在侧边栏添加一台远程服务器并选为活跃服务器。"

```bash
# SSH connectivity test
drpie-ssh -o StrictHostKeyChecking=no${BIGPIE_REMOTE_PORT:+ -p $BIGPIE_REMOTE_PORT} \
  "$BIGPIE_REMOTE_USER@$BIGPIE_REMOTE_HOST" "echo OK"
```

On Windows PowerShell, run the same connectivity test via `/remote-ssh`'s `plink.exe` pattern.

Expected: prints `OK`, exit 0. If fails → STOP: "SSH 连接失败，请检查服务器地址、用户名和密码。"

✅ **Gate**: both checks pass → proceed to Step 2.

---

## Step 2: Discover Team Conventions

Queue names, docker images, and conda paths differ between teams. **Do NOT invent them.**

```bash
# Find existing .hope files
drpie-ssh -o StrictHostKeyChecking=no${BIGPIE_REMOTE_PORT:+ -p $BIGPIE_REMOTE_PORT} \
  "$BIGPIE_REMOTE_USER@$BIGPIE_REMOTE_HOST" \
  "find <PROJECT_ROOT> -maxdepth 5 -name '*.hope' -type f 2>/dev/null | head -20"
```

If found → READ the freshest one and copy `[resource] queue`, `[docker]`, `[conda]` sections verbatim.

If NOT found — including the case where there is NO project path to search at all — fall back to the **bundled template set** under this skill's `assets/` directory. Do NOT hand-write a `.hope` from memory; copy the real template files and fill only the tagged fields.

### Fallback template SET（无现成 .hope 时用，assets/ 下已自带）

这套模板取自实跑的 qwen3vl swift 训练配置，是一套**自洽可跑**的文件，不只 `.hope` 一个：

| 文件 | 作用 | 用户是否要改 |
|------|------|-------------|
| `assets/train.hope` | hope 任务配置 | 改注释标【必填】【可改】的少数项 |
| `assets/train.sh` | worker 训练脚本（swift sft） | 改注释标【必填】【可改】的少数项 |
| `assets/json_parser.py` | 解析分布式 cluster spec（train.sh 依赖） | **不改**，原样上传 |
| `assets/ds_config/ds_config_zero3_offload.json` | deepspeed zero3+offload 配置 | 一般不改 |

**操作流程：**

1. **读取模板**：用 Read 读 `assets/train.hope` 与 `assets/train.sh`，看清注释里的【必填】【可改】标记。
2. **逐项问用户填【必填】**：只有少数项需要用户提供，其余团队默认值保持不动。【可改】项给出默认建议、用户要调再调。
3. **写到远程项目目录**：把四个文件（含 `ds_config/`）原样写到远程一个工作目录下（用 SSH heredoc 写入，保持文件名 `train.hope` / `train.sh` / `json_parser.py` / `ds_config/ds_config_zero3_offload.json`，三者同目录）。
4. 之后 `hope run train.hope` 即可（见 Step 4）。

### 必须由用户确认的【必填】项（template 里已用注释标出）

| 文件 · 字段 | 来源 / 规则 |
|------|-------------|
| `train.hope` · `[job_track] demand_id` | **用户绑定的 ONES 需求 id**（纯数字）。问用户要；用户已 SSO 登录时可结合其 ONES 待办辅助确认。 |
| `train.hope` · `afo.xm.notice.receivers.account` | 用户 SSO 登录后的 **misid + `@meituan.com`**（misid 为 `zhangsan` → `zhangsan@meituan.com`）。 |
| `train.hope` · `[roles] worker.script` | 训练脚本文件名，须与上传的 `.sh` 同名（默认 `sh train.sh`，改了文件名才要动）。 |
| `train.sh` · `MODEL` / `DATA` / `SAVE` | 基座模型路径 / 训练集 json 路径 / 产出目录，**三者均为用户自己的绝对路径**。 |

### 可调的【可改】项（有默认值，按实验需要再改）

- `train.hope`：`usergroup`、`queue`（agent / elastic_job）、`workers`、`worker.memory/vcore/gcores80g`（资源）、`[conda] env.path`（占位包，见下）。
- `train.sh`：`NNODES`、`GPUS_PER_NODE`（须分别与 hope 里 `workers`、`worker.gcores80g` 对齐）、`NUM_EPOCH`、`BS`、`learning_rate`、`max_length`、`train_type`、`model_type`、`--deepspeed` 配置、`source activate` 的 conda 环境路径（见下）。

> **conda 环境（务必看清，两处相关）**：训练**实际生效**的环境是 `train.sh` 开头 `source activate <path>` 激活的那个，它会**覆盖** `train.hope` 的 `[conda]` 段——`[conda]` 只是 HOPE 强制要求的、须 usergroup 可读的**占位包**。两处默认都指向 hadoop-tagcv 组的共享 swift 环境（组内可直接用）；**跨组 / 无该路径权限 / 该环境被删时，两处都要换成你自己或团队的 swift 环境**。其余字段（docker 镜像、shm、gpu_driver、排队超时、挂载路径等）是团队通用默认，**没打标记的就不要动**。

### Pre-submit confirmation（走兜底模板时强制）

走兜底模板时，团队默认值（usergroup / queue / docker 镜像 / 挂载路径）虽已填好，但【必填】项（demand_id / 通知账号 / 模型·数据·产出路径）由你替用户填，直接提交极易跑错需求或路径。所以在写出实际文件并 `hope run` 之前，**必须**：

1. 把**最终的 `train.hope` 与 `train.sh` 完整内容**原样贴给用户（不是摘要，是全文），并逐条列出你替用户填了哪些【必填】/【可改】值、哪些保留团队默认；
2. **等待用户明确回复确认**后才允许进入 Step 3/4。用户未确认前禁止提交。

✅ **Gate**: 走已有 `.hope` 时 queue/docker 已知；走兜底模板时【必填】字段（demand_id / 通知账号 / MODEL·DATA·SAVE）已逐项确认、`workers` 与 `NNODES`、`gcores80g` 与 `GPUS_PER_NODE` 已对齐，**且 `train.hope`+`train.sh` 完整内容已贴给用户并获得明确确认** → proceed to Step 3.

---

## Step 3: Strip pids, then Check Token Validity

**Default path: reuse cached token. Do NOT trigger login unless expired.** A needless `hope login` spams the user's Daxiang.

**3a. FIRST run the [strip-pids helper](#strip-pids-helper-run-before-every-hope-ls--hope-run).** This is mandatory and prevents the multi-session false-expiry bug — another session's `hope run` may have written a `pids` lock that makes THIS session's token check falsely report "expired". Stripping first guarantees the check sees a clean, process-agnostic token.

**3b. Then check token validity:**

```bash
drpie-ssh -o StrictHostKeyChecking=no${BIGPIE_REMOTE_PORT:+ -p $BIGPIE_REMOTE_PORT} \
  "$BIGPIE_REMOTE_USER@$BIGPIE_REMOTE_HOST" \
  "bash -l -c 'hope ls 2>&1 | head -5'"
```

**Decision:**
- Output is a normal job table / empty list, NO auth error → ✅ token valid, skip to Step 4
- Output contains `Token expired`, `please login again`, `用户名(misid)`, `getpass`, or `EOFError` → ❌ token GENUINELY expired (you already stripped pids, so this is not the concurrency bug) → go to **Token Re-auth** (Troubleshooting section)

✅ **Gate**: token valid → proceed to Step 4 (submit).

---

## Step 4: Submit Job + Arm Monitor

**This is one atomic step — submit AND arm monitor together. Never submit without arming.**

### 4a. Submit

First run the [strip-pids helper](#strip-pids-helper-run-before-every-hope-ls--hope-run) once more (another session may have written a `pids` lock since Step 3), then submit:

```bash
drpie-ssh -o StrictHostKeyChecking=no${BIGPIE_REMOTE_PORT:+ -p $BIGPIE_REMOTE_PORT} \
  "$BIGPIE_REMOTE_USER@$BIGPIE_REMOTE_HOST" \
  "bash -l -c 'cd <HOPE_FILE_DIR> && hope run <HOPE_FILE>'" 2>&1
```

> **优先级 / 编排队列**：默认提交即可（编排队列下默认为 P1）。**仅当用户明确要 P0 / 高优 / 抢占，或要走某个资源计划/实验计划时**，在 `hope run <HOPE_FILE>` 后追加一个 `-D` 参数 —— `-Dmlp.sche.priority=P0`（直接设优先级，需审批）或 `-Dhope.resource.experiment=<资源计划名>`（走预设策略，P0 免审批）。**两条路径的前提、约束、二选一规则见下方专门的 [任务优先级与编排队列](#任务优先级与编排队列p0p1p2-提交) 章节，加 `-D` 前必读。**

**Parse the output — capture these three values:**

```bash
# appId (alphanumeric — primary job handle)
# Look for: 'submit result: {"code":0,...,"appId":"psxykdxrlspkti2",...}'
app_id=$(echo "$output" | grep -oP '"appId":"\K[^"]+' | head -1)

# app_url (Web UI link)
# Look for: 'app_url: http://mlp.sankuai.com/ml/#/job/<jobId>'
app_url=$(echo "$output" | grep -oP 'app_url:\s*\Khttps?://\S+' | head -1)

# run_id (hadoop run id — for stop commands)
# Look for: 'job submit success, run_id: 48880124'
run_id=$(echo "$output" | grep -oP 'run_id:\s*\K[0-9]+' | head -1)
```

If `app_id` is empty → submission failed. Surface the error output to user and STOP (do not arm monitor).

### 4b. Strip pids again (the `hope run` you just executed wrote a fresh pids lock)

Run the [strip-pids helper](#strip-pids-helper-run-before-every-hope-ls--hope-run) one more time. `hope run` writes `pids: [<pid>]` into the token as a runtime lock — leaving it there is exactly what breaks the NEXT session's token check. Strip it immediately so concurrent sessions stay healthy.

### 4c. Arm 30-min monitor (MANDATORY — do this IMMEDIATELY after successful submit)

**Use the file channel — works on ALL backends (Claude Code and Friday).**

```bash
mkdir -p "$BIGPIE_PROJECT_ROOT/.bigpie/wakeup"
cat > "$BIGPIE_PROJECT_ROOT/.bigpie/wakeup/$BIGPIE_THREAD_ID.json" <<JSON
{"delaySeconds": 1800, "prompt": "/monitor-experiment <APP_ID>  # auto-armed at submission", "reason": "30-min auto-monitor: hope job <APP_ID>"}
JSON
```

Replace `<APP_ID>` with the actual appId captured in 4a.

**If `$BIGPIE_PROJECT_ROOT` or `$BIGPIE_THREAD_ID` is unset**: tell the user "本环境无法自动调度监测。请在约 30 分钟后手动运行 `/monitor-experiment <APP_ID>`。"

✅ **Gate**: appId captured AND (wakeup file written OR user informed of manual fallback) → proceed to Step 5.

---

## Step 5: Report to User

Tell the user (in Chinese):

```
✅ Hope 任务已提交成功
- App ID: <APP_ID>
- Run ID: <RUN_ID>
- Web UI: <APP_URL>
- 已自动安排每隔 30 分钟监测一次，直至任务跑完或出错。
```

---

## Job Operations (Stop / Status / Logs)

### Stop a job

```bash
drpie-ssh ... "bash -l -c 'cd <HOPE_FILE_DIR> && hope stop <HOPE_FILE> --runid=<RUN_ID>'"
```

Note: `hope stop` requires `--runid` (not `--appid`) and must be run from the `.hope` file's directory.

### Change priority of a RUNNING job (hope chpr)

改**已提交**任务的优先级（提交时忘了设、或要临时提优先级时用）。注意：执行 `chpr` 改成 P0 同样要走队列管理员审批，且只对**编排队列**里的 Job 生效。

```bash
drpie-ssh ... "bash -l -c 'hope chpr --appid=<APP_ID> --priority=<P0|P1|P2> --cluster=<CLUSTER>'"
```

`--cluster` 为任务所在集群名（与队列前缀对应，如 `zw05_training_cluster`，不确定时从 `.hope` 的 `queue` 第二段取，或问用户/查 Web UI）。

### Check status

```bash
drpie-ssh ... "bash -l -c 'hope status --appid=<APP_ID> --json'"
```

Parse `apps_info[0].state`: `SUBMITTED` → `RUNNING` → `SUCCEEDED` / `FAILED` / `KILLED`.

### Fetch logs

```bash
# stdout (training output)
drpie-ssh ... "bash -l -c 'hope fetch <APP_ID> --log --hadoop-user=$BIGPIE_REMOTE_USER --role=Worker --file=stdout --log-dir=/tmp/hope_<APP_ID>_out'"
drpie-ssh ... "tail -n 200 /tmp/hope_<APP_ID>_out/<APP_ID>/<APP_ID>-worker-0-0-stdout"

# stderr (error diagnosis)
drpie-ssh ... "bash -l -c 'hope fetch <APP_ID> --log --hadoop-user=$BIGPIE_REMOTE_USER --role=Worker --file=stderr --log-dir=/tmp/hope_<APP_ID>_err'"
drpie-ssh ... "tail -n 200 /tmp/hope_<APP_ID>_err/<APP_ID>/<APP_ID>-worker-0-0-stderr"

# Clean up
drpie-ssh ... "rm -rf /tmp/hope_<APP_ID>_out /tmp/hope_<APP_ID>_err"
```

### Web UI fallback

Every job has a URL: `https://mlp.sankuai.com/ml/#/job/<APP_ID>` — if CLI fails, give this to the user.

---

## 任务优先级与编排队列（P0/P1/P2 提交）

> 只有当用户**明确**要 P0 / 高优 / 抢占 / 走资源计划时才用本节。普通提交不要碰这些参数（默认 P1 即可）。
> 来源：学城《02 编排系统用户手册》(2319639989) 与《03 资源编排-优先级卡时策略限制》(2708121389)；
> CLI 机制核验于 CodeLab30 `hope/tools/helper.py`（`hope run` 把任意 `-D<key>=<value>` 解析进 extra_args 透传）。

### 大前提（先问清，否则白加参数）

1. **目标子队列必须已「开启编排系统」**。普通队列上设优先级**无效果**（hope 仍接受 `-D` 参数但调度不理会）。是否已开启由队列管理员决定，不确定时让用户向队列管理员确认。
2. 优先级三档 **P0 > P1 > P2**，高优先级抢占低优先级资源；编排队列下**未配置时默认 P1**。
3. 提交 P0 前**同步通知组内成员**（会抢占别人的资源）。

### 两条提交 P0 的路径（二选一，别同时加）

| 路径 | 参数 | 是否需审批 | 适用 / 前提 |
|------|------|-----------|------------|
| **A. 直接设优先级** | `-Dmlp.sche.priority=P0`（或 `=P2` 降级） | ✅ **P0 需队列管理员审批**；审批通过前**先以 P1 优先级运行**，通过后才以 P0 重新调度抢占 | 临时要高优、队列已开编排即可，无需预先建策略 |
| **B. 走资源计划/实验计划** | `-Dhope.resource.experiment=<资源计划名>` | ❌ **P0 免审批**（平台按预设策略自动仲裁） | 需先在 MLP【策略管理】建好并开启「资源计划」，提交人在白名单内；任务自动按该计划预设优先级跑，且受卡时配额管控 |

- **路径 A** —— 在 4a 的 `hope run` 后追加：
  ```bash
  ... "bash -l -c 'cd <HOPE_FILE_DIR> && hope run <HOPE_FILE> -Dmlp.sche.priority=P0'" 2>&1
  ```
  告知用户："已按 P0 提交，但 P0 需队列管理员审批；**审批通过前该任务先以 P1 运行**，通过后自动以 P0 重新调度。若 10 分钟仍无法调度，系统会提醒管理员。"

- **路径 B** —— `<资源计划名>` 是 MLP 策略管理里**预先创建**的标识（数字/英文/下划线，如 `test_789`），**不能瞎填**。必须先问用户拿到准确的资源计划名：
  ```bash
  ... "bash -l -c 'cd <HOPE_FILE_DIR> && hope run <HOPE_FILE> -Dhope.resource.experiment=<资源计划名>'" 2>&1
  ```
  注意：若该计划超卡时配额 / 提交人不在白名单，**hope 客户端会直接报错、任务无法提交**——把报错原样回传给用户，不要重试。运行中超限会触发降级 + 告警。

### 决策指引

> **默认就是不加任何 `-D`。** 优先级是 opt-in：只有用户在话里**明确**出现 P0 / P1 / P2 / 高优 / 抢占 / 资源计划 / 实验计划 / 免审批 / 卡时 等字眼时才进本节；否则一律按 Step 4 原样 `hope run <HOPE_FILE>` 提交（编排队列下自动即 P1），**不要主动问、不要自作主张加优先级参数**。

- **用户没提优先级**（普通"提交训练任务 / 把训练跑起来"）→ **不加 `-D`**，按 Step 4a 原样提交，结束。
- 用户明确说"提交个 P0 / 高优 / 抢占任务"（没提资源计划）→ 走**路径 A**（`-Dmlp.sche.priority=P0`），并提示需审批、审批前先以 P1 跑。
- 用户明确说"提交 P2 / 低优任务" → 路径 A 的 `-Dmlp.sche.priority=P2`。
- 用户提到"资源计划 / 实验计划 / 免审批 / 卡时策略 / 给了一个计划名" → 走**路径 B**，先问用户拿准确的计划名。
- 改**已运行**任务的优先级 → 用 [`hope chpr`](#change-priority-of-a-running-job-hope-chpr)，不要重提。

✅ **Gate**：确认队列已开编排 + 路径已选定 + （路径 B 时）资源计划名已由用户提供 → 回到 Step 4a 带 `-D` 参数提交。

---

## Troubleshooting

### Multi-Session Concurrency (token keeps re-authenticating)

**Symptom**: Multiple Dr. Pie sessions each submit a hope job. They start fighting over the token — `hope ls` / `hope run` in one session triggers a re-login, which writes a new token, which makes the OTHER sessions' commands fail, looping endlessly. The token's `expire_time` is still days in the future, yet hope acts as if it's expired.

**Root cause**: `hope run` writes a `pids: [<login-shell-pid>]` field into `/workdir/<user>/.hope/.token` as a runtime lock. Hope's `get_user()` then does:

```python
pids = token_infos[user].get('pids', [])
if pids:
    if current_pid in pids: return user      # only the locking process passes
    else: token_infos.pop(user)              # everyone else → "expired"
```

So once session A submits, the token carries A's pid. Session B's non-interactive SSH has a different pid → `get_user()` pops the user → B sees "Token expired" → B re-logs in (spamming Daxiang) → B's login writes B's pid → now A is locked out. Ping-pong forever.

**The fix (already wired into Steps 3 & 5)**: strip `pids` from the token **before every** `hope ls` and `hope run`, not just after. With no `pids` field, `get_user()` falls through to `return list(token_infos.keys())[-1]` — ANY process can use the token. The strip is idempotent and cheap, so running it redundantly across concurrent sessions is harmless; whichever session strips last wins, and the result is always "no pids = shared token".

**If you're already in the re-auth loop**: run the [strip-pids helper](#strip-pids-helper-run-before-every-hope-ls--hope-run) once, then `hope ls` — it should work without any login. Do NOT re-authenticate; the token itself is valid (3-day lifetime), only the pids lock was the problem.

**For heavy concurrency** (3+ sessions submitting within seconds of each other): there is still a tiny race window between strip and `hope run`. If it bites, serialize submits with a remote flock:

```bash
drpie-ssh ... "bash -l -c 'flock /tmp/hope_submit.lock -c \"<strip-pids>; cd <DIR> && hope run <FILE>\"'"
```

This makes strip+submit atomic per server, eliminating the window entirely.

### Token Re-auth (Daxiang 大象)

When Step 3 detects token expired (AFTER you already stripped pids — otherwise it's the concurrency bug above, not a real expiry):

1. **Get MISID.** If unknown, ask: "hope token 过期了，请告诉我你的 MISID（美团 misid），我帮你发起大象认证。" and STOP.

2. **Fire interactive login (requires TTY):**
   ```bash
   drpie-ssh -t -o StrictHostKeyChecking=no${BIGPIE_REMOTE_PORT:+ -p $BIGPIE_REMOTE_PORT} \
     "$BIGPIE_REMOTE_USER@$BIGPIE_REMOTE_HOST" \
     "bash -l -c 'hope login <MISID>'"
   ```
   Use 120s timeout. Tell user: "已发起认证，请在大象 app → 公众号 → 万象机器学习 里点「确认登录」（约 60 秒内）。确认后告诉我。"

3. **Strip pids after login:**
   ```bash
   drpie-ssh ... "python3 - /workdir/$BIGPIE_REMOTE_USER/.hope/.token <<'PY'
   import json, sys
   p = sys.argv[1]; d = json.load(open(p))
   for u in d:
       if isinstance(d[u], dict): d[u].pop('pids', None)
   json.dump(d, open(p, 'w'), indent=4)
   PY"
   ```

4. **Verify**: re-run Step 3's `hope ls` check. If still failing → see Token Desync below.

### Token Corruption

**Symptom**: hope re-prompts login every time despite valid token + Daxiang confirmation.

**Cause**: integer-valued top-level keys in token JSON from bad PID injection.

**Fix**:
```bash
drpie-ssh ... "python3 -c \"
import json
p = '/workdir/$BIGPIE_REMOTE_USER/.hope/.token'
d = json.load(open(p))
bad = [k for k, v in d.items() if not isinstance(v, dict)]
if bad: print('Removing corrupted keys:', bad)
for k in bad: del d[k]
for u in d:
    if isinstance(d[u], dict): d[u].pop('pids', None)
json.dump(d, open(p, 'w'), indent=4)
print('Fixed. Users:', list(d.keys()))
\""
```

### Token Desync (server vs client disagree)

When `Token expired` appears but local `expire_time` is in the future:

1. Inspect token: `cat /workdir/$BIGPIE_REMOTE_USER/.hope/.token`
2. If `pids` field exists → run corruption fix above
3. If still fails → force fresh login:
   ```bash
   drpie-ssh ... "rm -f /workdir/$BIGPIE_REMOTE_USER/.hope/.token"
   ```
   Then re-run Token Re-auth steps.

### SSH Failures

| Error | Cause | Fix |
|-------|-------|-----|
| `Permission denied` | Wrong password or SSH key | Check `$SSHPASS` env var, or verify key auth |
| `Connection refused` | Wrong host/port | Check `$BIGPIE_REMOTE_HOST` and `$BIGPIE_REMOTE_PORT` |
| `hope: command not found` | Not using login shell | Ensure `bash -l -c` (not `bash -c`) |
| `sshpass: command not found` | The packaged password helper is missing/damaged | Reinstall Dr. Pie; temporary fallback: `brew install sshpass` or use key auth |

### Critical Syntax Notes

| Command | Correct | Wrong |
|---------|---------|-------|
| Stop job | `hope stop <FILE> --runid=<RUN_ID>` | `hope kill <RUN_ID>` (doesn't exist) |
| Stop job | Must `cd` to .hope file dir first | Running from `~` → `IsADirectoryError` |
| Login | `hope login <MISID>` (misid as arg) | `hope login` alone → empty username |
| Submit | `bash -l -c "cd /path && hope run ..."` | `bash -c "hope ..."` → not in PATH |

### Token Architecture Reference

| Item | Value |
|------|-------|
| Token file | `/workdir/<REMOTE_USER>/.hope/.token` |
| Token valid | ~3 days after `hope login <MISID>` |
| hope binary | `/home/sankuai/conda/bin/hope` (login shell PATH only) |
| PID restriction | `dx_confirm` login removes `pids`; any process can use token |

### Monitor Channel: Why File, Not ScheduleWakeup

On the Friday backend (`$ANTHROPIC_BASE_URL` contains `aigc.sankuai.com`), the native `ScheduleWakeup` tool is NOT available — calling it silently no-ops. The file channel (`.bigpie/wakeup/*.json`) works on ALL backends. On the official Anthropic backend you MAY additionally call native `ScheduleWakeup` — the desktop dedupes per thread so double-arming is harmless.

### appId vs run_id

| Field | Shape | Use with |
|-------|-------|----------|
| `appId` | alphanumeric (e.g. `psxykdxrlspkti2`) | `hope status --appid` / `hope fetch` / Web UI |
| `run_id` | digits (e.g. `48880124`) | `hope stop --runid` |
| `app_url` | full URL | paste to user |

### Queues

Queue names are team-specific. Always copy from the user's existing `.hope` file. Common convention: primary queue + fallback (`*.elastic_job` or `*.spot`). Ask the user if a fallback exists.

### Resource Availability

```bash
drpie-ssh ... "bash -l -c 'hope ls --resource --queue=<QUEUE>'"
```

Or Web UI: `https://mlp.sankuai.com/ml/#/resourceManage/resourceOverview`
