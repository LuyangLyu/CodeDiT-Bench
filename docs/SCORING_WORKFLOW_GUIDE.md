# CodeDiT-Bench 完整评分流程与指标指南（大白话速查版）

> 一句话总结：**我们不搞“画质好就第一”的唯美榜单，而是用同一套无工具剧透的题目，同时检查三个核心问题——“按要求画准了没有（Track 1+2）？看起来真不真（Realism）？该锁死的地方锁住了吗、重算了多少像素（Preservation & Re-Compute）？”**

---

## 1. 全流程一图看懂

```mermaid
flowchart LR
    A["1. 题目清单<br/>tasks/v1/manifest.jsonl<br/>(零真值泄露)"] --> B["2. 参评系统生成视频<br/>Pure-Code / Pure-DiT / H1..H6"]
    B --> C["3. 标准提交物<br/>&lt;task&gt;_t1.mp4 + .json<br/>(含 compute_proxy)"]
    C --> D["4a. Track 1 客观程序裁决<br/>物理轨迹 / RapidOCR / 多轮UCR"]
    C --> E["4b. Track 2 证据接地 VLM<br/>6帧接触表 + 5条Yes/No Rubric"]
    D --> F["5. 联合门禁与防偏置总分<br/>Joint Pass + Accuracy-Aware"]
    E --> F
    F --> G["6. 能力边界对比矩阵<br/>compare_systems.py<br/>R1/R2差值 · Hybrid增益 · 动态路由上限"]
    E -.抽样20%双盲复核.-> H["7. Track 3 人类校准<br/>Krippendorff's alpha &gt;= 0.80"]
```

---

## 2. 四步核心评分是怎么算的？（带真实算分例子）

### 第一步：Track 1 确定性客观程序裁决（机器硬算，零裁判偏置）

程序不看视频“美不美”，只对能数学化测量的硬约束做 `True / False` 通过率统计（`track1_pass_rate`）：

| 检查项 | 对应脚本 | 具体怎么量？ | 通过标准（示例） |
|---|---|---|---|
| **定量物理真值** | `eval/physics_gt.py` + `eval/trackers.py` | 自动跟踪红/蓝/绿/橙等目标像素质心，跟物理解析解或 RK4 数值解比对：<br/>• 斜坡加速度 `a = g(sinθ - μcosθ)`<br/>• 抛体轨迹 `RMSE` 与高跨比 `apex/range`<br/>• 单摆周期 `T`、弹性碰撞速度交换比、弹跳高度衰减比 `e²` | 误差在容差内（如轨迹 `RMSE ≤ 0.08`、周期误差 `≤ 15%`、碰撞动量交换比 `0.65–1.35`） |
| **文字 / 公式 OCR** | `eval/ocr_eval.py`（`rapidocr_onnxruntime`） | 均匀抽 8 帧跑 OCR，计算要求字符串（如 `'ALT 1,420 m'`、`'f(t) = 4/pi * sum sin(n*t)/n'`）的最小字符错误率 `CER` | **全部必需字符串都要命中**且平均 `CER ≤ cer_max`（通常 `0.03–0.05`） |
| **多轮局部防漂移** | `eval/preservation.py` | • 第 2 轮：对比 `Turn 1 → Turn 2`，自动推理（或按掩码）切出编辑区，统计**编辑框外**的 `PSNR` 与非预期改动率 `UCR`（变化幅度 `> 0.05` 的像素比例）<br/>• **第 3 轮（本课题重点）**：额外用 `eval_cumulative_drift` 对比 **`Turn 1 → Turn 3`**，抓出纯像素模型每轮轻微模糊、三轮叠加后全图漂移的问题 | `outside_mask_psnr ≥ 28 dB` 且 `UCR ≤ 0.08` 且改动面积占比 `≤ 45%`（第 3 轮需相邻轮与累积两项全过） |

> 💡 **真实案例**：在 `kemove` 上实测 `MiniMax-H3 (Q4_K)` 跑 `R3d_02`（庭院 45° 红球抛体），虽然视频看着极流畅（`motion_smoothness = 0.974`），但红球只出现了 `50%` 帧且轨迹高飞失真（`gt_shape_rmse_norm = 0.129 > 0.08`），**Track 1 直接判 `0.0%` 不及格**。

---

### 第二步：Track 2 证据接地的多帧 VLM-as-a-Judge（只问原子客观事实，不打模糊总分）

为什么不学老基准直接让 GPT/VLM 打 1–5 分？调研文献给出两个硬教训：
- **`RigidBench`（2608.15555）**：纯 DiT 画质越好（SSIM 越高），3D 物理轨迹往往错得更离谱（正相关 `r = 0.89`），唯画质打分会把“好看但物理全错”的视频捧成高分。
- **`CodingVBench`（2611.36927）**：传统分类器因为风格差异会**误杀 26.1% 合格的 Code 视频**。

因此，CodeDiT-Bench 每道题每一轮都配有 **5–6 条原子级 Yes/No Rubric**（覆写五个维度：`controllability`、`physics`、`preservation`、`realism`、`seam`），并采用 **准确性惩罚联合分（OmniEdit-Bench 公式）**：

$$\text{JointScore} = \text{Realism}_{[0,1]} \times \bigl(0.25 + 0.75 \times \text{CompletionRate}\bigr)$$

