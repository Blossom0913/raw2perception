# Code Analysis: phase1-lod-detection

## Pipeline Workflow
```
data/prepare_det.py → 检测标注索引（沿用 phase0 冻结 split + VOC XML 全框）
    ↓
src/dataset.py → LODRawDetDataset（resize 128×128、框缩放、photometric+flip 增广）
    ↓
src/model.py → SNN 前端(复用 phase0) → calibration(DWConv+BN+GELU→3ch) → frozen R50(layer2) → FCOS 头
               + ReconDecoder（L_recon 辅助损失）
    ↓
src/train.py → 两阶段损失调度（A: det0.3/recon0.7 → B: det1.0/recon0.1），SG 训练
    ↓
eval/evaluate.py → mAP@0.5 (VOC all-point)、逐类 AP、pass/fail vs ACCEPTANCE_CRITERIA
```

## Key Files
| File | Role | Modifiable? | Description |
|------|------|-------------|------|
| eval/evaluate.py | Evaluation | 🔒 Fixed | mAP 计算 + 验收判定 |
| data/prepare_det.py | Data | 🔒 Fixed | 从 XML 构建检测索引（split 沿用 phase0 冻结划分） |
| src/model.py | Model | 🔄 Variable | SNN+calibration+frozen R50+FCOS 头 |
| src/dataset.py | Data loader | 🔄 Variable | 检测数据加载 |
| src/train.py | Training | 🔄 Variable | 两阶段训练循环 |
| configs/config.yaml | Config | 🔄 Variable | 超参数 |

## Code Levers
- Lever 1: `src/model.py::SNNFrontend` — 复用 phase0 已验证组件（encoder/LIF/SEW/CS）
- Lever 2: `src/model.py::Calibration` — DWConv+BN+GELU → 3ch 对齐 frozen R50 输入分布
- Lever 3: `src/model.py::FCOSHead` — 单级（stride 8）anchor-free 检测头
- Lever 4: `src/train.py` 两阶段损失权重调度 — PARAM

## Red Lines in Code
- R1: `eval/evaluate.py` mAP 定义（VOC all-point AP, IoU 0.5）审核后冻结
- R3: 检测输出由 decode+NMS 产生，无硬编码
- R5: split 来自 phase0 data/LOD 目录成员关系（不重切）

## Modification History
| Date | Modification | Granularity | File | Effect |
|------|-------------|--------------|------|--------|
| 2026-08-31 | Initial implementation | ALGO | All | Phase 1 pilot |
| 2026-08-31 | Fix C-1: background excluded from focal loss | CODE | losses.py | bg label=−1 → num_classes；删除 valid 过滤，负样本参与 |
| 2026-08-31 | Fix C-2: assignment order inverted | CODE | losses.py | argsort descending → 最小面积框最后写入（正确优先） |
| 2026-08-31 | Fix C-3: no_grad blocked grad flow | CODE | model.py | FrozenR50 移除 no_grad，det 梯度可穿至 calibration/SNN |
| 2026-08-31 | Fix decode_ltrb subset idx; module name collision | CODE | losses.py / model.py | batch-major 索引换算；phase0 model 以独立模块名加载 |
| 2026-08-31 | Minor: 固定监控 batch、清理死代码/注释 | CODE | train.py 等 | 审核轮 2 PASS（子 Agent fallback，Friday GLM 401） |
| 2026-08-31 | Fix L1-诊断: reg 头死梯度 | CODE | model.py | R100 首跑 reg 恒 1.0000（线性输出负 ltrb → 反转框 → clamp 杀梯度）。改 softplus + bias init log(expm1(4))；验证 reg 活跃 |
