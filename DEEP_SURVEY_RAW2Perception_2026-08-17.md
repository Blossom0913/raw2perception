# Deep Survey: RAW 图像处理用于视觉感知 (RAW2Perception)

**Date**: 2026-08-17
**Corpus**: 43 篇论文 (含 22 篇新增)
**Research Direction**: 从相机 RAW 传感器数据直接进行视觉感知任务

---

## Executive Summary

本调研报告系统梳理了 43 篇关于 RAW 图像处理与视觉感知的论文，覆盖从基础神经 ISP（RAW→RGB 重建）、低光增强、目标检测、语义/实例分割、关键点检测与深度估计、NeRF/3DGS 视图合成、扩散模型图像恢复、RAW 域视频超分辨率、事件-RAW 多模态融合、跨传感器 RAW 翻译到训练策略与适配器方法的完整技术链。新增 22 篇论文将调研范围从原始 21 篇扩展至六大新兴子方向：(1) 基础 RAW 处理范式（SID、Unprocessing、CIE XYZ Net）；(2) RAW 域检测的频域/物理引导新方法（SFAE、RAM、ReRAW、RAWild、RAWDet-7、FreqAdapt）；(3) RAW 域扩散模型恢复（RDDM、R3、MambaRaw）；(4) RAW 域 3D 重建与新视角合成（HDRSplat、LE3D、Dark3R）；(5) RAW 域多模态融合（NEC-Diff）；(6) RAW 域跨传感器翻译与视频处理（MERIT、RawVSR）。核心趋势包括：RAW 域直接感知在低光/复杂环境下显著优于 sRGB；轻量级 ISP 插件与适配器方法使预训练模型高效迁移；扩散模型与状态空间模型为 RAW 恢复带来新范式；3DGS 从 RAW 重建实现 30-4000 倍加速；物理引导与频域分解成为跨传感器泛化的新路径。

---

## 1. 论文分类总览

### 1.1 按研究任务分类

| 任务类别 | 论文 | 年份 | 核心贡献 |
|---------|------|------|---------|
| **综述/编辑文章** | 邹云昊等 | 2025 | RAW 域图像处理全链综述 |
| | Niu & Zhang | 2025 | CNN 图像处理特刊导论 |
| | Fanous 等 | 2024 | 生物光子学"妥协-补偿"范式综述 |
| **基础 RAW 处理范式** | Chen 等 (SID) | 2018 | U-Net 端到端 RAW→sRGB，SID 数据集 |
| | Brooks 等 (Unprocessing) | 2019 | 反转 ISP 从 sRGB 合成 RAW |
| | Afifi 等 (CIE XYZ Net) | 2020 | 设备无关线性空间 unprocess |
| **神经 ISP (RAW→RGB)** | Tseng 等 (Neural Photo-Finishing) | 2022 | 可微商业照片精修流水线 |
| | Li 等 (RMFA-Net) | 2024 | 三通道拆分 + Retinex 色调映射 ISP |
| | Dagli (DiffuseRAW) | 2023 | 扩散模型端到端生成式 RAW ISP |
| **RAW 目标检测** | Chan 等 | 2025 | Bayer 数据汽车目标检测 (YOLOv4) |
| | Lu (BayerDetect) | 2023 | 谱频注意力 + 可变形卷积 Bayer 检测 |
| | Li 等 (AODRaw) | 2025 | 62 类 9 条件大规模 RAW 检测数据集 |
| | Guo 等 (Dark-ISP) | 2025 | 轻量 ISP 插件用于低光 RAW 检测 |
| | Ljungbergh 等 (Raw or Cooked?) | 2023 | 可学习 Yeo-Johnson 变换 |
| | Morawski 等 (GenISP) | 2022 | 神经 ISP 用于机器认知 |
| | Li 等 (Rho-Vision) | 2024 | CycleR2R unpaired simRAW 生成 |
| | Ye 等 (SFAE) | 2025 | 频率带分解 + 跨域注意力 |
| | Gamrian 等 (RAM) | 2025 | 并行 ISP 仿人类视觉 |
| | Berdan 等 (ReRAW) | 2025 | RGB→RAW 分层采样转换 |
| | Liu 等 (RAWild) | 2026 | 物理引导 Bezier 曲线 + Bilateral Grid |
| | Fatima 等 (RAWDet-7) | 2026 | 多场景基准 (5 传感器 7 类别) |
| | Li 等 (FreqAdapt) | 2026 | 傅里叶域 ISP 分离 |
| **RAW 语义/实例分割** | Chen 等 (LIS) | 2023 | AWD+SCB+DSL 低光实例分割 |
| | Lu (RawSeg) | 2023 | 网格空间光谱注意力 Bayer 分割 |
| **RAW 关键点/深度/SLAM** | Lin 等 | 2025 | Bayer 卷积核关键点检测 |
| | Lin (硕士论文) | 2025 | 直接感知框架 (关键点+深度估计) |
| | Lu (VO) | 2023 | 无监督视觉里程计 |
| | Guo 等 (Dark3R) | 2026 | SNR<-4dB 条件下 RAW SfM |
| **RAW 适配器/高效调优** | Cui & Harada (RAW-Adapter) | 2025 | 输入级+模型级适配器 |
| | Huang 等 (Dr. RAW) | 2025 | 冻结骨干 + LoRA + SPP 高效调优 |
| **RAW 重建/恢复** | Li 等 (INF) | 2023 | 隐式神经函数 RAW 重建 |
| | Mildenhall 等 (RawNeRF) | 2022 | 噪声原始图像 HDR 视图合成 |
| | Ke 等 | 2024 | RAW/HDR 训练策略基准研究 |
| | Chen 等 (RDDM) | 2025 | RAW 域扩散模型恢复 |
| | Rothschild 等 (R3) | 2025 | Bayer 域去雨 |
| | Li 等 (MambaRaw) | 2026 | 选择性状态空间 4K RAW 重建 |
| | Majee 等 (DRIFT) | 2026 | 统一恢复+ISP+色调映射 |
| **RAW 3D 重建/新视角合成** | Mildenhall 等 (RawNeRF) | 2022 | 噪声原始图像 HDR NeRF |
| | HDRSplat | 2024 | 首个 RAW 3DGS |
| | LE3D | 2024 | RAW HDR 3DGS |
| **RAW 多模态融合** | Liu 等 (NEC-Diff) | 2026 | 事件-RAW 互补扩散 |
| **RAW 跨传感器翻译** | Huang 等 (MERIT) | 2026 | 多域 RAW-to-RAW 翻译 |
| **RAW 视频处理** | Liu 等 (RawVSR) | 2020 | 首个 RAW 视频超分辨率 |