#### 🧮 算分实例（一眼看懂为什么“好看但做错”拿不到高分）
假设某题共 5 条 Rubric，对比两个输出：
1. **Pure-DiT 画得很逼真，但 5 条只对了 1 条**（`Realism = 1.0`，`CompletionRate = 1/5 = 0.20`）：
   - $\text{JointScore} = 1.0 \times (0.25 + 0.75 \times 0.20) = \mathbf{0.40}$（直接被罚到不及格！）
2. **Hybrid 精准完成全部 5 条控制要求且自然融合**（`Realism = 0.90`，`CompletionRate = 5/5 = 1.0`）：
   - $\text{JointScore} = 0.90 \times (0.25 + 0.75 \times 1.00) = \mathbf{0.90}$

---

### 第三步：单题联合及格判定（`Joint Pass`）

当启用 VLM/人工打分（`status == "ok"`）时，一道题必须**同时过两道门槛**才算通过（`joint_pass = True`）：
1. **硬可控性过关**：`track1_pass_rate >= 0.75`（若该题全是 VLM 约束无 Track-1 项则豁免此项）；**且**
2. **语义与真实感过关**：`VLM completion_rate >= 0.75` **且** `accuracy_aware_score >= 0.65`。

---

### 第四步：跨系统能力边界对比与“网络无关效率”（论文主表输出）

在运行 `eval/compare_systems.py` 汇总多个参评系统（如 Pure-Code `C` vs. Pure-DiT `D` vs. Hybrid `H1..H6`）时，除了按 **3 大阵营 × 11 个子类**列出矩阵外，还会自动算出 4 个直击飞书课题主旨的核心指标：

1. **效率只看“确定性重算代理”（不测网速/美元账单，遵照 `epsilon` 建议）**：
   - `dit_calls`：调用扩散模型次数（Pure-Code 第 3 轮文字改动 = `0`）
   - `dit_pixel_fraction`：真正动用 DiT 重算像素的面积×帧比例（全屏生成 = `1.0`，局部修复/W5 仅需 `0.1–0.2`）
   - `frames_reused_from_prev_turn`：多轮改稿时直接复用上一轮未改动帧的比例（越高越省算力且越不漂移）
2. **范式主控差距**：
   - $\Delta_{R1} = \text{Score}_C(R_1) - \text{Score}_D(R_1)$（证明 Pure-Code 统治区）
   - $\Delta_{R2} = \text{Score}_D(R_2) - \text{Score}_C(R_2)$（证明 Pure-DiT 统治区）
3. **Hybrid 协同净增益**：
   - $\Delta_{R3} = \max_H \text{Score}_H(R_3) - \max(\text{Score}_C(R_3),\, \text{Score}_D(R_3))$（证明必须结合）
4. **动态路由理论上限（`Dynamic Routing Oracle Upper Bound`）**：
   - 在全部 11 个子类中每行取所有单一工作流（`C / D / H1..H6`）的最优分数求和均值，对比“最强单一固定系统”——差值直接量化你们 **Method 组动态路由能多拿多少分**。

---

## 3. 人类双盲校准（Track 3，投稿必做）

为了证明 VLM Judge 和程序评估跟人类审美/常识高度一致，投稿前需抽样 **20% 分层样本（24 题，清单在 `audit/calibration_split_24tasks.json`）**，由 3 位同学互盲打开 [benchmark_explorer.html](file:///d:/OneDrive/Studying/USTC/CodeDiT-Bench/audit/benchmark_explorer.html) 的第 4 页签 `Human Blind-Audit` 勾选打分并导出 JSON，再用脚本一键算出审稿人要看的一致性统计量：
- **Krippendorff's $\alpha$**（目标 $\ge 0.80$）
- **两两 Cohen's $\kappa$** 与 **Human-vs-Auto Agreement（%）**

---

## 4. 组内一键实操命令速查

| 你是谁 / 想做什么 | 直接运行命令（在 `CodeDiT-Bench/` 根目录） |
|---|---|
| **Data 组：静态验题（含 SHA-256 与 `<1%` 物理真值核验）** | `python validate.py --split all` |
| **Method / Infra 组：生成视频后对单个系统打分**（先只跑 Track 1 客观项） | `python -m eval.run_eval --tasks tasks/v1 --submissions submissions/sysA --out reports/sysA` |
| **挂接 VLM API 产出完整 Joint Pass 分数**（支持 OpenAI 兼容或 Gemini 或本地导入 JSON） | `set VLM_API_BASE=https://.../v1 && set VLM_API_KEY=... && set VLM_MODEL=gpt-4o`<br/>`python -m eval.run_eval --tasks tasks/v1 --submissions submissions/sysA --out reports/sysA --vlm-backend openai_compat`<br/>*（或用 `--vlm-backend gemini` 配 `GEMINI_API_KEY`，或 `--vlm-backend file_import` 配 `VLM_IMPORT_JSON`）* |
| **多系统对比生成能力边界表（C vs D vs H1..H6）** | `python -m eval.compare_systems --reports reports/PureCode reports/MiniMaxH3 reports/HybridW3 --out reports/boundary_matrix.md` |
| **Data 组：计算 3 人人类校准一致性（$\alpha / \kappa / \rho$）** | `python audit/human_calibration.py --annotations rater1.json rater2.json rater3.json --out audit/calibration_report.json` |
