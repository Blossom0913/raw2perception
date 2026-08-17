# Deep Survey: RAW 图像处理用于视觉感知 (RAW2Perception)

**Date**: 2026-08-17
**Corpus**: 21 篇论文 PDF (raw/user-docs/)
**Summary notes**: 19 篇中文摘要笔记 (raw/user-docs/summary_notes/)
**Research Direction**: 从相机 RAW 传感器数据直接进行视觉感知任务

---

## Executive Summary

本调研报告系统梳理了 21 篇关于 RAW 图像处理与视觉感知的论文，覆盖从神经 ISP（RAW→RGB 重建）、低光增强、目标检测、语义/实例分割、关键点检测与深度估计、NeRF 视图合成、可微照片精修到训练策略与适配器方法的完整技术链。核心趋势包括：(1) RAW 域直接感知在低光/复杂环境下显著优于 sRGB；(2) 轻量级 ISP 插件与适配器方法使预训练模型高效迁移到 RAW 域；(3) 扩散模型与隐式神经表示为 RAW 处理带来新范式；(4) RAW 数据集规模与多样性持续增长但仍为瓶颈。

---

## 1. 论文分类总览

### 1.1 按研究任务分类

| 任务类别 | 论文 | 年份 | 核心贡献 |
|---------|------|------|---------|
| **综述/编辑文章** | 邹云昊等 | 2025 | RAW 域图像处理全链综述 |
| | Niu & Zhang | 2025 | CNN 图像处理特刊导论 |
| | Fanous 等 | 2024 | 生物光子学"妥协-补偿"范式综述 |
| **神经 ISP (RAW→RGB)** | Tseng 等 (Neural Photo-Finishing) | 2022 | 可微商业照片精修流水线 |
| | Li 等 (RMFA-Net) | 2024 | 三通道拆分 + Retinex 色调映射 ISP |
| | Dagli (DiffuseRAW) | 2023 | 扩散模型端到端生成式 RAW ISP |
| **RAW 目标检测** | Chan 等 | 2025 | Bayer 数据汽车目标检测 (YOLOv4) |
| | Lu (BayerDetect) | 2023 | 谱频注意力 + 可变形卷积 Bayer 检测 |
| | Li 等 (AODRaw) | 2025 | 62 类 9 条件大规模 RAW 检测数据集 |
| | Guo 等 (Dark-ISP) | 2025 | 轻量 ISP 插件用于低光 RAW 检测 |
| **RAW 语义/实例分割** | Chen 等 (LIS) | 2023 | AWD+SCB+DSL 低光实例分割 |
| | Lu (RawSeg) | 2023 | 网格空间光谱注意力 Bayer 分割 |
| **RAW 关键点/深度/SLAM** | Lin 等 | 2025 | Bayer 卷积核关键点检测 |
| | Lin (硕士论文) | 2025 | 直接感知框架 (关键点+深度估计) |
| | Lu (VO) | 2023 | 无监督视觉里程计 (非直接 RAW 相关) |
| **RAW 适配器/高效调优** | Cui & Harada (RAW-Adapter) | 2025 | 输入级+模型级适配器 |
| | Huang 等 (Dr. RAW) | 2025 | 冻结骨干 + LoRA + SPP 高效调优 |
| **RAW 重建/恢复** | Li 等 (INF) | 2023 | 隐式神经函数 RAW 重建 |
| | Mildenhall 等 (RawNeRF) | 2022 | 噪声原始图像 HDR 视图合成 |
| | Ke 等 | 2024 | RAW/HDR 训练策略基准研究 |

### 1.2 按发表年份统计

| 年份 | 论文数 | 顶会/顶刊 |
|------|--------|----------|
| 2022 | 2 | CVPR, SIGGRAPH Asia |
| 2023 | 5 | CVPR, IJCV, IROS, ICDM |
| 2024 | 3 | CVPR Workshop, Light: S&A |
| 2025 | 10 | NeurIPS, CVPR, ICCV, IEEE Access, arXiv |

### 1.3 按发表场所统计

| 场所 | 论文数 |
|------|--------|
| CVPR | 3 |
| ICCV | 1 |
| NeurIPS | 1 |
| IJCV | 1 |
| IROS | 1 |
| ICDM | 1 |
| SIGGRAPH Asia / ACM TOG | 1 |
| IEEE Access | 1 |
| Light: Science & Applications | 1 |
| arXiv / Workshop / 硕士论文 / 期刊 | 6 |

---

## 2. 核心前沿 (Core Frontier)

