---
name: hope-conda-env-setup
description: |
  Fix Python/conda environment issues when running ML training/eval jobs on Meituan hope platform.
  Use when: (1) hope job shows SUCCEEDED but produces no output files, (2) Python import errors
  like "No module named 'torch'" despite conda env configured, (3) "libsndfile.so: cannot open
  shared object file" when importing transformers, (4) "python3: command not found" in hope
  container, (5) conda environment not activated in hope jobs. Covers docker image selection,
  conda activation, library path fixes, and soundfile mock for transformers>=4.50.
author: Claude Code
version: 1.2.0
date: 2026-05-22
---

# Hope Conda Environment Setup for ML Jobs

## SSH Platform Rule

Before running any SSH command in this skill, follow `/remote-ssh`.

- macOS/Linux: `drpie-ssh ...` snippets below are valid.
- Windows PowerShell: use direct bundled `plink.exe` from `/remote-ssh`; include `-hostkey SHA256:...` when available or extract it from plink stderr.

## Step 0 — Adopt the user's team conventions first

The values below (docker image, queue, conda env path, shared-user directory) **differ between teams**.
Do NOT invent them. Before generating any new `.hope` config or worker script:

1. Look for an existing `.hope` file in the user's remote working directory (most teams have one):
   ```bash
   # Use the Dr. Pie remote-server env vars wired by the desktop app
   drpie-ssh -o StrictHostKeyChecking=no${BIGPIE_REMOTE_PORT:+ -p $BIGPIE_REMOTE_PORT} \
     $BIGPIE_REMOTE_USER@$BIGPIE_REMOTE_HOST \
     "find <PROJECT_ROOT> -maxdepth 5 -name '*.hope' -type f 2>/dev/null | head -20"
   ```
2. If found, READ the most recent / largest one and **copy verbatim**:
   - `[resource] queue` and `usergroup`
   - `[docker] afo.docker.image.name`
   - The entire `[conda]` block (env name, store type, env path)
   - `[others] pc.mount.ro.paths` and `afo.dolphinfs.otherusers`
3. If the user has supplied a `.hope` template inline or via a path, **use that instead** — it is authoritative.
4. If none can be found, ASK the user for a reference `.hope` file or a `[docker]` / `[conda]` block; do NOT guess.

Placeholders in this skill (`<SHARED_USER>`, `<CONDA_ENV>`, `<QUEUE>`, `<DOCKER_IMAGE>`, `<DOLPHINFS_ROOT>`, `<REMOTE_USER>`, `<MISID>`) MUST be filled from the user's real template.

## Problem
Hope jobs on Meituan's ML platform frequently fail silently (status SUCCEEDED but no output)
due to environment misconfigurations. The root causes are non-obvious because:
1. Hope reports SUCCEEDED based on container exit code, not script success
2. Docker images have different base Python/conda setups
3. Conda environments from tar.gz need manual activation
4. System libraries may be missing from conda environments

## Context / Trigger Conditions

- Hope job shows `SUCCEEDED` but output directory is empty
- `ModuleNotFoundError: No module named 'torch'` in job logs
- `python3: command not found` (but `python` exists)
- `OSError: cannot load library 'libsndfile.so'` when importing transformers
- `ValueError: soundfile.__spec__ is None` after mock attempt
- `SyntaxError` from bash-specific syntax in `sh`-executed scripts
- Model loading `RuntimeError: size mismatch` (wrong model class)

## Root Causes & Solutions (in order of likelihood)

### 1. Docker Image Mismatch
**Symptom**: Conda env not activated, system Python used instead
**Cause**: `tagcv_training_codelab` image has its own Python 3.8 that shadows conda
**Fix**: Use `data-system_base_c7_cuda12.2` image instead:
```ini
[docker]
afo.docker.image.name = <DOCKER_IMAGE>
```

### 2. Conda Environment Not Activated
**Symptom**: `python --version` shows Python 2.7.5 (system Python)
**Cause**: Hope's automatic conda activation doesn't work reliably with all docker images
**Fix**: Manually activate conda at the TOP of your worker script (paths are placeholders — see Step 0):
```bash
#!/bin/bash
eval "$(<DOLPHINFS_ROOT>/hdd_pool/docker/user/<REMOTE_USER>/<SHARED_USER>/software/anaconda3/bin/conda shell.bash hook)"
conda activate <CONDA_ENV>
export LD_LIBRARY_PATH=<DOLPHINFS_ROOT>/hdd_pool/docker/user/<REMOTE_USER>/<SHARED_USER>/software/anaconda3/envs/<CONDA_ENV>/lib:$LD_LIBRARY_PATH
```

### 3. libsndfile.so Missing (transformers >= 4.50)
**Symptom**: `OSError: cannot load library 'libsndfile.so'` when importing Qwen2VL
**Cause**: transformers imports `audio_utils` → `soundfile` → `libsndfile.so` even for vision-only tasks
**Fix**: Mock soundfile before importing transformers:
```python
import sys, types, importlib
_mock_sf = types.ModuleType('soundfile')
_mock_sf.__spec__ = importlib.machinery.ModuleSpec('soundfile', None)
sys.modules['soundfile'] = _mock_sf
# NOW import transformers
from transformers import Qwen2_5_VLForConditionalGeneration
```
**Critical**: Must set `__spec__` with a real `ModuleSpec`, not just `None`, or
`importlib.util.find_spec()` will raise `ValueError`.