### 1.2 按发表年份统计

| 年份 | 论文数 | 顶会/顶刊 |
|------|--------|----------|
| 2018 | 1 | CVPR |
| 2019 | 1 | CVPR |
| 2020 | 2 | IEEE TIP, arXiv |
| 2022 | 3 | CVPR, SIGGRAPH Asia, CVPR Workshop |
| 2023 | 6 | CVPR, IJCV, IROS, ICDM, SCIA, CVPR Workshop |
| 2024 | 4 | CVPR Workshop, IEEE TPAMI, arXiv (×2) |
| 2025 | 14 | NeurIPS, CVPR (×3), ICCV, IEEE Access, arXiv (×7), Light: S&A |
| 2026 | 12 | CVPR (×4), ECCV, arXiv (×7) |

### 1.3 按发表场所统计

| 场所 | 论文数 |
|------|--------|
| CVPR | 9 |
| ICCV | 1 |
| ECCV | 1 |
| NeurIPS | 1 |
| IJCV | 1 |
| IROS | 1 |
| ICDM | 1 |
| SCIA | 1 |
| IEEE TPAMI | 1 |
| IEEE TIP | 1 |
| SIGGRAPH Asia / ACM TOG | 1 |
| IEEE Access | 1 |
| Light: Science & Applications | 1 |
| arXiv / Workshop / 硕士论文 / 期刊 | 12 |

---

## 2. 核心前沿 (Core Frontier)

### 2.1 RAW 域直接感知的性能优势

多篇文章从不同角度证明了 RAW 域感知相较于 sRGB 的系统性优势：

- **低光场景**：Chen 等 (2023) 在实例分割中证明 RAW-dark 比 sRGB-dark 高 3.5 AP（39.0 vs 35.5），14-bit 位深比 8-bit 在 sRGB-dark 上提升 3.2 AP、在 RAW-dark 上提升 3.5 AP。
- **多样化条件**：Li 等 (2025, CVPR) 在 AODRaw 数据集上证明 RAW→RAW 训练-测试（34.8 AP）优于 sRGB→sRGB（34.0 AP），跨域性能显著下降（sRGB→RAW 仅 21.2 AP）。
- **汽车感知**：Chan 等 (2025) 证明 Bayer 数据与 RGB 性能差异 < 1% mAP₀.₅，但可减少 3 倍传输数据量、降低 35% 功耗。
- **跨传感器泛化**：Liu 等 (2026, RAWild) 通过物理引导 Bezier 曲线实现传感器无关检测，Multi-RAW mAP 35.28（vs Dr.RAW 25.72），推理仅 10.70ms。
- **极端低光**：Guo 等 (2026, Dark3R) 证明在 SNR < -4dB 条件下仍可从 RAW 数据进行 SfM，ATE 0.050。
- **多场景覆盖**：Fatima 等 (2026, RAWDet-7) 证明 4-bit RAW 配合 log+gamma 编码即可匹配 sRGB 检测性能。

### 2.2 当前 SOTA 方法汇总

#### 目标检测

| 数据集 | 方法 | 骨干 | mAP | 年份 | 备注 |
|--------|------|------|-----|------|------|
| LOD | Dr. RAW | Swin-T (adapter) | 72.1 | 2025 | 冻结骨干，仅 29% 可调参数 |
| LOD | Dark-ISP | ResNet-50 | 70.4 | 2025 | 轻量 ISP 插件 (0.136 MB) |
| LOD | SFAE | - | 39.7 | 2025 | 仅 0.04M 参数，频率带分解 |
| LOD | RAW-Adapter | ResNet-50 | 62.2 | 2025 | 输入+模型级适配器 |
| LOD-Dark | FreqAdapt | - | 27.8 | 2026 | 傅里叶域 ISP 分离 |
| AODRaw | Li 等 (RAW预训练) | ConvNeXt-T | 34.8 | 2025 | 无 ISP 模块 |
| PASCALRAW | Raw or Cooked? | - | 52.6 AP | 2023 | Yeo-Johnson 变换 |
| PASCALRAW | ReRAW (pretrain) | - | 52.6 mAP | 2025 | RGB→RAW 预训练 |
| PASCALRAW | GenISP | - | 47.0 AP50 (cross-sensor) | 2022 | 0.12M 参数 |
| Multi-RAW | RAWild | - | 35.28 | 2026 | 传感器无关，10.70ms |
| ROD-Night | RAM | - | 44.5 | 2025 | +0.54M 参数 |
| COCO (Bayer) | BayerDetect | ResNeXt-50 | 46.2 | 2023 | 谱频注意力 |
| KITTI (Bayer) | Chan 等 | YOLOv4 | 0.916 mAP₀.₅ | 2025 | Bayer Colour-Filled |
| RAWDet-7 | RAWDet-7 (4-bit) | - | matches sRGB | 2026 | 5 传感器 7 类别 |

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
| SID (Sony) | SID (Chen 等) | 28.88 | 2018 | U-Net 基线 |
| DND (raw) | Unprocessing | 48.89 | 2019 | |
| MA Workshop 2022 | RMFA-Net | 25.1 | 2024 | 0.19 MB 参数 |
| NUS (Samsung) | INF | 61.48 | 2023 | 隐式神经函数 |
| DIV2K-Val | RDDM | 23.74 | 2025 | 1-step 推理 |
| RAW-RAIN | R3 | 47.87 | 2025 | Bayer 去雨 |
| RAW-RAIN (sRGB) | R3 (sRGB) | 46.88 | 2025 | 对比基线 |
| Multi-frame | DRIFT | 37.49 | 2026 | 统一框架 |
| 4K RAW | MambaRaw | +1.2-1.4 dB | 2026 | 选择性状态空间 |

#### 3D 重建/新视角合成

| 数据集 | 方法 | PSNR (dB) | 年份 | 备注 |
|--------|------|-----------|------|------|
| RawNeRF 场景 | RawNeRF | - | 2022 | HDR NeRF 基线 |
| RAW 3DGS 场景 | HDRSplat | 30.07 | 2024 | 30x 快于 RawNeRF, 120+ fps |
| RAW HDR 场景 | LE3D | 61.08 (raw) | 2024 | 4000x 快渲染 |
| 低光 SfM | Dark3R | ATE 0.050 | 2026 | SNR < -4dB |

#### 多模态融合

| 数据集 | 方法 | PSNR (dB) | 年份 | 备注 |
|--------|------|-----------|------|------|
| REAL (real) | NEC-Diff | 24.51 | 2026 | 事件-RAW 互补 |