### 2.1 RAW 域直接感知的性能优势

多篇文章从不同角度证明了 RAW 域感知相较于 sRGB 的系统性优势：

- **低光场景**：Chen 等 (2023) 在实例分割中证明 RAW-dark 比 sRGB-dark 高 3.5 AP（39.0 vs 35.5），14-bit 位深比 8-bit 在 sRGB-dark 上提升 3.2 AP、在 RAW-dark 上提升 3.5 AP。
- **多样化条件**：Li 等 (2025, CVPR) 在 AODRaw 数据集上证明 RAW→RAW 训练-测试（34.8 AP）优于 sRGB→sRGB（34.0 AP），跨域性能显著下降（sRGB→RAW 仅 21.2 AP）。
- **汽车感知**：Chan 等 (2025) 证明 Bayer 数据与 RGB 性能差异 < 1% mAP₀.₅，但可减少 3 倍传输数据量、降低 35% 功耗。

### 2.2 当前 SOTA 方法汇总

#### 目标检测

| 数据集 | 方法 | 骨干 | mAP | 年份 | 备注 |
|--------|------|------|-----|------|------|
| LOD | Dr. RAW | Swin-T (adapter) | 72.1 | 2025 | 冻结骨干，仅 29% 可调参数 |
| LOD | Dark-ISP | ResNet-50 | 70.4 | 2025 | 轻量 ISP 插件 (0.136 MB) |
| LOD | RAW-Adapter | ResNet-50 | 62.2 | 2025 | 输入+模型级适配器 |
| AODRaw | Li 等 (RAW预训练) | ConvNeXt-T | 34.8 | 2025 | 无 ISP 模块 |
| COCO (Bayer) | BayerDetect | ResNeXt-50 | 46.2 | 2023 | 谱频注意力 |
| KITTI (Bayer) | Chan 等 | YOLOv4 | 0.916 mAP₀.₅ | 2025 | Bayer Colour-Filled |

#### 语义分割

| 数据集 | 方法 | 骨干 | mIoU | 年份 | 备注 |
|--------|------|------|------|------|------|
| ADE20K RAW (dark) | Dr. RAW | Swin-T | 38.46 | 2025 | adapter 调优 |
| ADE20K RAW (dark) | RAW-Adapter | MIT-B5 | 41.82 | 2025 | 输入+模型级 |
| Cityscapes (Bayer) | RawSeg-Net | ResNet-50 | 80.3% | 2023 | 光谱频率注意力 |

#### 实例分割

| 数据集 | 方法 | 骨干 | AP | 年份 | 备注 |
|--------|------|------|-----|------|------|
| LIS | Chen 等 (LIS) | ResNet-50-FPN | 42.7 | 2023 | AWD+SCB+DSL |
| LIS | Dr. RAW | Swin-T | 41.2 | 2025 | adapter 调优 |

#### RAW→RGB 重建

| 数据集 | 方法 | PSNR (dB) | 年份 | 备注 |
|--------|------|-----------|------|------|
| SID (Sony ×100) | DiffuseRAW | 44.93 | 2023 | 扩散模型 |
| ELD (Sony ×100) | DiffuseRAW | 47.56 | 2023 | |
| MA Workshop 2022 | RMFA-Net | 25.1 | 2024 | 0.19 MB 参数 |
| NUS (Samsung) | INF | 61.48 | 2023 | 隐式神经函数 |

---

## 3. 技术路线分析

### 3.1 RAW → RGB 重建 (Neural ISP)

该方向研究如何用神经网络替代或模拟传统 ISP 流水线，将 RAW 数据转换为 RGB 图像。

**技术演进**：
1. **可微流水线建模** (Tseng 等, 2022)：将 Adobe Camera Raw 的 14 个模块分别用定制代理网络拟合，PSNR 比单一网络提升 20 dB。三类代理架构：Neural Pointwise (MLP)、Neural Areawise (3×3 卷积)、Differentiable Program (显式公式)。
2. **扩散模型 ISP** (Dagli, 2023)：微调 Stable Diffusion v1.5 直接处理 Bayer RAW，首个基于扩散模型的生成式 RAW ISP，在 SID 数据集上达到 SOTA。
3. **传感器感知 ISP** (Li 等, 2024)：RMFA-Net 提出三通道拆分模式（替代四通道，保留高频信息）、黑电平校正和基于 Retinex 的色调映射，仅 0.19 MB 参数即超越 SOTA +1 dB。

