# FINAL_REPORT: RAW2Perception 论文调研

**项目**: RAW2Perception
**任务**: 调研源文件夹下的论文 PDF + 扩展文献搜索
**完成时间**: 2026-08-17 (更新)
**状态**: ✅ complete (expanded)

---

## 任务概述

对 `raw/user-docs/` 文件夹下的论文 PDF 进行系统调研，并扩展搜索 RAW 图像感知方向的其他重要文献。首轮调研覆盖 21 篇论文，扩展搜索后新增 22 篇重要文献并下载 PDF、解析为 markdown、更新调研报告，总计 43 篇论文覆盖 RAW 图像感知的完整技术链。

## 完成产出

| 产出 | 路径 | 说明 |
|------|------|------|
| 调研报告 | `DEEP_SURVEY_RAW2Perception_2026-08-17.md` | 778 行综合调研报告 (43 篇论文) |
| Wiki 索引 | `wiki/_index.md` | 论文分类索引与数据集目录 |
| 解析文件 | `parsed/` | 43 篇 PDF 全部解析为 markdown |
| STATE | `STATE.json` | 已标记 `survey.complete` / `complete` |

## 论文覆盖

共 43 篇论文，按任务分类：

- **综述/编辑文章**: 3 篇（邹云昊等 2025、Niu & Zhang 2025、Fanous 等 2024）
- **基础 RAW 处理范式**: 3 篇（SID 2018、Unprocessing 2019、CIE XYZ Net 2020）
- **神经 ISP (RAW→RGB)**: 3 篇（Tseng 等 2022、Li 等 2024、Dagli 2023）
- **RAW 目标检测**: 11 篇（新增 7 篇：Raw or Cooked、SFAE、RAM、ReRAW、RAWild、RAWDet-7、FreqAdapt）
- **RAW 分割**: 2 篇（Chen 等 2023、Lu 2023）
- **RAW 关键点/深度/SLAM**: 3 篇（Lin 等 2025、Lin 2025、Lu 2023）
- **RAW 适配器/高效调优**: 2 篇（Cui & Harada 2025、Huang 等 2025）
- **RAW 重建/恢复**: 3 篇（Li 等 2023、Mildenhall 等 2022、Ke 等 2024）
- **RAW 域扩散恢复**: 3 篇（RDDM、R3、MambaRaw）★新增
- **RAW 域 3D 重建**: 3 篇（HDRSplat、LE3D、Dark3R）★新增
- **RAW 域多模态融合**: 1 篇（NEC-Diff）★新增
- **RAW 域跨传感器翻译**: 1 篇（MERIT）★新增
- **RAW 域视频处理**: 1 篇（RawVSR）★新增
- **任务感知 ISP**: 3 篇（GenISP、Rho-Vision、DRIFT）★新增

## 核心发现

1. **RAW 域感知在低光/复杂环境下显著优于 sRGB**：实例分割 +3.5 AP，检测跨域性能差距 +13.6 AP
2. **参数高效调优成为主流**：Dr. RAW 仅训练 2% 骨干参数即达 SOTA；Dark-ISP 仅 0.136 MB 参数
3. **扩散模型与隐式神经表示带来新范式**：DiffuseRAW 在 SID 上达 44.93 dB PSNR；RDDM 在 RAW 域实现端到端扩散恢复
4. **RAW 数据集规模持续增长但仍为瓶颈**：AODRaw (7,785 张, 62 类) 为最大；RAWDet-7 (25K+7.6K, 5 传感器) 提供首个多场景基准
5. **跨相机泛化初步验证**：Dr. RAW 零样本迁移性能损失仅 ~2 mAP；RAWild 物理引导方法达 Multi-RAW 35.28 mAP
6. **3DGS 从 RAW 重建实现 30-4000 倍加速**：HDRSplat 30x 训练加速，LE3D 99% 训练时间缩减 + 4000x 渲染加速
7. **频域处理成为 RAW 检测新趋势**：SFAE 空间-频率跨域注意力，FreqAdapt 傅里叶域 ISP 分离
8. **RAW 域 3D 几何恢复取得突破**：Dark3R 在 SNR < -4dB 下实现 SfM，教师-学生蒸馏

## 下一步建议

1. 将 43 篇论文添加到 Paper Knowledge Base 建立可检索知识图谱
2. 基于本调研撰写 RAW2Perception 方向的全面综述论文
3. 复现 Dr. RAW 或 RAWild 核心方法进行实验验证
4. 探索 RAW 域视频时序一致性、多模态融合、自监督学习等研究缺口
5. 利用 MERIT/RawGen/ReRAW 等 RAW 数据生成方法扩充训练集