#### 跨传感器翻译

| 数据集 | 方法 | PSNR 提升 | 年份 | 备注 |
|--------|------|-----------|------|------|
| 多传感器对 | MERIT | +5.56 dB | 2026 | 单模型全传感器对，80% 训练缩减 |

---

## 3. 技术路线分析

### 3.1 RAW → RGB 重建 (Neural ISP)

该方向研究如何用神经网络替代或模拟传统 ISP 流水线，将 RAW 数据转换为 RGB 图像。

**技术演进**：
1. **端到端 U-Net** (Chen 等, 2018, SID)：开创性工作，U-Net 直接在 Bayer RAW 上训练，SID 数据集（5094 张，Sony a7S II + Fuji X-T2）成为后续所有工作的标准基准。
2. **反转 ISP 合成** (Brooks 等, 2019)：将 sRGB 反转为 RAW 用于去噪训练，DND 数据集 PSNR 48.89，成为合成 RAW 数据的标准方法。
3. **设备无关空间** (Afifi 等, 2020, CIE XYZ Net)：将 sRGB unprocess 到 CIE XYZ 设备无关线性空间，仅 2.7M 参数。
4. **可微流水线建模** (Tseng 等, 2022)：将 Adobe Camera Raw 的 14 个模块分别用定制代理网络拟合，PSNR 比单一网络提升 20 dB。三类代理架构：Neural Pointwise (MLP)、Neural Areawise (3×3 卷积)、Differentiable Program (显式公式)。
5. **扩散模型 ISP** (Dagli, 2023)：微调 Stable Diffusion v1.5 直接处理 Bayer RAW，首个基于扩散模型的生成式 RAW ISP，在 SID 数据集上达到 SOTA。
6. **传感器感知 ISP** (Li 等, 2024)：RMFA-Net 提出三通道拆分模式（替代四通道，保留高频信息）、黑电平校正和基于 Retinex 的色调映射，仅 0.19 MB 参数即超越 SOTA +1 dB。
7. **选择性状态空间** (Li 等, 2026, MambaRaw, ECCV)：将 Mamba 架构引入 4K RAW 重建，选择性状态空间建模长程依赖，+1.2-1.4 dB PSNR，9% 延迟降低。
8. **统一恢复框架** (Majee 等, 2026, DRIFT, CVPR)：统一恢复+ISP+色调映射三任务，对抗感知损失，PSNR 37.49（多帧去噪），在 Samsung S24 上验证。

**关键洞察**：
- 分阶段/模块化设计优于端到端单一网络（Tseng 等, 2022）
- 扩散模型预训练先验对极低光场景有显著优势（Dagli, 2023）
- 针对 RAW 数据特性（黑电平、CFA 模式、不均匀曝光）的专门设计至关重要（Li 等, 2024）
- 状态空间模型（Mamba）在 4K RAW 重建中兼具性能与效率优势（Li 等, 2026）
- 统一框架可同时解决恢复、ISP 和色调映射，降低系统复杂度（Majee 等, 2026）

### 3.2 RAW 域直接感知

该方向跳过 ISP，直接在 RAW/Bayer 数据上执行高层视觉任务。

**目标检测**：
- **BayerDetect** (Lu, 2023)：谱频注意力（DCT）、多尺度特征注意力、空间感知可变形卷积。COCO Bayer 上 46.2 AP，FPS 27.9。
- **Dark-ISP** (Guo 等, 2025, ICCV)：将 ISP 解构为线性（传感器校准）+ 非线性（多项式基调映射）模块 + Self-Boost 正则化。LOD 上 70.4 mAP，参数仅 0.136 MB。
- **AODRaw** (Li 等, 2025, CVPR)：建立 62 类 9 条件大规模 RAW 检测数据集，提出跨域知识蒸馏实现 RAW 域预训练。
- **Raw or Cooked?** (Ljungbergh 等, 2023, SCIA)：提出可学习 Yeo-Johnson 变换替代固定 ISP，PASCALRAW 上 AP 52.6（vs RGB 50.5），首次系统证明 RAW 域检测的系统性优势。
- **GenISP** (Morawski 等, 2022, CVPR Workshop)：神经 ISP 用于机器认知，仅 0.12M 参数，跨传感器 AP50 47.0%，为轻量 ISP 前处理范式奠定基础。
- **Rho-Vision** (Li 等, 2024, IEEE TPAMI)：CycleR2R unpaired simRAW 生成，无需配对数据，RAW 域 YOLOv3 检测。
- **SFAE** (Ye 等, 2025)：频率带分解 + 跨域注意力，LOD mAP 39.7，仅 0.04M 参数，为最轻量 RAW 检测方法。
- **RAM** (Gamrian 等, 2025)：仿人类视觉的并行 ISP 处理，ROD-Night mAP 44.5，+0.54M 参数。
- **ReRAW** (Berdan 等, 2025, CVPR)：RGB→RAW 转换通过分层采样，PASCALRAW mAP 52.6（预训练），PSNR 41.0（重建）。
- **RAWild** (Liu 等, 2026)：物理引导 Bezier 曲线 + Bilateral Grid 实现传感器无关检测，Multi-RAW mAP 35.28（vs Dr.RAW 25.72），推理仅 10.70ms。
- **RAWDet-7** (Fatima 等, 2026)：多场景基准（25K 训练 + 7.6K 测试，5 传感器 7 类别），证明 4-bit RAW 配合 log+gamma 编码即可匹配 sRGB 性能。
- **FreqAdapt** (Li 等, 2026)：傅里叶域 ISP 分离（幅度 vs 相位），LOD-Dark mAP 27.8，即插即用、轻量化。

**语义分割**：
- **RawSeg-Net** (Lu, 2023)：光谱频率注意力（DCT）+ 空间坐标注意力 + 多网格重采样。Cityscapes Bayer 上 80.3% mIoU，8.7 FPS（比其他方法快 1.5-5 倍）。

**实例分割**：
- **LIS** (Chen 等, 2023, IJCV)：AWD（自适应加权下采样）+ SCB（平滑导向卷积块）+ DSL（扰动抑制学习）。LIS 数据集上 42.7 AP，FPS 53.1（接近原始 Mask R-CNN）。

**关键点检测**：
- **Bayer 卷积核** (Lin 等, 2025)：基于恒定色差理论设计 4×4 卷积核（仅 4 个独立参数），首个面向 Bayer 图像的关键点检测方法。HPatches 上重复率 68.02%（超 ALIKED 66.70%），单应性估计 MHA@5 74.17%（最优）。