**关键洞察**：
- 分阶段/模块化设计优于端到端单一网络（Tseng 等, 2022）
- 扩散模型预训练先验对极低光场景有显著优势（Dagli, 2023）
- 针对 RAW 数据特性（黑电平、CFA 模式、不均匀曝光）的专门设计至关重要（Li 等, 2024）

### 3.2 RAW 域直接感知

该方向跳过 ISP，直接在 RAW/Bayer 数据上执行高层视觉任务。

**目标检测**：
- **BayerDetect** (Lu, 2023)：谱频注意力（DCT）、多尺度特征注意力、空间感知可变形卷积。COCO Bayer 上 46.2 AP，FPS 27.9。
- **Dark-ISP** (Guo 等, 2025, ICCV)：将 ISP 解构为线性（传感器校准）+ 非线性（多项式基调映射）模块 + Self-Boost 正则化。LOD 上 70.4 mAP，参数仅 0.136 MB。
- **AODRaw** (Li 等, 2025, CVPR)：建立 62 类 9 条件大规模 RAW 检测数据集，提出跨域知识蒸馏实现 RAW 域预训练。

**语义分割**：
- **RawSeg-Net** (Lu, 2023)：光谱频率注意力（DCT）+ 空间坐标注意力 + 多网格重采样。Cityscapes Bayer 上 80.3% mIoU，8.7 FPS（比其他方法快 1.5-5 倍）。

**实例分割**：
- **LIS** (Chen 等, 2023, IJCV)：AWD（自适应加权下采样）+ SCB（平滑导向卷积块）+ DSL（扰动抑制学习）。LIS 数据集上 42.7 AP，FPS 53.1（接近原始 Mask R-CNN）。

**关键点检测**：
- **Bayer 卷积核** (Lin 等, 2025)：基于恒定色差理论设计 4×4 卷积核（仅 4 个独立参数），首个面向 Bayer 图像的关键点检测方法。HPatches 上重复率 68.02%（超 ALIKED 66.70%），单应性估计 MHA@5 74.17%（最优）。

**深度估计**：
- **BayerDepth** (Lin, 2025)：监督分支（频率域知识嵌入 + DCT）+ 自监督分支（教师-学生框架 + Bayer 通道对齐 BCA）。相比 RGB 节省 33-40% GPU 内存，性能接近 RGB。

### 3.3 RAW 适配器与高效调优

该方向研究如何将 sRGB 预训练模型高效迁移到 RAW 域。

**RAW-Adapter** (Cui & Harada, 2025)：
- 输入级适配器：QAL（查询自适应学习预测 ISP 参数）+ 增益去噪 + 白平衡/CCM + NILUT（神经隐式 LUT）
- 模型级适配器：从 ISP 各阶段提取特征与骨干网络融合
- 总参数仅 0.2-0.8M，在 PASCAL RAW 三种光照条件下均达 SOTA

**Dr. RAW** (Huang 等, 2025, NeurIPS)：
- 预处理模块：传感器映射块 + 光照映射块 + 重马赛克块（简单门控机制）
- 高效调优：传感器先验提示（SPP）+ 任务特定 LoRA，仅 ~2% 骨干参数需训练
- 在 4 个任务（检测、分割、实例分割、姿态估计）9 个数据集上均达 SOTA
- 零样本传感器泛化：训练于 Nikon D3200，迁移到 iPhone X 和 Samsung 分别达 88.3/88.8 mAP

### 3.4 RAW 重建与恢复

**隐式神经函数 RAW 重建** (Li 等, 2023, CVPR)：
- 将 RAW 重建重新定义为隐式函数映射：(坐标; sRGB值) → RAW值
- 双分支 SIREN 架构（像素值映射 + 空间超分辨率）
- 比 SOTA（CAM）平均提升超过 10 dB PSNR

**RawNeRF** (Mildenhall 等, 2022, CVPR)：
- 直接在线性 HDR 原始数据上训练 NeRF
- 将 MLP 颜色激活从 sigmoid 改为指数函数
- 对色调映射敏感的加权 L2 损失（等价于对数色调映射下的相对 MSE）
- 可变曝光训练处理极高动态范围场景
- 同时执行去噪和新视角合成，超越专门的去噪器

**训练策略基准** (Ke 等, 2024, CVPR Workshop)：
- 系统对比 4 种像素编码（Linear、μ-law、PQ、PU21）× 2 种损失策略
- **核心结论**：感知编码（PU21、PQ 或 μ-law）比 Linear-L1 提升 2-9 dB
- 三种感知编码间无统计显著性差异
- 在线性空间使用感知损失函数效果较差

