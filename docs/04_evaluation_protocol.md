# Step 4：评测方法设计（v2 定稿：全面性 × Novelty × 跨路线公平）

> 对应飞书规划：**Data 组 Step 4** 与群内讨论共识——针对 Code vs. DiT 能力边界，建立 **「客观硬门槛 + 1:1 ROI 放大细评 + 双序盲测 Pairwise BT-Elo + 人类校准」** 的四层双轨评测体系。

---

## 1. 为什么传统评测方案会误判 Code vs. DiT？

文献调研与组内真实实验共同揭示了三个必须通过评测协议消除的偏差：
1. **RigidBench（`arXiv:2608.15555`）**：纯 DiT 视频像素结构相似度（SSIM）与 3D 物理轨迹误差呈高达 $r = 0.89$ 的正相关——**画面越流畅稳定，物理可能错得越离谱**。只打主观真实感分，会系统性偏袒“好看但做错”的 DiT。
2. **CodingVBench（`arXiv:2611.36927`）**：传统 VBench 识别类模块会**误杀 26.1% 合格的 Code 渲染视频**（因非写实风格），同时**放过约 75% 未完成动作事件的扩散视频**。
3. **组内 `Astra` 与 `MiniMax-H3` 实测教训**：
   - **Pointwise 绝对分易同分**：粗粒度单条打分时，Pure-Code 与 Hybrid 的分数容易坍缩到同一档位；必须用 **盲测 Pairwise + Bradley-Terry Elo** 拉开细粒度区分度。
   - **全图缩略图会稀释局部细节**：Hybrid 中 DiT 生成的火焰/蒸汽/贴图局部常只占画面 15%–35%，压成小图送 VLM 会丢失质感差异；必须附带 **1:1 原生分辨率 ROI 裁剪特写**。

---

## 2. 评哪些内容？—— 四大评测支柱

### 支柱一：细粒度可控性与逻辑（Track-1 确定性硬指标）
* **目标条件化 OCR + 符号分隔与时序递增校验**（`eval/ocr_eval.py`）：
  * 计算目标字符串 `Mean CER` 与命中率（自动处理 `=`、`|`、单位间空格及 `" | "` 多字段分隔子句，避免误杀规范排版）；
  * 对时间轴/阶段标签（如 `R3a_01` 的 `00:00 → 00:08`）执行 `eval_text_order` 单调递增校验，直接抓出“字像但时间逻辑错乱”的扩散幻觉。
* **定量物理与机构运动真值**（`eval/physics_gt.py` + `eval/trackers.py`）：
  * 基于解析解 / RK4 数值真值自动跟踪目标质心，计算斜坡加速度、抛体 RMSE 与高跨比、单摆周期、一维弹性碰撞动量交换比、弹跳高度衰减比 $e^2$。
* **多轮局部防漂移与跨轮累积漂移**（`eval/preservation.py`）：
  * 测量编辑 Mask 外的 `outside_mask_psnr`（$\ge 28\text{ dB}$）、`outside_mask_ssim` 与非预期改动率 `UCR`（$\le 0.08$）；第 3 轮同时强制检验 **`Turn 1 → Turn 3` 累积漂移**，并支持跨分辨率（如 `864×480` 基底 + `640×384` 局部重绘）自适应对齐比较。

### 支柱二：视觉真实感与局部质感（Track-2A + 1:1 ROI 特写）
* **自动/指定 ROI 1:1 原图特写**（`eval/roi_crops.py`）：自动提取高动态热区（`ROI-Motion`：火焰、流体、交互手部）与高细节区（`ROI-Detail`：文字、表盘、结构边），避免缩略图失真。
* **五档锚定 `0–10` 真实感与融合分**（`realism_0_10`、`seam_0_10`）：
  * `0–2`：几何崩坏或严重伪影；`3–4`：扁平矢量/塑料感程序化 CG；`5–6`：初具写实但有闪烁或贴纸感（Sticker Effect）；`7–8`：照片级光影材质，仅微瑕；`9–10`：电影/广播级真实感与无缝跨层光影融合。