**深度估计 / SLAM**：
- **BayerDepth** (Lin, 2025)：监督分支（频率域知识嵌入 + DCT）+ 自监督分支（教师-学生框架 + Bayer 通道对齐 BCA）。相比 RGB 节省 33-40% GPU 内存，性能接近 RGB。
- **Dark3R** (Guo 等, 2026, CVPR)：从 SNR < -4dB 的 RAW 数据进行 SfM，教师-学生框架继承自 MASt3R，ATE 0.050，新构建 42K 低光 RAW 数据集。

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

### 3.4 RAW 重建与隐式表示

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

### 3.5 RAW 域图像恢复与扩散模型

该方向将扩散模型和新型架构引入 RAW 域图像恢复，涵盖去噪、去雨、超分辨率等任务。

**RDDM** (Chen 等, 2025)：
- 首个 RAW 域扩散模型恢复框架，将扩散模型从 sRGB 域扩展到 RAW 域
- DIV2K-Val PSNR 23.74（1-step 推理），大幅降低扩散模型的推理开销
- 提出 CMB-LoRA（跨模态基线 LoRA）实现跨传感器迁移，无需重新训练整个模型

**R3: Bayer 域去雨** (Rothschild 等, 2025)：
- 首个 Bayer 域去雨基准，构建 RAW-RAIN 数据集
- 证明 Bayer 域去雨优于 sRGB 域：PSNR 47.87 vs 46.88
- 提出 ICS（Inter-Channel Spatial）指标专门评估 Bayer 通道间一致性
- 核心洞察：在 ISP 前去除雨滴可避免 ISP 放大伪影，保留更多物理信息

**MambaRaw** (Li 等, 2026, ECCV)：
- 将选择性状态空间模型（Mamba）引入 4K RAW 重建
- 相比 Transformer 方法 +1.2-1.4 dB PSNR，同时 9% 延迟降低
- 选择性扫描机制天然适配 RAW 数据的空间长程依赖
- 为高分辨率 RAW 处理提供了线性复杂度的新范式

**DRIFT** (Majee 等, 2026, CVPR)：
- 统一恢复 + ISP + 色调映射三任务于单一框架
- 对抗感知损失（Adversarial Perceptual Loss）提升视觉质量
- PSNR 37.49（多帧去噪），在 Samsung S24 移动端验证
- 证明统一框架优于分阶段 pipeline

**关键洞察**：
- 扩散模型在 RAW 域恢复中具有强大先验，但推理效率是瓶颈（RDDM 的 1-step 推理是重要进展）
- RAW 域恢复优于 sRGB 域恢复，因为 ISP 前操作可避免信息丢失（R3 证明 +0.99 dB）
- 状态空间模型为高分辨率 RAW 处理提供线性复杂度方案（MambaRaw）
- 统一框架降低系统复杂度，适合端侧部署（DRIFT）

### 3.6 RAW 域 3D 重建与新视角合成

该方向从 NeRF 演进到 3D Gaussian Splatting，实现数量级加速。

**RawNeRF** (Mildenhall 等, 2022, CVPR)：
- 开创性工作：直接在 HDR 原始数据上训练 NeRF
- 将 MLP 颜色激活改为指数函数，处理高动态范围
- 同时执行去噪和新视角合成
- 局限性：训练和渲染速度慢

**HDRSplat** (2024)：
- 首个从 RAW 图像构建 3DGS 的方法
- 训练速度比 RawNeRF 快 30 倍，渲染 120+ fps
- PSNR 30.07
- 利用 RAW 线性数据进行 HDR 场景重建

**LE3D** (2024)：
- 专为 HDR 场景设计的 RAW 3DGS
- 训练时间减少 99%，渲染速度比 RawNeRF 快 4000 倍
- PSNR 61.08（raw 空间）
- 从 RAW 数据直接学习 HDR 表示，避免 ISP 引入的量化损失

**Dark3R** (Guo 等, 2026, CVPR)：
- 从极端低光 RAW 数据（SNR < -4dB）进行 SfM
- 教师-学生框架：从 MASt3R 蒸馏到 RAW 域
- ATE 0.050，新构建 42K 低光 RAW 数据集
- 证明 RAW 数据在极端条件下仍保留足够几何信息

**关键洞察**：
- 3DGS 相比 NeRF 在 RAW 域有 30-4000 倍加速，使实时 RAW 3D 重建成为可能
- RAW 线性数据天然适合 HDR 表示，避免 ISP 的量化损失
- 极端低光下的 SfM 需要教师-学生蒸馏策略（Dark3R）
- RAW 3D 重建仍需更大规模数据集和更通用的场景覆盖

### 3.7 RAW 域多模态融合

该方向探索 RAW 数据与其他模态的互补融合。

**NEC-Diff** (Liu 等, 2026, CVPR)：
- 事件相机与 RAW 图像互补扩散模型
- 构建 REAL 数据集（47.8K 三元组：事件 + RAW + sRGB）
- PSNR 24.51（real 场景）
- 事件相机提供高时间分辨率，RAW 提供高空间分辨率，两者互补
- 扩散模型框架统一两种模态的信息融合
- 核心创新：利用事件相机的高动态范围和时间连续性补偿 RAW 数据在极端光照下的不足

**关键洞察**：
- 事件-RAW 融合是极端光照场景的理想组合：事件相机的高时间分辨率 + RAW 的高空间分辨率
- 扩散模型为多模态融合提供灵活框架
- REAL 数据集（47.8K）为该方向提供了首个大规模基准
- 未来可扩展到 RAW + LiDAR/ToF 等其他模态组合

### 3.8 RAW 域跨传感器翻译

该方向解决不同相机传感器之间的 RAW 数据域差异。

**MERIT** (Huang 等, 2026)：
- 多域 RAW-to-RAW 翻译：单一模型处理所有传感器对
- +5.56 dB PSNR 提升
- 80% 训练数据缩减（相比为每对传感器单独训练）
- 核心创新：学习传感器无关的共享表示空间
- 对 RAW 域感知的跨相机泛化具有重要意义

**与现有方法的关系**：
- Dr. RAW 的零样本传感器泛化（Nikon→iPhone/Samsung）是早期尝试
- RAWild 的物理引导 Bezier 曲线从另一角度（传感器物理建模）解决跨传感器问题
- MERIT 的翻译方法提供了第三条路径：通过域翻译统一不同传感器的 RAW 数据
- 三种方法代表了解决跨传感器问题的三种范式：适配器调优、物理建模、域翻译

### 3.9 RAW 域视频处理