---

## 4. 数据集与基准

### 4.1 RAW 数据集汇总

| 数据集 | 任务 | 图像数 | 类别 | 条件 | 传感器 | 年份 |
|--------|------|--------|------|------|--------|------|
| **AODRaw** | 检测 | 7,785 | 62 | 9 | Sony A7M4 | 2025 |
| **RAOD** | 检测 | 25,207 | 6 | 2 | - | 2025 |
| **LOD** | 检测 | 2,230 | 8 | 2 | Canon EOS 5D Mark IV | 2023 |
| **PASCAL RAW** | 检测 | 4,259 | 3 | 1 | Nikon D3200 | 2025 |
| **LIS** | 实例分割 | 2,230 | 8 | 2 | Canon EOS 5D Mark IV | 2023 |
| **ADE20K RAW** | 语义分割 | 27,574 | - | 3 | 合成 (InvISP) | 2025 |
| **SID** | 低光增强 | 2,697 | - | - | Sony α7SII 等 | 2018 |
| **ELD** | 低光去噪 | 60 | - | - | SonyA7S2 等 | 2021 |
| **MA Workshop 2022** | RAW→RGB | - | - | - | Sony IMX486 + Fujifilm GFX100 | 2022 |
| **Cityscapes (Bayer)** | 分割 | 5,000 | 19 | 1 | 模拟 RGGB | 2023 |
| **ExLPose** | 姿态估计 | - | - | 4 | - | 2025 |

### 4.2 合成 RAW 数据方法

由于真实 RAW 标注数据稀缺，多种合成方法被提出：
1. **Unprocessing** (Brooks 等, 2019)：反转 ISP 变换从 sRGB 恢复 RAW
2. **物理噪声模型** (Wei 等, 2020/2021)：泊松-高斯模型 + 带状噪声 + 量化噪声
3. **ImageNet-RAW** (Li 等, 2025)：从 ImageNet-1K 合成 16-bit RAW + 随机亮度/噪声增强

---

## 5. 核心技术主题

### 5.1 RAW 数据特性与处理策略

| 特性 | 挑战 | 解决方案 | 代表论文 |
|------|------|---------|---------|
| **Bayer CFA 模式** | 通道间不连续、采样率差异 | Bayer 专用卷积核、三通道拆分、四通道打包 | Lin 等, Li 等 (RMFA-Net) |
| **高位深** | 与 8-bit 预训练不兼容 | 感知编码 (PU21/PQ/μ-law)、gamma 校正 | Ke 等, Li 等 (AODRaw) |
| **黑电平** | 暗场景色彩偏移 | 归一化前减去黑电平 | Li 等 (RMFA-Net) |
| **传感器差异** | 跨相机域差距 | 传感器映射块、零样本泛化 | Huang 等 (Dr. RAW) |
| **噪声分布** | 非高斯、异方差 | 物理噪声模型、扩散模型先验 | Wei 等, Dagli (DiffuseRAW) |
| **不均匀曝光** | 多对一色调映射 | Retinex 理论分解、可变曝光训练 | Li 等 (RMFA-Net), Mildenhall 等 (RawNeRF) |

### 5.2 注意力机制在 RAW 处理中的角色

| 注意力类型 | 作用 | 论文 |
|-----------|------|------|
| **谱频注意力** (DCT) | 恢复光波长信息、选择频率响应 | Lu (BayerDetect, RawSeg) |
| **空间坐标注意力** | 提取连续分割边界、空间依赖 | Lu (RawSeg) |
| **通道+空间注意力** | 抑制噪声、增强特征 | Li 等 (RMFA-Net) |
| **全局+局部注意力** | 内容感知线性变换 | Guo 等 (Dark-ISP) |
| **查询自适应注意力** | 预测 ISP 参数 | Cui & Harada (RAW-Adapter) |

### 5.3 参数高效调优策略

| 方法 | 可调参数比例 | 核心机制 | 论文 |
|------|------------|---------|------|
| Dr. RAW | ~2% 骨干 | SPP + LoRA + 冻结骨干 | Huang 等 (2025) |
| RAW-Adapter | 0.2-0.8M 总参数 | 输入级 + 模型级适配器 | Cui & Harada (2025) |
| Dark-ISP | 0.136 MB | 线性+非线性 ISP 插件 | Guo 等 (2025) |
| SCB (重参数化) | 推理零额外成本 | 训练时辅助分支，推理时合并 | Chen 等 (2023) |

---

## 6. 方法论演进时间线

