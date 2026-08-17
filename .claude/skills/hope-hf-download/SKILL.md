---
name: hope-hf-download
description: |
  **Fallback** method for downloading HuggingFace models / GitHub repos to a
  Meituan-style remote GPU server. **Prefer `hfd-download` first** — it is
  synchronous, faster, and does not require Daxiang mobile confirmation. Use
  this skill only when hfd fails with a network-level error (aria2c can't
  reach HF from inside the container). Covers the two-stage `hope clone`
  process: submit task → wait for Daxiang notification → pull to local path.
author: Claude Code
version: 1.2.0
date: 2026-04-21
---

## When NOT to use this skill

**Try `/hfd-download` first.** hfd is preferred because:

- fully synchronous (one command, one wait)
- no Daxiang mobile tap required
- aria2c multi-threaded (faster for large models)
- resumable via `aria2c -c`

Fall back here only when hfd errors with a persistent network-level failure
(e.g. all aria2c connections to huggingface.co time out, suggesting the
container has no external route). See `.claude/skills/hfd-download/SKILL.md`.

# HuggingFace Model Download via hope clone

## Placeholders this skill reads at runtime

Resolve from project memory / Dr. Pie's remote-server config / inline user
input before invoking the recipes below. The skill does not hard-code any
account info.

- `<REMOTE_USER>` — e.g. `hadoop-<TEAM>` (read from `$BIGPIE_REMOTE_USER`)
- `<REMOTE_HOST>` — your team's GPU server IP/hostname (read from `$BIGPIE_REMOTE_HOST`)
- Password authentication is handled by `drpie-ssh` through the desktop's
  injected `$SSHPASS`; never place it in a command or commit it.
- `<MISID>` — Meituan MIS ID (your username on dolphinfs)
- `<REMOTE_HOME>` — `/mnt/dolphinfs/ssd_pool/docker/user/<REMOTE_USER>/<MISID>`
- `<HDD_REMOTE_HOME>` — `/mnt/dolphinfs/hdd_pool/docker/user/<REMOTE_USER>/<MISID>`
- `<TARGET_ROOT_MODELS>` — `<REMOTE_HOME>/Pretrain_Models/`
- `<TARGET_ROOT_DATASETS>` — `<HDD_REMOTE_HOME>/datasets/`
- `<HF_USERNAME>` / `<HF_TOKEN>` — HuggingFace credentials. Ask user once and
  stash in project memory (do NOT commit).
- `<HTTP_PROXY>` — Meituan proxy, e.g. `http://10.253.34.172:6666`. Optional.

## Problem

Remote GPU server at Meituan (`<REMOTE_USER>@<REMOTE_HOST>`) cannot directly
access huggingface.co or github.com due to network restrictions. Direct
`git clone` or `wget` will fail or hang.

## Solution

Use `hope clone` — a two-stage process where MLP platform servers download
externally on your behalf, then sync to the internal network for you to pull.

## Two-Stage Flow

```
Stage 1: Submit download task
  hope clone <huggingface_url>
  → MLP platform downloads from HuggingFace externally
  → Daxiang notification sent when sync completes (can take hours for large models)

Stage 2: Pull to local (after receiving Daxiang notification)
  cd <target_dir> && hope clone <same_url>
  → Downloads from internal network to current directory
```

## Commands

### Basic download (public model)

```bash
# First cd to your target directory
cd <TARGET_ROOT_MODELS>

# Submit download task (or pull if already synced)
hope clone https://huggingface.co/Qwen/Qwen2.5-VL-7B-Instruct
```

### Authenticated download (gated models)

```bash
hope clone https://huggingface.co/meta-llama/Llama-3-8B \
  --username='<HF_USERNAME>' \
  --token='<HF_TOKEN>'
# Note: token must be generated on huggingface.co website first (not password)
```

### GitHub repo download

```bash
hope clone https://github.com/FlagOpen/FlagEmbedding.git
```

### Specify git branch / params

```bash
hope clone https://huggingface.co/xxx --params="-b main"
```

## Important Rules

| Rule | Detail |
|---|---|
| Full repo URL only | No single file URLs, no `tree/main` or branch suffix in URL |
| Two-stage required | First `hope clone` submits task; run again after Daxiang notification to pull |
| cd first | hope clone downloads to current directory (like git clone) |
| Task dedup | If task already submitted by anyone, you'll be notified to wait |

## Check Download Status

```bash
# List all tasks (find your model)
hope list --creator=all --name_like=Qwen2.5-VL

# Filter by creator
hope list --creator='<MISID>'

# Filter by organization
hope list --org=Qwen

# Pagination
hope list --page=1 --page_size=20
```

## Standard Download Path

All pretrained models go to:

```
<TARGET_ROOT_MODELS>
```

```bash
# Full workflow example (preferred: read password from $SSHPASS env, set by the desktop app)
ssh_cmd="drpie-ssh -o StrictHostKeyChecking=no${BIGPIE_REMOTE_PORT:+ -p $BIGPIE_REMOTE_PORT} $BIGPIE_REMOTE_USER@$BIGPIE_REMOTE_HOST"
$ssh_cmd "bash -l -c 'cd <TARGET_ROOT_MODELS> && hope clone https://huggingface.co/Qwen/Qwen2.5-VL-7B-Instruct 2>&1'"
```

## hope_wrapper.sh Integration (optional)

Some teams maintain a `hope_wrapper.sh` (typically `exec bash -l -c "cd HOLDER_DIR && hope $*"`).
If the user has one (locate via `find ... -name 'hope_wrapper.sh'` as per `/hope-job-submit`
Step 0), use it via `WRAPPER="bash <HOPE_WRAPPER_DIR>/hope_wrapper.sh"`.