该方向将 RAW 处理从单帧扩展到时序维度。

**RawVSR** (Liu 等, 2020, IEEE TIP)：
- 首个 RAW 视频超分辨率方法
- HMM（隐马尔可夫模型）-based SDI（空间退化推断）模块
- PSNR 28.06（4x VSR）
- 构建 RawVD 数据集，为 RAW 视频处理提供首个基准
- 核心挑战：RAW 视频的时序一致性 + 保留物理线性性
- 利用 RAW 数据的线性特性设计物理感知的超分辨率模型

**关键洞察**：
- RAW 视频处理需要同时考虑时序一致性和物理线性性
- HMM 为 RAW 视频的空间退化建模提供概率框架
- RawVD 数据集是该方向的基础基准
- 视频域 RAW 处理仍是严重欠探索的领域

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
| **SID** | 低光增强 | 5,094 | - | - | Sony a7S II + Fuji X-T2 | 2018 |
| **ELD** | 低光去噪 | 60 | - | - | SonyA7S2 等 | 2021 |
| **DND** | 去噪 | - | - | - | - | 2019 |
| **MA Workshop 2022** | RAW→RGB | - | - | - | Sony IMX486 + Fujifilm GFX100 | 2022 |
| **Cityscapes (Bayer)** | 分割 | 5,000 | 19 | 1 | 模拟 RGGB | 2023 |
| **ExLPose** | 姿态估计 | - | - | 4 | - | 2025 |
| **RAW-RAIN** | 去雨 | - | - | - | Bayer | 2025 |
| **RAWDet-7** | 检测 | 25K+7.6K | 7 | 多场景 | 5 种传感器 | 2026 |
| **REAL** | 事件-RAW 融合 | 47,800 | - | - | 事件+RAW | 2026 |
| **RawVD** | 视频超分 | - | - | - | - | 2020 |
| **MDRAW** | 跨传感器翻译 | - | - | - | 多传感器 | 2026 |
| **Dark3R 数据集** | SfM | 42,000 | - | 低光 | - | 2026 |

### 4.2 合成 RAW 数据方法

由于真实 RAW 标注数据稀缺，多种合成方法被提出：
1. **Unprocessing** (Brooks 等, 2019)：反转 ISP 变换从 sRGB 恢复 RAW
2. **CIE XYZ Net** (Afifi 等, 2020)：unprocess 到设备无关线性空间
3. **物理噪声模型** (Wei 等, 2020/2021)：泊松-高斯模型 + 带状噪声 + 量化噪声
4. **ImageNet-RAW** (Li 等, 2025)：从 ImageNet-1K 合成 16-bit RAW + 随机亮度/噪声增强
5. **CycleR2R** (Li 等, 2024, Rho-Vision)：unpaired simRAW 生成，无需配对数据
6. **ReRGB→RAW** (Berdan 等, 2025, ReRAW)：分层采样实现 RGB→RAW 转换
7. **MERIT 翻译** (Huang 等, 2026)：RAW-to-RAW 翻译生成跨传感器数据

---

## 5. 核心技术主题

### 5.1 RAW 数据特性与处理策略

| 特性 | 挑战 | 解决方案 | 代表论文 |
|------|------|---------|---------|
| **Bayer CFA 模式** | 通道间不连续、采样率差异 | Bayer 专用卷积核、三通道拆分、四通道打包 | Lin 等, Li 等 (RMFA-Net) |
| **高位深** | 与 8-bit 预训练不兼容 | 感知编码 (PU21/PQ/μ-law)、gamma 校正、4-bit+log+gamma | Ke 等, Li 等 (AODRaw), Fatima 等 (RAWDet-7) |
| **黑电平** | 暗场景色彩偏移 | 归一化前减去黑电平 | Li 等 (RMFA-Net) |
| **传感器差异** | 跨相机域差距 | 传感器映射块、零样本泛化、Bezier 曲线、域翻译 | Dr. RAW, RAWild, MERIT |
| **噪声分布** | 非高斯、异方差 | 物理噪声模型、扩散模型先验、状态空间模型 | Wei 等, DiffuseRAW, RDDM, MambaRaw |
| **不均匀曝光** | 多对一色调映射 | Retinex 理论分解、可变曝光训练 | Li 等 (RMFA-Net), Mildenhall 等 (RawNeRF) |
| **频率特性** | ISP 引入频率失真 | 频率带分解、傅里叶域 ISP 分离 | SFAE, FreqAdapt |
| **雨滴等天气** | 通道间不一致伪影 | Bayer 域去雨，ICS 一致性指标 | R3 |

### 5.2 注意力机制在 RAW 处理中的角色

| 注意力类型 | 作用 | 论文 |
|-----------|------|------|
| **谱频注意力** (DCT) | 恢复光波长信息、选择频率响应 | Lu (BayerDetect, RawSeg) |
| **空间坐标注意力** | 提取连续分割边界、空间依赖 | Lu (RawSeg) |
| **通道+空间注意力** | 抑制噪声、增强特征 | Li 等 (RMFA-Net) |
| **全局+局部注意力** | 内容感知线性变换 | Guo 等 (Dark-ISP) |
| **查询自适应注意力** | 预测 ISP 参数 | Cui & Harada (RAW-Adapter) |
| **频率带分解注意力** | 跨域频率对齐 | Ye 等 (SFAE) |
| **跨域注意力** | RAW 与 sRGB 特征对齐 | Ye 等 (SFAE) |
| **选择性状态空间** | 长程依赖建模 | Li 等 (MambaRaw) |

### 5.3 参数高效调优策略

| 方法 | 可调参数比例 | 核心机制 | 论文 |
|------|------------|---------|------|
| Dr. RAW | ~2% 骨干 | SPP + LoRA + 冻结骨干 | Huang 等 (2025) |
| RAW-Adapter | 0.2-0.8M 总参数 | 输入级 + 模型级适配器 | Cui & Harada (2025) |
| Dark-ISP | 0.136 MB | 线性+非线性 ISP 插件 | Guo 等 (2025) |
| GenISP | 0.12M 参数 | 神经 ISP 前处理 | Morawski 等 (2022) |
| SFAE | 0.04M 参数 | 频率带分解 | Ye 等 (2025) |
| FreqAdapt | 轻量即插即用 | 傅里叶域分离 | Li 等 (2026) |
| SCB (重参数化) | 推理零额外成本 | 训练时辅助分支，推理时合并 | Chen 等 (2023) |
| RAM | +0.54M 参数 | 并行 ISP 处理 | Gamrian 等 (2025) |

### 5.4 RAW 域处理的范式分类

