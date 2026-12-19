# CodeDiT-Bench v2 完整评分流程与实操指南（组内速查版）

> 一句话定位：**我们用同一套零剧透题库同时回答三个问题——「按要求画准了没有（Track-1 + Ctrl）？局部放大真不真（ROI Realism 0–10）？多轮改稿锁没锁死、多路线放到一起盲测谁赢（Preservation + 3 轴 Pairwise BT-Elo）？」**

---

## 1. 全流程一图看懂

```mermaid
flowchart LR
    A["1. 题库清单<br/>tasks/v1 (60题) / v1_full (120题)"] --> B["2. 参评系统生成视频<br/>Pure-Code / Pure-DiT / Hybrid H1..H6"]
    B --> C["3. 标准提交物<br/>submission.json + .mp4<br/>(含 compute_proxy)"]
    C --> D["4a. Track-1 客观硬算<br/>OCR+时序 / RK4物理 / Mask外PSNR&amp;UCR"]
    C --> E["4b. ROI 1:1 放大 + Track-2A<br/>5-6条 Yes/No Rubric + 0-10 Realism"]
    D --> F["5. 联合门禁 &amp; 防偏置总分<br/>Joint Pass + Accuracy-Aware"]
    B --> G["4c. Track-2B 双序盲测 Arena<br/>AB/BA 消偏 + 三轴投票(Ctrl/Real/Overall)"]
    D -.附客观证据卡.-> G
    G --> H["6. 阶序无关 BT-Elo ± 95% CI<br/>+ compare_systems.py 能力边界矩阵"]
    F --> H
    G -.人工复核 / 24题校准.-> I["7. 交互式工作台 eval_workbench.html<br/>Krippendorff alpha &amp; Pairwise Agreement"]
```

---

## 2. 四步核心评分明细（含真实案例与踩坑修复）

### 第一步：Track-1 确定性客观程序裁决（机器硬算，零偏置）

| 检查项 | 对应脚本 | 量测方式 | 通过门槛 |
|---|---|---|---|
| **文字 / 公式 / 读数 + 时序** | `eval/ocr_eval.py` | `rapidocr_onnxruntime` 抽帧测 CER（自动兼容 `=`/`|` 空格省略与 `" | "` 分隔子句），新增 `eval_text_order` 核查时间戳单调顺序 | 必选字符串全命中且平均 `CER ≤ cer_max`；时序发现率 $\ge 80\%$ 且单调 |
| **定量物理真值（RK4）** | `eval/physics_gt.py` + `eval/trackers.py` | 自动追踪色块质心并核对斜坡加速度、抛体 RMSE、单摆周期、弹性碰撞交换比、弹跳衰减比 $e^2$ | 如轨迹 `RMSE ≤ 0.08`、周期误差 `≤ 12–15%`、弹跳峰值 $\ge 3$ 且衰减误差 `≤ 30%` |
| **多轮局部防漂移（`R3c`）** | `eval/preservation.py` | Turn 2 测相邻帧，Turn 3 额外测 `Turn 1 → 3` 累积漂移；跨分辨率编辑自动对齐比较 | Mask 外 `PSNR ≥ 28 dB` 且 `UCR ≤ 0.08` 且改动占比 `≤ 45%` |

> **真实跑分实证**：`MiniMax-H3-FL2VA-Q4_K` 在 `v1 Core` 全量 **60 题 / 76 轮**实测中，`R1_pure_code` Track-1 仅 **27.3%**（OCR 52 项仅 **17.3%**，`Mean CER = 0.2906`），`R3_hybrid` 仅 **18.4%**（RK4 定量物理 7 项 **0.0%**，多轮防漂移 16 项 **56.2%**）。而在 3 路线对照夹具上，`Diag_Exact_Code` 与 `Diag_Hybrid_Textured` 均为 **100.0%**，`Diag_Drifted_Physics` 为 **0.0%**。

### 第二步：Track-2A ROI 放大与锚定 `0–10` Pointwise 评分

* 解决“320px 缩略图看不清局部火焰/表盘质感”的问题：`eval/run_eval.py` 现自动生成总览 + **1:1 原生分辨率 ROI 放大图（`*_roi.png`）**并同步送入 VLM。
* 采用 **0–10 锚定标尺**（`0–2` 崩坏、`3–4` 扁平纯代码/塑料感、`5–6` 半写实带贴纸感/微漂移、`7–8` 照片级、`9–10` 电影广播级）配合 **OmniEdit 准确性惩罚分**：
  $$\text{JointScore} = \frac{\text{Realism}_{0\text{-}10}}{10} \times \bigl(0.25 + 0.75 \times \text{CompletionRate}\bigr)$$