For `hope clone`, the simpler path — and the one most teams use — is to call hope directly
inside a login shell:

```bash
drpie-ssh -o StrictHostKeyChecking=no${BIGPIE_REMOTE_PORT:+ -p $BIGPIE_REMOTE_PORT} \
  <REMOTE_USER>@<REMOTE_HOST> \
  "bash -l -c 'cd <TARGET_ROOT_MODELS> && hope clone <url>'"
# (If token valid, hope clone works without re-login in a fresh bash -l session
#  for up to ~3 days after last manual hope login)
```

## Timing Estimates

| Model size | Approx. time |
|---|---|
| ~7B (14GB) | ~1.5 hours |
| ~70B (140GB) | ~15 hours |
| 100GB | ~11 hours (theoretical) |

Actual time depends on network load and task queue depth.

## Notes

- hope CLI path: `/home/sankuai/conda/bin/hope`, needs `bash -l`
- For gated models: contact the platform admin or use personal HF token
- If install needed: `pip3 install hope==3.6.6 --no-cache-dir -i https://pypi.sankuai.com/simple`
- KM doc reference: https://km.sankuai.com/collabpage/2213288980

---

# 方式二：hfd.sh 直接下载（更快，适合有代理的场景）

## 适用场景

当 hope clone 太慢（需要等大象通知）或需要更灵活控制时，使用 `/hfd-download`
skill；hfd 走 HuggingFace Mirror + aria2c 多线程直接下载，通常比 hope clone
快很多。下面只列基础例子供 fallback 参考，完整流程见 `/hfd-download`。

## 前置条件

远程服务器上已安装：aria2、git-lfs。hfd.sh 脚本位于：
`<HDD_REMOTE_HOME>/datasets/hfd.sh`（如不存在按 `/hfd-download` skill 的
bootstrap 段下载一份）。

## 下载步骤

### 1. SSH 到远程服务器

```bash
drpie-ssh -o StrictHostKeyChecking=no${BIGPIE_REMOTE_PORT:+ -p $BIGPIE_REMOTE_PORT} \
  "$BIGPIE_REMOTE_USER@$BIGPIE_REMOTE_HOST"
```

### 2. 进入目标目录并复制 hfd.sh

```bash
# 下载模型
cd <TARGET_ROOT_MODELS>
# 或下载数据集
cd <TARGET_ROOT_DATASETS>

# 复制 hfd.sh（如果当前目录没有）
cp <HDD_REMOTE_HOME>/datasets/hfd.sh ./
chmod +x hfd.sh
```

### 3. 设置代理和镜像

```bash
export HF_ENDPOINT=https://hf-mirror.com
export http_proxy='<HTTP_PROXY>'
export https_proxy='<HTTP_PROXY>'
```

### 4. 执行下载

#### 下载模型

```bash
./hfd.sh <org>/<model_name> --tool aria2c -x 4 \
  --hf_username '<HF_USERNAME>' --hf_token '<HF_TOKEN>'
```

#### 下载数据集（加 --dataset 参数）

```bash
./hfd.sh <org>/<dataset_name> --dataset --tool aria2c -x 4 \
  --hf_username '<HF_USERNAME>' --hf_token '<HF_TOKEN>'
```

#### 示例：下载 geoQA 数据集

```bash
cd <TARGET_ROOT_DATASETS>
./hfd.sh hz2475/geoQA --dataset --tool aria2c -x 4 \
  --hf_username '<HF_USERNAME>' --hf_token '<HF_TOKEN>'
```

### 5. 下载完成后必须取消代理！

```bash
unset http_proxy
unset https_proxy
```

**极其重要：如果不取消代理，会导致后续 hope 提交任务失败（hope 走内网，代理会干扰）。**

## hfd.sh 参数说明

| 参数 | 说明 |
|---|---|
| `--dataset` | 下载数据集（不加则下载模型） |
| `--tool aria2c` | 使用 aria2c 多线程下载（更快） |
| `-x 4` | aria2c 并发连接数（4 线程） |
| `--hf_username` | HuggingFace 用户名 |
| `--hf_token` | HuggingFace Access Token |

## HuggingFace 凭证

`<HF_USERNAME>` + `<HF_TOKEN>` — 由用户提供，存到项目 memory 不入库。Token
要在 huggingface.co Settings → Access Tokens 生成；下载 gated 模型时需要先
在网站上接受 license。

## 两种方式对比

| 维度 | hope clone | hfd.sh |
|---|---|---|
| 速度 | 慢（需等平台中转 + 大象通知） | 快（直接走镜像 + aria2 多线程） |
| 网络 | 通过 MLP 平台中转 | 需要代理（`<HTTP_PROXY>`） |
| 可靠性 | 高（平台管理） | 中（依赖代理和镜像可用性） |
| 注意事项 | 无特殊 | **下载完必须 unset 代理** |
| 适用场景 | 大模型、不急 | 需要快速下载、数据集 |

## KM 文档参考

- hope clone: https://km.sankuai.com/collabpage/2213288980
- hfd.sh: https://km.sankuai.com/collabpage/2144724321

## See Also

- [hfd-download](../hfd-download/SKILL.md) — **preferred** entry point (sync, faster, no Daxiang tap)
- [hope-job-submit](../hope-job-submit/SKILL.md) — PID injection for non-interactive hope usage
- [airgap-benchmark-fetch](../airgap-benchmark-fetch/SKILL.md) — batch assembly of many GitHub repos + arXiv PDFs on the same server (laptop→rsync, tarball fallback, http.postBuffer tuning)