| 范式 | 描述 | 优势 | 代表论文 |
|------|------|------|---------|
| **ISP 前处理** | 用轻量 ISP 将 RAW 转换为特征图 | 保留预训练权重兼容性 | GenISP, Dark-ISP, RAM |
| **输入适配器** | 将 RAW 适配到预训练输入空间 | 灵活、即插即用 | RAW-Adapter, Dr. RAW |
| **端到端 RAW** | 直接在 RAW 上训练 | 充分利用物理信息 | BayerDetect, RawSeg, Lin 等 |
| **物理引导** | 利用光学物理模型指导网络设计 | 跨传感器泛化 | RAWild, Dark3R |
| **频域分解** | 在频率域分离 ISP 组件 | 轻量、可解释 | SFAE, FreqAdapt |
| **扩散模型** | 用扩散先验进行生成式恢复 | 强先验、高质量 | DiffuseRAW, RDDM, NEC-Diff |
| **状态空间** | 用 Mamba 建模长程依赖 | 线性复杂度、高效 | MambaRaw |
| **3DGS** | 从 RAW 直接 3D 重建 | 30-4000x 加速 | HDRSplat, LE3D |
| **域翻译** | 跨传感器 RAW 翻译 | 统一传感器差异 | MERIT, ReRAW |

---

## 6. 方法论演进时间线

```
2018  SID (Chen 等, CVPR) — U-Net 替代传统 ISP，低光 RAW→sRGB
  ↓
2019  Unprocessing (Brooks 等, CVPR) — 反转 ISP 从 sRGB 生成 RAW
  ↓
2020  CIE XYZ Net (Afifi 等) — 设备无关线性空间 unprocess
  ↓    RawVSR (Liu 等, IEEE TIP) — 首个 RAW 视频超分辨率
  ↓    物理噪声模型 (Wei 等) — 泊松-高斯+带状+量化噪声
  ↓
2022  RawNeRF (Mildenhall 等, CVPR) — 噪声原始图像 HDR NeRF
  ↓    Neural Photo-Finishing (Tseng 等, SIGGRAPH Asia) — 可微商业 ISP
  ↓    GenISP (Morawski 等, CVPR Workshop) — 神经 ISP 用于机器认知
  ↓
2023  BayerDetect (Lu, IROS) — 首个 Bayer 端到端检测
  ↓    RawSeg (Lu, ICDM) — 首个 Bayer 语义分割
  ↓    LIS (Chen 等, IJCV) — AWD+SCB+DSL 低光实例分割
  ↓    DiffuseRAW (Dagli) — 扩散模型 RAW ISP
  ↓    INF (Li 等, CVPR) — 隐式神经函数 RAW 重建
  ↓    Raw or Cooked? (Ljungbergh 等, SCIA) — Yeo-Johnson 变换
  ↓
2024  Ke 等 (CVPR Workshop) — RAW/HDR 训练策略基准
  ↓    RMFA-Net (Li 等) — 三通道拆分 + Retinex ISP
  ↓    Rho-Vision (Li 等, IEEE TPAMI) — CycleR2R unpaired simRAW
  ↓    HDRSplat (arXiv) — 首个 RAW 3DGS
  ↓    LE3D (arXiv) — RAW HDR 3DGS
  ↓
2025  Dr. RAW (Huang 等, NeurIPS) — 冻结骨干+LoRA+预处理的高效框架
  ↓    Dark-ISP (Guo 等, ICCV) — 轻量 ISP 插件
  ↓    RAW-Adapter (Cui & Harada) — 输入+模型级适配器
  ↓    AODRaw (Li 等, CVPR) — 62 类 9 条件 RAW 检测数据集
  ↓    Bayer 关键点检测 (Lin 等) — Bayer 卷积核
  ↓    直接感知 (Lin, 硕士论文) — 关键点+深度估计统一框架
  ↓    综述 (邹云昊等) — RAW 域图像处理全链综述
  ↓    SFAE (Ye 等) — 频率带分解 + 跨域注意力 (0.04M)
  ↓    RAM (Gamrian 等) — 并行 ISP 仿人类视觉
  ↓    ReRAW (Berdan 等, CVPR) — RGB→RAW 分层采样
  ↓    RDDM (Chen 等) — RAW 域扩散模型恢复
  ↓    R3 (Rothschild 等) — Bayer 域去雨
  ↓
2026  MambaRaw (Li 等, ECCV) — 选择性状态空间 4K RAW 重建
  ↓    DRIFT (Majee 等, CVPR) — 统一恢复+ISP+色调映射
  ↓    RAWild (Liu 等) — 物理引导 Bezier 曲线传感器无关检测
  ↓    RAWDet-7 (Fatima 等) — 多场景 5 传感器 7 类别基准
  ↓    FreqAdapt (Li 等) — 傅里叶域 ISP 分离
  ↓    Dark3R (Guo 等, CVPR) — SNR<-4dB RAW SfM
  ↓    NEC-Diff (Liu 等, CVPR) — 事件-RAW 互补扩散
  ↓    MERIT (Huang 等) — 多域 RAW-to-RAW 翻译
```

---

## 7. 开放问题与未来方向

### 7.1 数据层面
- **RAW 数据集规模与多样性仍不足**：RAWDet-7 (25K+7.6K, 5 传感器 7 类别) 虽为最新多场景基准，但远不及 sRGB 数据集规模
- **跨相机泛化**：三种范式（适配器调优、物理建模、域翻译）各有优劣，MERIT 的 +5.56 dB 翻译效果最佳但未端到端
- **合成 RAW 数据质量**：从 unprocessing 到 CycleR2R 再到 ReRAW，合成质量持续提升但与真实 RAW 仍有域差距
- **3D/视频 RAW 数据集稀缺**：RawVD (2020) 仍是唯一 RAW 视频数据集，Dark3R 的 42K 低光数据集为 SfM 专用
- **多模态数据集不足**：REAL (47.8K) 是首个事件-RAW 数据集，RAW+LiDAR/ToF 数据集尚不存在

### 7.2 方法层面
- **RAW 域基础模型**：Dr. RAW 提出 RAW 多任务基础模型的展望——共享骨干 + 多解码器，但仍未被验证
- **扩散模型在 RAW 域的效率**：RDDM 的 1-step 推理是重要进展，但与实时需求仍有差距
- **状态空间模型的潜力**：MambaRaw 在 4K RAW 上展示了线性复杂度优势，可扩展到检测/分割等任务
- **频域方法的统一**：SFAE 和 FreqAdapt 从不同角度利用频率域，但缺乏统一理论框架
- **自监督/无监督 RAW 学习**：DSL (Chen 等) 和 CycleR2R (Rho-Vision) 思路可扩展，但大规模自监督预训练未被探索
- **视频 RAW 处理**：RawVSR (2020) 仍是唯一工作，时序一致性 + 物理线性性保持是核心挑战
- **RAW 3D 重建的场景覆盖**：HDRSplat 和 LE3D 仅在有限场景验证，大规模/室外场景未探索

