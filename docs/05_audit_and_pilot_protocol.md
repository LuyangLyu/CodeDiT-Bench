# Step 5：扩充、验题与前沿试跑协议（v0 → v1）

> 对应飞书规划：**Data 组 Step 5**——“a. 出题：正交维度，3d 资产…；b. 验题：去重、物理合理…；c. 跑题：混合题真能把纯 code / dit 难住吗？”

## 5a. 扩充到 200 题的正交扩展与资产管理

1. **正交扩展矩阵**：
   * 从 v0（30 题）扩展至 v1（200 题）时，按 `docs/02_taxonomy.md` 的 11 个子类均摊扩题，并在每个子类内部按 `duration_tier`（`5s / 8-10s / 12-15s`）与 `asset_type`（`text_only / ref_image / svg / mesh_cc0`）做拉丁方/均匀采样。
2. **开源资产规范（`assets/registry.json`）**：
   * 所有参考底图、矢量 SVG、3D 网格（如机械齿轮、相机路径、参考物体）必须登记在 `assets/registry.json` 中，并通过 `schema/asset.schema.json` 校验。
   * 仅允许 `CC0`、`MIT`、`Apache-2.0` 或仓库脚本**程序化自生成（procedural）**资产，严禁引入版权不明的商业素材。

## 5b. 三级验题审计流程（Audit Pipeline）

1. **自动化静态审计（`python validate.py`）**：
   * Schema 合规性（`task.schema.json` & `asset.schema.json`）。
   * **中立性词表检查（Prompt Neutrality Lint）**：拦截 `Manim / Blender / Three.js / Remotion / DiT / ControlNet / H3 / Wan / Veo / Seedance` 等泄题词。
   * **指令去重（Deduplication）**：计算所有 Turn-1 指令的 token Jaccard 相似度，阈值 `< 0.60`（超阈值强制重写或合并）。
   * **Rubric 完备性**：每轮必须具备 $\ge 5$ 条原子化 Yes/No Rubric。
   * **物理数值自洽核验**：所有 `physics_ref` 题目的期望数值（加速度、apex、射程、周期、碰撞后速度、弹跳衰减比）必须与 `eval/physics_gt.py` 的解析/RK4 数值解偏差 `< 1%`。
2. **盲审质检**：由未参与出题的组员（如 `zihan` / `luyang` 交叉审阅）检查是否存在歧义、多解或“无需跨层耦合即可蒙混过关的捷径”。
3. **试跑淘汰（Pilot Filtering）**：见 5c，若某 `R3_hybrid` 题目被某个单一前沿基线轻松同时通过精确性与真实感门槛，则提升其耦合复杂度或移出 Hybrid 集。

## 3. 量化公平性对照协议（Quantization Fairness Protocol）

为回应顶会审稿人对“本地 Q4 量化可能压低 DiT 基线表现”的潜在质疑，本基准采用 **开发全跑量化 + 校准子集对齐未量化/官方 API** 的两阶段规则：
1. **本地研发阶段**：`kemove`（2×RTX 3090）通过 `stable-diffusion.cpp` 运行量化 `MiniMax-H3 (FL2VA Q4_K)`，用于快速验证整套管线端到端跑通与暴露系统性断点（如公式错误、动态 HUD 序列失效、物理轨迹误差）。
2. **投稿主表定稿阶段**：在分层抽样的 **`audit/calibration_split_24tasks.json`（24 题，覆盖 11 个子类）** 上，必须同步跑一次**未量化 FP16/BF16（学校大卡机/GCP）或官方闭源 API（Veo / Seedance / MiniMax H3 官方）**，并排报告 `Q4_K` 与 `FP16/API` 的指标差值，证明能力边界跃迁源于范式结构而非低比特量化失真。

---

## 4. 前沿试跑（Sanity Check）执行方案

### 1. 不再用弱模型做无效试跑
* 如 `docs/kemove_h3_feasibility.md` 实测所示，`kemove` 已通过 `sd.cpp` GGUF Q4_K + CPU offload 跑通 **MiniMax-H3**，彻底淘汰 CogVideoX-2b 等弱参数旧模型。
* 正式试跑矩阵应直接对齐 2026 前沿系统：
  * **Pure-Code 前沿基线**：强 Coding Agent（Claude / GPT / Gemini）+ Manim / Remotion / Three.js / Blender `bpy`（可参考 `Code2Video-Compass` / `FrontierVideo` 框架）。
  * **Pure-DiT 前沿基线**：**MiniMax-H3**（待 `zhipeng` 在学校大卡机/华为侧打通 HTTP 服务）、**Veo 3.1**、**Seedance 2.5**、**Wan 2.x**。
  * **单一路线 Hybrid 对照**：**VideoCoCo**（Blender 灰模 → OmniWeaving 重绘）、**CodeV**（Three.js 代理 → 扩散渲染，W6 对照）。
  * **动态路由 Pipeline（Method 组目标）**：按任务特征在 W1–W6 间路由与局部编辑。

### 2. Hybrid 必要性认证标准（Certification Rule）
对每道待认证的 `R3_hybrid` 题目：
* 记 `Pass_Control(s)` 为 Track 1 + 控制类 Rubric 通过率，`Realism(s)` 为真实感与无缝融合评分。
* 当且仅当：
  1. Pure-Code 基线不达标（通常在 `Realism` 或 `Seam` 上显著低于阈值），**且**
  2. Pure-DiT 基线不达标（通常在 `Pass_Control`、物理真值、OCR 或多轮 `UCR` 上显著低于阈值），**且**
  3. 至少一种 Hybrid 路径（W3/W4/W5/W6）同时跨过 `Pass_Control` 与 `Realism` 阈值，
  该题才获得 **`hybrid_certified: true`** 标签，正式收入论文主表。