### 4. python3 vs python
**Symptom**: `python3: command not found`
**Cause**: `data-system_base_c7` image only has `python` (from conda), not `python3` symlink
**Fix**: Use `python` instead of `python3` in all scripts

### 5. Bash-specific Syntax in sh
**Symptom**: `syntax error near unexpected token '>'`
**Cause**: Hope's `worker.script = sh script.sh` runs with `sh`, not `bash`
**Fix**: Use `#!/bin/bash` shebang AND avoid process substitution `>(...)`:
```bash
#!/bin/bash  # NOT #!/bin/sh
# WRONG: exec > >(tee -a $LOG) 2>&1
# RIGHT: redirect to file directly
echo "output" >> $LOG 2>&1
```

### 6. Wrong Model Class for Qwen2.5-VL
**Symptom**: `RuntimeError: size mismatch for bias: copying a param with shape torch.Size([3584]) from checkpoint, the shape in current model is torch.Size([1280])`
**Cause**: Using `Qwen2VLForConditionalGeneration` (Qwen2-VL) instead of `Qwen2_5_VLForConditionalGeneration` (Qwen2.5-VL)
**Fix**: Check `config.json` for `model_type` and use matching class:
- `qwen2_vl` → `Qwen2VLForConditionalGeneration`
- `qwen2_5_vl` → `Qwen2_5_VLForConditionalGeneration`

## Complete Working Hope Config Template

```ini
[base]
type = ml-vision

[resource]
usergroup = <REMOTE_USER>
queue = <QUEUE>            ; copy from your team's existing .hope file (e.g. root.<cluster>.<team>.<sub>)

[roles]
workers = 1
worker.memory = 960000
worker.vcore = 64
worker.gcores80g = 8       ; or .gcores40g, depending on the GPU SKU your team uses
worker.script = sh /path/to/your/script.sh

[docker]
afo.docker.image.name = <DOCKER_IMAGE>       ; copy from existing .hope; common choice: data-system_base_c7_cuda12.2

[conda]
afo.conda.env.name = <CONDA_ENV>             ; the in-tarball env name (often differs from the file name)
afo.conda.store.type = hdfs
afo.conda.env.path = <DOLPHINFS_ROOT>/hdd_pool/docker/user/<REMOTE_USER>/<SHARED_USER>/software/<CONDA_TARBALL>

[others]
pc.mount.ro.paths = /mnt/beegfs/hdd_pool/docker/user/<REMOTE_USER>:<DOLPHINFS_ROOT>/hdd_pool/docker/user/<REMOTE_USER>
afo.dolphinfs.otherusers = <REMOTE_USER>
```

> Where do these values come from? Run the `find ... -name '*.hope'` lookup from Step 0 and copy from
> the user's existing template. If the user has never run a hope job, ASK them for the team's reference.

## Complete Working Script Template

```bash
#!/bin/bash
# Activate conda (MUST be first)
eval "$(<DOLPHINFS_ROOT>/hdd_pool/docker/user/<REMOTE_USER>/<SHARED_USER>/software/anaconda3/bin/conda shell.bash hook)"
conda activate <CONDA_ENV>
export LD_LIBRARY_PATH=<DOLPHINFS_ROOT>/hdd_pool/docker/user/<REMOTE_USER>/<SHARED_USER>/software/anaconda3/envs/<CONDA_ENV>/lib:$LD_LIBRARY_PATH

WORK_DIR=<DOLPHINFS_ROOT>/hdd_pool/docker/user/<REMOTE_USER>/<MISID>/YOUR_PROJECT
ERRLOG=$WORK_DIR/error.log

# Log everything for debugging
echo "=== START $(date) ===" > $ERRLOG
which python >> $ERRLOG 2>&1
python --version >> $ERRLOG 2>&1
nvidia-smi --query-gpu=name --format=csv,noheader >> $ERRLOG 2>&1

# Run your code
python $WORK_DIR/your_script.py >> $ERRLOG 2>&1
echo "=== END $(date) ===" >> $ERRLOG
```

## Debugging Checklist

When a hope job produces no output:
1. Check `baseline_error.log` (or your custom log) on dolphinfs
2. If no log file: script crashed before first `echo` → check bash syntax
3. If log shows `python: command not found`: conda not activated
4. If log shows `No module named`: wrong conda env or docker image
5. If log shows model loading error: check model class name
6. Dolphinfs IS writable from hope containers (despite `pc.mount.ro.paths` key name)

## Verification
After applying fixes, the error log should show:
```
Python 3.9.19
torch: 2.6.0+cu118, cuda: True
transformers: 4.57.6
ALL IMPORTS OK
```

## Notes
- `pc.mount.ro.paths` maps beegfs to dolphinfs path; despite "ro" in name, dolphinfs IS writable
- The in-tarball conda env name (`<CONDA_ENV>`) commonly differs from the tar.gz file name (`<CONDA_TARBALL>`) — confirm by extracting + listing once on the remote server
- Verify torch / transformers versions before depending on them: `python -c "import torch, transformers; print(torch.__version__, transformers.__version__)"`
- Always write diagnostic logs to dolphinfs for post-mortem debugging
- Hope uploads ALL files in project directory; keep data separate to avoid huge uploads

See also: hope-job-submit (token/auth), hope-nccl-shm-fix (multi-GPU NCCL issues)