### 7.3 应用层面
- **自动驾驶**：Chan 等 (2025) 证明 Bayer 数据可减少 3 倍带宽、降低 35% 功耗；RAWDet-7 扩展到 5 传感器 7 类别
- **机器人视觉**：Lin (2025) 的直接感知框架和 Dark3R (2026) 的低光 SfM 证明 ISP-free 机器人视觉可行
- **计算摄影**：Neural Photo-Finishing、RawNeRF、HDRSplat 和 LE3D 展示了 RAW 域创意应用的潜力
- **移动端部署**：DRIFT 在 Samsung S24 上验证，MambaRaw 的 9% 延迟降低为端侧 RAW 处理铺路
- **极端环境感知**：Dark3R (SNR<-4dB) 和 NEC-Diff（事件-RAW）拓展了极端条件下的感知边界
- **医学/生物成像**：Fanous 等 (2024) 的"妥协-补偿"范式可迁移到 RAW 处理

### 7.4 训练策略
- **感知编码是必须的**：Ke 等 (2024) 证明 PU21/PQ/μ-law 编码比 Linear-L1 提升 2-9 dB；RAWDet-7 (2026) 进一步证明 4-bit+log+gamma 即可匹配 sRGB
- **跨域知识蒸馏**：Li 等 (2025) 证明 sRGB→RAW 蒸馏有效；Dark3R (2026) 将 MASt3R 蒸馏到 RAW 域
- **RAW 域预训练**：Dr. RAW 在 ADE20K RAW 上预训练带来显著提升；ReRAW 的 RGB→RAW 预训练也有效
- **跨传感器迁移**：CMB-LoRA (RDDM) 和 MERIT 的 80% 训练缩减为高效跨传感器迁移提供新路径

---

## 8. 论文间关系图

### 8.1 技术传承关系

```
SID (2018) ────→ DiffuseRAW (2023) ──→ RDDM (2025) ──→ RAW 域扩散恢复
    │                                              ↘
    └──→ RawNeRF (2022) ──→ HDRSplat (2024) ──→ RAW 3DGS
                              ↘
                                LE3D (2024) ──→ RAW HDR 3DGS
                              ↘
                                Dark3R (2026) ──→ RAW SfM

Unprocessing (2019) ──→ LIS 合成流水线 (2023)
    │                    └──→ AODRaw 合成 (2025)
    │
    ├──→ CIE XYZ Net (2020) ──→ 设备无关 unprocess
    │
    └──→ ImageNet-RAW 合成 (2025)
    │
    └──→ ReRAW (2025) ──→ RGB→RAW 转换

GenISP (2022) ──→ Dark-ISP (2025) ──→ 轻量 ISP 前处理范式
    │
    └──→ RAM (2025) ──→ 并行 ISP

Mask R-CNN ────→ LIS (Chen 等, 2023) ──→ AWD+SCB+DSL
    │
    └──→ Dr. RAW (2025) ──→ 适配器调优

YOLOv4 ────→ Chan 等 (2025) ──→ Bayer 汽车检测
    │
    └──→ Rho-Vision (2024) ──→ RAW 域 YOLOv3

Sparse RCNN ──→ BayerDetect (Lu, 2023) ──→ 谱频注意力
                     │
                     └──→ SFAE (2025) ──→ 频率带分解
                     │
                     └──→ FreqAdapt (2026) ──→ 傅里叶域分离

Raw or Cooked? (2023) ──→ RAW 域检测系统验证
    │
    └──→ RAWild (2026) ──→ 物理引导跨传感器

ALIKED ─────→ Lin 等 (2025) ──→ Bayer 关键点检测
                    │
                    └──→ BayerDepth (Lin, 2025) ──→ 直接感知框架
                    │
                    └──→ Dark3R (2026) ──→ 低光 SfM

MASt3R ─────→ Dark3R (2026) ──→ RAW 域 SfM 蒸馏

Mamba ──────→ MambaRaw (2026) ──→ RAW 状态空间重建

Event Cameras ──→ NEC-Diff (2026) ──→ 事件-RAW 互补扩散

CycleGAN ───→ MERIT (2026) ──→ 多域 RAW-to-RAW 翻译
            ↘
              CycleR2R (2024) ──→ unpaired simRAW

RawVSR (2020) ──→ RAW 视频处理（待扩展）
```

### 8.2 共享数据集

- **LOD 数据集**：被 Dark-ISP、RAW-Adapter、Dr. RAW、AODRaw、SFAE、FreqAdapt 等使用
- **LIS 数据集**：被 Chen 等 (2023)、Dr. RAW 使用
- **PASCAL RAW**：被 RAW-Adapter、Dr. RAW、Raw or Cooked?、GenISP、ReRAW 使用
- **SID 数据集**：被 DiffuseRAW、Ke 等、SID (Chen 等) 使用
- **ADE20K RAW**：被 RAW-Adapter、Dr. RAW 使用
- **DND 数据集**：被 Unprocessing (Brooks 等) 使用
- **RAW-RAIN**：被 R3 使用
- **RAWDet-7**：被 Fatima 等 (2026) 使用
- **REAL 数据集**：被 NEC-Diff 使用
- **RawVD 数据集**：被 RawVSR 使用
- **Dark3R 数据集**：被 Dark3R 使用
- **Multi-RAW**：被 RAWild 使用

### 8.3 技术路线竞争与互补

**RAW 检测三条路线**：
1. ISP 前处理：GenISP → Dark-ISP → RAM（轻量、兼容预训练）
2. 端到端 RAW：BayerDetect → SFAE → FreqAdapt（充分利用物理信息、极轻量）
3. 适配器调优：RAW-Adapter → Dr. RAW（最高性能、多任务统一）

**跨传感器解决三范式**：
1. 适配器泛化：Dr. RAW（零样本迁移 88.3/88.8 mAP）
2. 物理建模：RAWild（Bezier 曲线 + Bilateral Grid，mAP 35.28）
3. 域翻译：MERIT（+5.56 dB PSNR，80% 训练缩减）

