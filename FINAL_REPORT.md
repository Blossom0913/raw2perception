# FINAL_REPORT: RAW2Perception 论文调研

**项目**: RAW2Perception
**任务**: 调研源文件夹下的论文 PDF
**完成时间**: 2026-08-17
**状态**: ✅ complete

---

## 任务概述

对 `raw/user-docs/` 文件夹下的 20 篇论文 PDF（含 19 篇已有中文摘要笔记）进行系统调研，覆盖从 RAW 图像处理到高层视觉感知任务的完整技术链。

## 完成产出

| 产出 | 路径 | 说明 |
|------|------|------|
| 调研报告 | `DEEP_SURVEY_RAW2Perception_2026-08-17.md` | 410 行综合调研报告 |
| Wiki 索引 | `wiki/_index.md` | 论文分类索引与数据集目录 |
| 解析文件 | `parsed/` | 20 篇 PDF 全部解析为 markdown |
| STATE | `STATE.json` | 已标记 `survey.complete` / `complete` |

## 论文覆盖

共 20 篇论文，按任务分类：

- **综述/编辑文章**: 3 篇（邹云昊等 2025、Niu & Zhang 2025、Fanous 等 2024）
- **神经 ISP (RAW→RGB)**: 3 篇（Tseng 等 2022、Li 等 2024、Dagli 2023）
- **RAW 目标检测**: 4 篇（Chan 等 2025、Lu 2023、Li 等 2025、Guo 等 2025）
- **RAW 分割**: 2 篇（Chen 等 2023、Lu 2023）
- **RAW 关键点/深度/SLAM**: 3 篇（Lin 等 2025、Lin 2025、Lu 2023）
- **RAW 适配器/高效调优**: 2 篇（Cui & Harada 2025、Huang 等 2025）
- **RAW 重建/恢复**: 3 篇（Li 等 2023、Mildenhall 等 2022、Ke 等 2024）

## 核心发现

1. **RAW 域感知在低光/复杂环境下显著优于 sRGB**：实例分割 +3.5 AP，检测跨域性能差距 +13.6 AP
2. **参数高效调优成为主流**：Dr. RAW 仅训练 2% 骨干参数即达 SOTA；Dark-ISP 仅 0.136 MB 参数
3. **扩散模型与隐式神经表示带来新范式**：DiffuseRAW 在 SID 上达 44.93 dB PSNR
4. **RAW 数据集规模持续增长但仍为瓶颈**：AODRaw (7,785 张, 62 类) 为最大，但远不及 COCO/ImageNet
5. **跨相机泛化初步验证**：Dr. RAW 零样本迁移性能损失仅 ~2 mAP

## 下一步建议

1. 将论文添加到 Paper Knowledge Base 建立可检索知识图谱
2. 基于本调研撰写 RAW2Perception 方向的综述论文
3. 复现 Dr. RAW 或 RAW-Adapter 核心方法进行实验验证
4. 探索 RAW 域视频处理、多模态融合、自监督学习等研究缺口
