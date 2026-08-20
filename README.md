# RAW2Perception

> From Camera RAW to Visual Perception — 系统性调研 RAW 域感知的前沿研究项目

## 项目简介

RAW2Perception 是一个聚焦于**从相机 RAW 传感器数据直接进行视觉感知任务**的研究项目。传统相机管线通过 ISP（去马赛克、白平衡、降噪、色调映射）将 RAW 转换为 sRGB，但这一过程引入了不可逆的信息损失和额外延迟。本项目系统梳理了绕过或重构 ISP、直接在 RAW 域执行感知的完整技术链。

调研覆盖 **43 篇论文**（2018–2026），涵盖目标检测、语义分割、关键点检测、深度估计、3D 重建、图像恢复、跨传感器泛化、神经形态计算等子方向。

## 核心发现

- **RAW 域感知在低光/复杂环境下显著优于 sRGB**：实例分割 +3.5 AP，检测跨域性能差距 +13.6 AP
- **参数高效调优成为主流**：Dr. RAW 仅训练 2% 骨干参数即达 SOTA；Dark-ISP 仅 0.136 MB 参数
- **扩散模型与状态空间模型带来新范式**：DiffuseRAW 达 44.93 dB PSNR；MambaRaw 用 SSM 实现 4K RAW 重建
- **3DGS 从 RAW 重建实现 30–4000× 加速**：HDRSplat 30× 训练加速，LE3D 4000× 渲染加速
- **频域处理与物理引导成为跨传感器泛化的新路径**：FreqAdapt 傅里叶域 ISP 分离，RAWild Bezier 曲线建模

## 仓库结构

```
raw2perception/
├── DEEP_SURVEY_RAW2Perception_2026-08-17.md   # 综合调研报告（43 篇论文，778 行）
├── NEUROMORPHIC_RAW_SURVEY.md                  # 类脑算法与 RAW 感知调研
├── FINAL_REPORT.md                             # 调研总结报告
├── STATE.json                                  # 项目状态
├── parsed/                                     # 43 篇论文的解析笔记（Markdown）
│   ├── chen-等-2018-learning-to-see-in-the-dark.md
│   ├── brooks-等-2019-unprocessing-images-for-learned-raw-denoising.md
│   ├── liu-等-2026-rawild-sensor-agnostic-raw-object-detection.md
│   └── ...
├── refine-logs/                                # 研究方案迭代记录
│   ├── FINAL_PROPOSAL.md                       # 最终方案：Photon-to-Spike
│   ├── EXPERIMENT_PLAN.md                      # 实验计划
│   ├── round-0-initial-proposal.md
│   ├── round-1-refinement.md
│   └── ...
├── experiments/
│   └── phase0-sg-pilot/                        # Phase 0 试点实验
│       ├── src/                                # 模型与训练代码
│       ├── configs/                            # 实验配置
│       ├── eval/                               # 评估脚本
│       └── ...
├── raw/                                        # 原始素材（论文 PDF 等）
├── wiki/                                       # 知识图谱索引
├── ideas/                                      # 研究想法
├── plans/                                      # 实验规划
└── runs/                                       # 实验运行日志
```

## 论文覆盖范围

| 任务类别 | 论文数 | 代表性工作 |
|---------|--------|-----------|
| 综述 | 3 | 邹云昊等 2025, Niu & Zhang 2025, Fanous等 2024 |
| 基础 RAW 处理范式 | 3 | SID (CVPR 2018), Unprocessing (CVPR 2019), CIE XYZ Net (2020) |
| 神经 ISP | 3 | Neural Photo-Finishing 2022, RMFA-Net 2024, DiffuseRAW 2023 |
| RAW 目标检测 | 11 | Raw or Cooked, GenISP, SFAE, RAM, ReRAW, RAWild, RAWDet-7, FreqAdapt |
| RAW 分割 | 2 | LIS (CVPR 2023), RawSeg (2023) |
| RAW 关键点/深度/SLAM | 3 | Bayer Keypoint 2025, Direct Perception 2025, Dark3R 2026 |
| RAW 适配器/高效调优 | 2 | RAW-Adapter 2025, Dr. RAW 2025 |
| RAW 重建/恢复 | 6 | RDDM, R3, MambaRaw, INF, RawNeRF, DRIFT |
| RAW 3D 重建 | 3 | HDRSplat, LE3D, Dark3R |
| RAW 多模态融合 | 1 | NEC-Diff (事件-RAW 互补扩散) |
| RAW 跨传感器翻译 | 1 | MERIT 2026 |
| RAW 视频处理 | 1 | RawVSR 2020 |

## 研究方向

当前项目聚焦的核心研究方向为 **Photon-to-Spike：基于物理的 RAW 光子-脉冲编码**，探索 RAW 光子计数与生物脉冲生成之间的物理同源性，构建混合 SNN-ANN 架构实现超低功耗 RAW 域感知。详见 `refine-logs/FINAL_PROPOSAL.md`。

## 使用方式

本仓库为研究文档与实验代码仓库，不包含可安装的包。主要使用方式：

1. **阅读调研报告**：从 `DEEP_SURVEY_RAW2Perception_2026-08-17.md` 开始
2. **查看论文笔记**：`parsed/` 目录下每篇论文有结构化 Markdown 笔记
3. **了解研究方案**：`refine-logs/` 包含从初始想法到最终方案的完整迭代过程
4. **复现实验**：`experiments/phase0-sg-pilot/` 包含试点实验代码与配置

## 技术栈

- PyTorch / mmdetection
- SpikingJelly（脉冲神经网络）
- 数据集：LOD (2,230 images, 8 classes), PASCALRAW (4,259 images, 3 conditions)

## License

MIT
