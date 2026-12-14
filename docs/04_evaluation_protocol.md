# Step 4：评测方法设计（全面性 × Novelty × 跨路线公平）

> 对应飞书规划：**Data 组 Step 4**——“针对不同的任务，造出来评测的方式，评哪些内容？由谁评测？首先要确保全面，其次要提升 novelty”。

## 1. 为什么常规评测方案会误判 Code vs. DiT？

文献调研揭示两个必须用协议设计解决的系统性陷阱：
1. **RigidBench (`arXiv:2608.15555`)**：纯 DiT 视频的像素结构相似度（SSIM）与 3D 物理轨迹误差呈高达 `r = 0.89` 的正相关——画面越逼真、结构越稳定，物理轨迹可能错得越离谱。**只用画质分或 VLM 主观印象分，会系统性偏袒“好看但物理错”的 DiT。**
2. **CodingVBench (`arXiv:2611.36927`)**：传统 VBench 的识别类模块会**误杀 26.1% 合格的 Code 渲染视频**（因渲染风格差异），同时**放过约 75% 未完成动作事件的扩散视频**。**跨路线比较禁止直接沿用旧 VBench 语义分类器。**

---

## 2. 评哪些内容？—— 四大评测支柱

### 支柱一：细粒度可控性（Fine-Grained Controllability）
* **文字与数值精度**：目标条件化 OCR（CER/WER、多字符串跨帧保持率、公式/读数精确匹配），借鉴 `TextVBench` / `VTR-Bench`。
* **定量物理与机构运动**：基于 `physics_ref` 仿真真值计算：加速度相对误差、周期相对误差、弹性碰撞速度交换比、弹跳衰减比、多体轨迹 RMSE、几何传动比（`eval/physics_gt.py` + `eval/trackers.py`）。
* **时空布局与相机**：多目标计数准确率（`count_acc`）、出现顺序准确率（`order_acc`）、关键帧到达时间误差（`timing_err_s`）、起止关键帧定位一致性（`KeyFrame-Compass` 维度）、相机轨迹旋转/平移误差（DROID-SLAM `RotErr/TransErr`）。

### 支柱二：视觉真实感与有机完整性（Visual Realism & Organic Fidelity）
* **通用视觉真实感与时序稳定**：天然光照、材质反射、帧间闪烁度（`temporal_flicker_l1`）、运动平滑度（`motion_smoothness`），配合 VLM Realism Rubric / VideoScore2。
* **人体与生物解剖完整性**：手指数目、面部结构、肢体连贯性与身份/衣着跨帧保持（`VBench-2.0 Human Fidelity` 与 `CodeVid-Bench Body Integrity`）。

### 支柱三：Hybrid 与多轮改稿专属 Novelty 指标（差异化核心）
1. **跨层融合与光影一致性（Cross-Layer Seam & Lighting Coherence）**（专评 `R3a`/`R3c`）：
   * 前景 Code 层与背景 DiT 层之间的遮挡关系是否正确、色温/阴影/反光是否融为一体，拒绝廉价“贴纸感（Sticker Effect）”。
2. **局部编辑非预期改动率与跨轮累积漂移（Edit Locality & Cumulative Cross-Turn Drift）**（专评 `R3c` 2–3 轮改稿）：
   * Mask 外保真度：`outside_mask_psnr`、`outside_mask_ssim`（借鉴 `FiVE` / `VPBench`）。
   * **Unintended Change Rate（`UCR`）**：借鉴 `Vector-Bench`，统计非编辑区域中像素变化超过阈值 $\delta$ 的比例；在 Turn 3 上同时检验 **Turn 2 历史编辑是否被意外覆盖（`cumulative_drift`）**。
3. **跨轮确定性重算占比（Decoupled Re-Computation Ratio）**（网络无关的效率代理量）：
   * 遵照组内讨论，不测受网络波动影响的 API 墙钟时间与美元账单，仅记录**确定性重算代理**：`dit_calls`、`dit_pixel_fraction`（被 DiT 重绘的面积×帧占比）、`frames_reused_from_prev_turn`（改稿时复用的前轮帧比例）。这能无争议地量化 W3/W5 在局部改稿时的结构性优势。

### 支柱四：跨路线公平联合打分（Accuracy-Aware Joint Scoring）
* 借鉴 `OmniEdit-Bench` 的**准确性惩罚机制（Accuracy-Aware Penalty）**：
  $$\text{JointScore} = \text{Realism}_{[0,1]} \times \bigl(0.25 + 0.75 \times \text{TaskCompletionRate}\bigr)$$
* 同时报告**三维解耦轮廓** `(Control_Pass, Realism_Score, Preservation_Pass)`，并按 `eval/compare_systems.py` 汇总为 **Regime × System 能力边界表**，拒绝用单一均值掩盖各路线的能力断点。

---

## 3. 由谁评测？—— 三级协同评估器架构

| 层级 | 评估器角色 | 负责内容 | 客观性与成本特点 |
|---|---|---|---|
| **Tier 1：确定性程序与感知专家模型** | `physics_gt` + 颜色/目标跟踪器（CoTracker/GroundingDINO） + 目标条件化 OCR + 像素 Diff/PSNR/SSIM/UCR + SLAM | 所有可精确量化的物理量、轨迹、计数/顺序/时刻、文字、mask 外保持 | **零裁判偏置、100% 可复现**，占 v0 全部约束的 ~75% |
| **Tier 2：证据接地的多帧 VLM-as-a-Judge** | 多帧 Contact Sheet + **每轮 5–6 条原子二值 Yes/No Rubric**（支持开源 Qwen-VL / VideoScore2 或闭源 VLM API） | 复杂动作顺序、人体手脸完整性、跨层光影贴合（Seam）、真实感 | **任务完成导向**，避免被语义识别器误杀 Code 视频 |
| **Tier 3：分层人类校准审计（v1 必做）** | 3 名独立标注员双盲评测（抽取 20–30% 分层样本 × 多路线视频） | 对 Tier 1 + Tier 2 联合打分做相关性验证 | 报告 Krippendorff's $\alpha$、Spearman $\rho$ 与 Pairwise Agreement（目标 $\ge 88\%$） |