```
2018  SID (Chen 等) — UNet 替代传统 ISP，低光 RAW→sRGB
  ↓
2019  Unprocessing (Brooks 等) — 反转 ISP 从 sRGB 生成 RAW
  ↓
2020  物理噪声模型 (Wei 等) — 泊松-高斯+带状+量化噪声
  ↓
2022  RawNeRF (Mildenhall 等, CVPR) — 噪声原始图像 HDR NeRF
  ↓    Neural Photo-Finishing (Tseng 等, SIGGRAPH Asia) — 可微商业 ISP
  ↓
2023  BayerDetect (Lu, IROS) — 首个 Bayer 端到端检测
  ↓    RawSeg (Lu, ICDM) — 首个 Bayer 语义分割
  ↓    LIS (Chen 等, IJCV) — AWD+SCB+DSL 低光实例分割
  ↓    DiffuseRAW (Dagli) — 扩散模型 RAW ISP
  ↓    INF (Li 等, CVPR) — 隐式神经函数 RAW 重建
  ↓
2024  Ke 等 (CVPR Workshop) — RAW/HDR 训练策略基准
  ↓    RMFA-Net (Li 等) — 三通道拆分 + Retinex ISP
  ↓
2025  Dr. RAW (Huang 等, NeurIPS) — 冻结骨干+LoRA+预处理的高效框架
  ↓    Dark-ISP (Guo 等, ICCV) — 轻量 ISP 插件
  ↓    RAW-Adapter (Cui & Harada) — 输入+模型级适配器
  ↓    AODRaw (Li 等, CVPR) — 62 类 9 条件 RAW 检测数据集
  ↓    Bayer 关键点检测 (Lin 等) — Bayer 卷积核
  ↓    直接感知 (Lin, 硕士论文) — 关键点+深度估计统一框架
  ↓    综述 (邹云昊等) — RAW 域图像处理全链综述
```

---

## 7. 开放问题与未来方向

### 7.1 数据层面
- **RAW 数据集规模与多样性仍不足**：AODRaw (7,785 张, 62 类) 虽为最大，但远不及 sRGB 数据集（COCO 33万张、ImageNet 128万张）的规模
- **跨相机泛化**：不同传感器色彩响应差异大，Dr. RAW 的零样本迁移是初步尝试
- **合成 RAW 数据质量**：unprocessing + 物理噪声模型已被验证有效，但与真实 RAW 仍有域差距

### 7.2 方法层面
- **RAW 域基础模型**：Dr. RAW 提出 RAW 多任务基础模型的展望——共享骨干 + 多解码器
- **扩散模型在 RAW 域的潜力**：DiffuseRAW 证明了可行性，但训练成本高、推理慢
- **自监督/无监督 RAW 学习**：DSL (Chen 等) 和 Noise2Noise 思路可扩展
- **视频 RAW 处理**：当前方法大多针对单帧，时序一致性是重要方向

### 7.3 应用层面
- **自动驾驶**：Chan 等 (2025) 证明 Bayer 数据可减少 3 倍带宽、降低 35% 功耗
- **机器人视觉**：Lin (2025) 的直接感知框架证明 ISP-free 机器人视觉可行
- **计算摄影**：Neural Photo-Finishing 和 RawNeRF 展示了 RAW 域创意应用的潜力
- **医学/生物成像**：Fanous 等 (2024) 的"妥协-补偿"范式可迁移到 RAW 处理

### 7.4 训练策略
- **感知编码是必须的**：Ke 等 (2024) 证明 PU21/PQ/μ-law 编码比 Linear-L1 提升 2-9 dB
- **跨域知识蒸馏**：Li 等 (2025) 证明 sRGB→RAW 蒸馏有效，但对不利条件的鲁棒性仍需增强
- **RAW 域预训练**：Dr. RAW 在 ADE20K RAW 上预训练带来显著提升，即使数据集较小

---

## 8. 论文间关系图

### 8.1 技术传承关系

```
SID (2018) ────→ DiffuseRAW (2023) ──→ 扩散模型 RAW ISP
    │
    └──→ RawNeRF (2022) ──→ HDR NeRF

Unprocessing (2019) ──→ LIS 合成流水线 (2023)
    │                    └──→ AODRaw 合成 (2025)
    │
    └──→ ImageNet-RAW 合成 (2025)

Mask R-CNN ────→ LIS (Chen 等, 2023) ──→ AWD+SCB+DSL
    │
    └──→ Dr. RAW (2025) ──→ 适配器调优

YOLOv4 ────→ Chan 等 (2025) ──→ Bayer 汽车检测
    │
Sparse RCNN ──→ BayerDetect (Lu, 2023) ──→ 谱频注意力

ALIKED ─────→ Lin 等 (2025) ──→ Bayer 关键点检测
                    │
                    └──→ BayerDepth (Lin, 2025) ──→ 直接感知框架
```