**RAW 3D 重建演进**：
1. NeRF：RawNeRF（2022，慢但开创性）
2. 3DGS：HDRSplat → LE3D（30-4000x 加速）
3. SfM：Dark3R（极端低光，教师-学生蒸馏）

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
| SFAE | - | 39.7 | 0.04M | 2025 |
| FreqAdapt (LOD-Dark) | - | 27.8 | 轻量 | 2026 |
| DNF | ResNet-50 | 58.8 | - | 2025 |
| Demosaicing | ResNet-50 | 58.5 | - | 2025 |
| SID | ResNet-50 | 49.1 | 11.99M | 2018 |

### 9.2 PASCALRAW 数据集检测对比

| 方法 | AP/AP50 | 参数量 | 年份 | 备注 |
|------|---------|--------|------|------|
| Raw or Cooked? | 52.6 AP | - | 2023 | Yeo-Johnson |
| ReRAW (pretrain) | 52.6 mAP | - | 2025 | RGB→RAW 预训练 |
| GenISP (cross-sensor) | 47.0 AP50 | 0.12M | 2022 | 神经 ISP |

### 9.3 RAW 域 vs sRGB 域性能对比

| 任务 | 数据集 | RAW | sRGB | 差异 | 来源 |
|------|--------|-----|------|------|------|
| 实例分割 | LIS (低光) | 39.0 AP | 35.5 AP | +3.5 | Chen 等 (2023) |
| 目标检测 | AODRaw | 34.8 AP | 34.0 AP | +0.8 | Li 等 (2025) |
| 目标检测 | KITTI (Bayer) | 0.916 mAP₀.₅ | 0.919 mAP₀.₅ | -0.3% | Chan 等 (2025) |
| 语义分割 | Cityscapes | 80.3% mIoU | 81.0% mIoU | -0.7% | Lu (2023) |
| 去雨 | RAW-RAIN | 47.87 dB | 46.88 dB | +0.99 | Rothschild 等 (2025) |
| 检测 | RAWDet-7 (4-bit) | matches sRGB | baseline | ~0 | Fatima 等 (2026) |
| SfM | Dark3R 场景 | ATE 0.050 | fails | - | Guo 等 (2026) |

### 9.4 参数效率对比

| 方法 | 总参数 | 可调参数 | 性能 | 参数效率 |
|------|--------|---------|------|---------|
| Dr. RAW | 47.74M | 20.51M (42.9%) | 72.1 mAP (LOD) | 最高效（高性能） |
| Dark-ISP | - | 0.136 MB | 70.4 mAP (LOD) | 极轻量 |
| RAW-Adapter | ~45M | 0.2-0.8M | 62.2 mAP (LOD) | 轻量适配器 |
| SFAE | - | 0.04M | 39.7 mAP (LOD) | 最轻量 |
| GenISP | - | 0.12M | 47.0 AP50 (cross-sensor) | 轻量前处理 |
| RAM | +0.54M | 0.54M | 44.5 mAP (ROD-Night) | 轻量并行 |
| RMFA-Net | 0.19 MB | 0.19 MB | 25.1 dB PSNR | 极轻量 ISP |
| CIE XYZ Net | 2.7M | 2.7M | - | 轻量 unprocess |
| SCB | 基线+0 | 推理 0 | +0.6 AP (LIS) | 零额外推理成本 |

### 9.5 3D 重建/新视角合成对比

| 方法 | 类型 | PSNR (dB) | 训练加速 | 渲染速度 | 年份 |
|------|------|-----------|---------|---------|------|
| RawNeRF | NeRF | - | 1x (baseline) | 慢 | 2022 |
| HDRSplat | 3DGS | 30.07 | 30x faster | 120+ fps | 2024 |
| LE3D | 3DGS | 61.08 (raw) | 99% time reduction | 4000x faster | 2024 |
| Dark3R | SfM | ATE 0.050 | - | - | 2026 |

### 9.6 跨传感器方法对比

| 方法 | 范式 | 性能提升 | 训练效率 | 年份 |
|------|------|---------|---------|------|
| Dr. RAW | 适配器零样本 | 88.3/88.8 mAP | ~2% 参数 | 2025 |
| RAWild | 物理建模 | 35.28 mAP (Multi-RAW) | 10.70ms | 2026 |
| MERIT | 域翻译 | +5.56 dB PSNR | 80% 训练缩减 | 2026 |
| CMB-LoRA (RDDM) | 跨模态 LoRA | 跨传感器迁移 | LoRA 微调 | 2025 |

---

## 10. Recommended Next Steps

1. **知识库建设**：将 43 篇论文添加到 Paper KB，建立可检索的知识图谱
2. **研究缺口分析**：
   - RAW 域视频处理（RawVSR 是唯一工作，时序一致性 + 物理线性性）
   - RAW 域多模态融合（事件-RAW 已起步，RAW + LiDAR/ToF 尚未探索）
   - RAW 域自监督/半监督学习（CycleR2R 思路可扩展到大规模预训练）
   - RAW 域基础模型（多任务统一，Dr. RAW 展望未被验证）
   - RAW 3D 重建的大规模/室外场景覆盖
   - 频域方法的统一理论框架（SFAE + FreqAdapt）
3. **实验方向**：
   - 复现 Dr. RAW 或 RAW-Adapter 的核心方法
   - 在 RAWDet-7 数据集上验证新方法的多传感器泛化能力
   - 探索 MambaRaw 架构在检测/分割任务中的扩展
   - 在 REAL 数据集上验证事件-RAW 融合方法
   - 使用 MERIT 域翻译提升跨传感器检测性能
4. **综述论文撰写**：基于本调研报告的 43 篇论文，可进一步撰写 RAW2Perception 方向的全面综述论文

---

## KB Impact

- **Papers surveyed**: 43 (from original 21 + 22 new)
- **Datasets catalogued**: 18+ (含 RAW-RAIN, RAWDet-7, REAL, RawVD, Dark3R, MDRAW 等新数据集)
- **SOTA benchmarks compiled**: 检测(14), 分割(3), 实例分割(2), RAW→RGB(11), 3D重建(4), 多模态(1), 跨传感器(4)
- **Research gaps identified**: 6 major directions
- **New technical sub-fields covered**: RAW域扩散恢复, RAW域3DGS, RAW域多模态融合, RAW域跨传感器翻译, RAW域视频处理, RAW域状态空间模型

---

*This survey report was generated on 2026-08-17 based on 43 papers covering the full spectrum of RAW image processing for visual perception, from foundational works (SID, 2018) to the latest advances in diffusion-based RAW restoration, 3DGS from raw images, event-RAW multimodal fusion, and cross-sensor RAW translation.*