### 支柱三：跨路线公平打分与网络无关效率（Accuracy-Aware + Compute Proxy）
* **防偏置准确性惩罚分（OmniEdit-Bench 公式）**：
  $$\text{JointScore} = \frac{\text{Realism}_{0\text{-}10}}{10} \times \bigl(0.25 + 0.75 \times \text{CompletionRate}\bigr)$$
  其中 $\text{CompletionRate}$ 来自每轮 **5–6 条原子二值 Yes/No Rubric**。
* **单题及格门禁（`Joint Pass`）**：`track1_pass_rate >= 0.75`（无 Track-1 项则豁免）**且** `completion_rate >= 0.75` **且** `accuracy_aware_score >= 0.65`。
* **网络无关效率代理（单独成列，不污染能力分）**：遵照组内共识，不测受网络/并发波动的墙钟耗时与 API 账单，仅报告确定性重算代价：`dit_calls`、`dit_pixel_fraction`（被 DiT 重绘的像素×帧占比）与 `frames_reused_from_prev_turn`（改稿复用比例）。

### 支柱四：三轴双序盲测 Pairwise Arena + Bradley-Terry Elo（Track-2B 核心新增）
* **AB / BA 双序盲评消除位置偏置**（`eval/pairwise_elo.py`）：每对对比视频隐藏模型名并生成“对齐关键帧 + 1:1 ROI 放大 + Track-1 证据卡”拼图，分别以 `(A, B)` 与 `(B, A)` 两序独立裁判；双序一致才记 `Win/Loss`，矛盾记 `Tie`。
* **三轴解耦投票**：每对对比独立评三票——**`Ctrl-Win`（可控与逻辑）**、**`Real-Win`（ROI 视觉真实感）**、**`Overall-Win`（综合与融合）**。
* **阶序无关 Bradley-Terry MLE → Elo（含 1000 次 Bootstrap 95% CI）**：对胜负矩阵用 MM 迭代求解 Bradley-Terry 最大似然强度 $\theta_i$，映射为均值 1000 的 Elo 分：
  $$E_i = 1000 + 400 \log_{10}\!\left(\frac{\theta_i}{\text{geomean}(\theta)}\right)$$
  分别统计整体及 `R1 / R2 / R3` 分区排行榜，彻底消除跨路线单轴掩盖与 Pointwise 同分问题。

---

## 3. 由谁评测？—— 三级协同评估器与人类工作台

| 层级 | 模块 / 工具 | 职责 | 校验结果（已实测） |
|---|---|---|---|
| **Tier 1：客观程序裁判** | `eval/physics_gt.py`、`eval/trackers.py`、`eval/ocr_eval.py`、`eval/preservation.py` | 物理轨迹/周期/碰撞/弹跳、OCR 及递增时序、Mask 外 PSNR/UCR/累积漂移 | `Diag_Exact_Code` = **100.0%** vs `Diag_Drifted_Physics` = **0.0%**；Real `MiniMax-H3` 60 题已产出全量 Track-1 诊断 |
| **Tier 2：ROI 增强型 VLM-as-a-Judge & Arena** | `eval/vlm_judge.py`、`eval/roi_crops.py`、`eval/pairwise_elo.py` | 原子 Rubric + 锚定 0–10 分；AB/BA 盲测拼图 + 三轴 BT-Elo | 支持 `gemini`（可选原生视频 `VLM_SEND_VIDEO=1`）、`openai_compat`、`file_import` |
| **Tier 3：交互式人类盲标与校准** | `audit/eval_workbench.html`、`audit/human_calibration.py` | 24 题分层盲标 + 盲测 Arena 人工投票 + 实时 JS BT-Elo 解算 | 报告 Krippendorff's $\alpha$（目标 $\ge 0.80$）、Pairwise Agreement 与 Spearman $\rho$ |