* **单题 `Joint Pass = True`**：Track-1 $\ge 0.75$（无 Track-1 则豁免）且 VLM `CompletionRate` $\ge 0.75$ 且 `JointScore` $\ge 0.65$。

### 第三步：Track-2B 双序盲测 Pairwise Arena + Bradley-Terry Elo（解决同分问题）

* **为什么必须加 Pairwise**：组内测试中“纯 Code 火焰 vs H3 火焰+Code 补全”分别打分极易打平，放一起盲测或看 ROI 特写就能立判高下。
* **防位置偏置机制**：对每对 `(系统 A, 系统 B)` 同时评正序 `(A, B)` 与交换后的反序 `(B, A)`，仅两次投票一致才计胜负，矛盾计 `Tie`。
* **三轴解耦投票**：每次盲测同时投出 **`Ctrl-Win`（可控/逻辑，附 Track-1 数据卡）**、**`Real-Win`（1:1 ROI 真实感）**、**`Overall-Win`（综合与融合）**。
* **阶序无关 BT-Elo**：用 Bradley-Terry 最大似然估计求解全局强度并做 1000 次 Bootstrap 给 **95% 置信区间**，分阵营输出 `Elo(R1)`、`Elo(R2)`、`Elo(R3)` 与总榜。

### 第四步：交互式人类评审与校准工作台（打开即用）

我们制作了零依赖、支持本地浏览器直接双击打开的自包含工作台：
* **[audit/eval_workbench.html](../audit/eval_workbench.html)**（基于实测 60 题 + 真实 `MiniMax-H3` 样例对比 + 物理对照构建）：
  * **Tab 1（总览与 2D Pareto 图）**：四层评分体系、60 题核心指标、实时 BT-Elo 榜与“可控性 × 真实感”二维前沿图；
  * **Tab 2（盲测 Pairwise Arena）**：支持隐藏/揭晓模型名、AB/BA 一键互换、Track-1 证据卡折叠查看、三轴点击投票并**浏览器内实时重算 BT-Elo**；
  * **Tab 3（60 题实测成绩单）**：按范式/通过率/24 题校准抽样筛选，展开看接触表、Turn 1→3 累积漂移与双语原子 Rubric；
  * **Tab 4（一键导出）**：导出 `pairwise_human_votes.json` 与 `pointwise_human_rubrics.json` 直接回流脚本算分。

---

## 3. 组内一键实操命令速查

| 你想做什么 | 直接运行命令（在 `CodeDiT-Bench/` 根目录） |
|---|---|
| **静态验题 + 评测引擎单元测试** | `python validate.py --split all`<br/>`python test_eval.py` |
| **单系统客观评估 + 自动生成 ROI 放大图** | `python -m eval.run_eval --tasks tasks/v1 --submissions submissions/sysA --out reports/sysA` |
| **挂接多模态 VLM 产出完整 `Joint Pass` 分** | `python -m eval.run_eval --tasks tasks/v1 --submissions submissions/sysA --out reports/sysA --vlm-backend gemini`（配 `GEMINI_API_KEY`，可选 `VLM_SEND_VIDEO=1`；或 `openai_compat` / `file_import`） |
| **跑多系统盲测 Pairwise Arena + BT-Elo** | `python -m eval.pairwise_elo --tasks tasks/v1 --systems PureCode=submissions/C PureDiT=submissions/D Hybrid=submissions/H --reports PureCode=reports/C PureDiT=reports/D Hybrid=reports/H --out reports/arena --backend gemini` |
| **导入工作台导出的手工盲测投票算 BT-Elo** | `python -m eval.pairwise_elo --tasks tasks/v1 --systems ... --out reports/arena_human --backend file_import --import-votes pairwise_human_votes.json` |
| **生成能力边界总表（含确定性代理与 BT-Elo）** | `python -m eval.compare_systems --reports reports/C reports/D reports/H --arena reports/arena/arena_results.json --out reports/boundary_matrix.md` |
| **重建交互式评审工作台 `eval_workbench.html`** | `python audit/build_eval_workbench.py` |
| **计算 3 人人类盲标一致性（$\alpha / \kappa / \rho$）** | `python audit/human_calibration.py --annotations rater1.json rater2.json rater3.json --out audit/calibration_report.json` |