### 8.2 共享数据集

- **LOD 数据集**：被 Dark-ISP、RAW-Adapter、Dr. RAW、AODRaw 等使用
- **LIS 数据集**：被 Chen 等 (2023)、Dr. RAW 使用
- **PASCAL RAW**：被 RAW-Adapter、Dr. RAW 使用
- **SID 数据集**：被 DiffuseRAW、Ke 等使用
- **ADE20K RAW**：被 RAW-Adapter、Dr. RAW 使用

---

## 9. 关键数值与基准汇总

### 9.1 LOD 数据集目标检测 mAP 对比

| 方法 | 骨干 | mAP | 可调参数 | 年份 |
|------|------|-----|---------|------|
| Dr. RAW | Swin-T (adapter) | **72.1** | 20.51M (42.9%) | 2025 |
| Dark-ISP | ResNet-50 | 70.4 | ~0.136 MB ISP | 2025 |
| Direct RAW (fully-tuned) | Swin-T | 67.2 | 100% | 2025 |
| Dirty-Pixel | ResNet-50 | 61.6 | 100% | 2025 |
| RAW-Adapter | ResNet-50 | 62.2 | ~0.8M | 2025 |
| DNF | ResNet-50 | 58.8 | - | 2025 |
| Demosaicing | ResNet-50 | 58.5 | - | 2025 |
| SID | ResNet-50 | 49.1 | 11.99M | 2018 |

### 9.2 RAW 域 vs sRGB 域性能对比

| 任务 | 数据集 | RAW | sRGB | 差异 | 来源 |
|------|--------|-----|------|------|------|
| 实例分割 | LIS (低光) | 39.0 AP | 35.5 AP | +3.5 | Chen 等 (2023) |
| 目标检测 | AODRaw | 34.8 AP | 34.0 AP | +0.8 | Li 等 (2025) |
| 目标检测 | KITTI (Bayer) | 0.916 mAP₀.₅ | 0.919 mAP₀.₅ | -0.3% | Chan 等 (2025) |
| 语义分割 | Cityscapes | 80.3% mIoU | 81.0% mIoU | -0.7% | Lu (2023) |

### 9.3 参数效率对比

| 方法 | 总参数 | 可调参数 | 性能 | 参数效率 |
|------|--------|---------|------|---------|
| Dr. RAW | 47.74M | 20.51M (42.9%) | 72.1 mAP (LOD) | 最高效 |
| Dark-ISP | - | 0.136 MB | 70.4 mAP (LOD) | 极轻量 |
| RAW-Adapter | ~45M | 0.2-0.8M | 62.2 mAP (LOD) | 轻量适配器 |
| RMFA-Net | 0.19 MB | 0.19 MB | 25.1 dB PSNR | 极轻量 ISP |
| SCB | 基线+0 | 推理 0 | +0.6 AP (LIS) | 零额外推理成本 |

---

## 10. Recommended Next Steps

1. **知识库建设**：将 21 篇论文添加到 Paper KB，建立可检索的知识图谱
2. **研究缺口分析**：
   - RAW 域视频处理（时序一致性）
   - RAW 域多模态融合（RAW + LiDAR/ToF/事件相机）
   - RAW 域自监督/半监督学习
   - RAW 域基础模型（多任务统一）
3. **实验方向**：
   - 复现 Dr. RAW 或 RAW-Adapter 的核心方法
   - 在 AODRaw 数据集上验证新方法
   - 探索扩散模型在 RAW 域检测/分割中的应用
4. **综述论文撰写**：基于本调研报告，可进一步撰写 RAW2Perception 方向的综述论文

---

## KB Impact

- **Papers surveyed**: 21 (from raw/user-docs/)
- **Summary notes read**: 19 (from raw/user-docs/summary_notes/)
- **Datasets catalogued**: 11+
- **SOTA benchmarks compiled**: 检测(6), 分割(3), 实例分割(2), RAW→RGB(4), 关键点(1)
- **Research gaps identified**: 4 major directions

---

*This survey report was generated on 2026-08-17 based on 21 paper PDFs and 19 pre-existing summary notes in the raw/user-docs/ folder.*
