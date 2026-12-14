# Step 7：文献精准定位与 CodeDiT-Bench 的 5 大独特学术 Insight

> 配套矩阵：[benchmark_matrix.csv](../survey/benchmark_matrix.csv)（95 篇文献）｜综述：[01_frontier_landscape.md](01_frontier_landscape.md)｜评测协议：[04_evaluation_protocol.md](04_evaluation_protocol.md)

## 1. 与 12 篇代表性前人 Benchmark 的横纵定位对比

CodeDiT-Bench 并非泛化重复“T2V 画质榜”或“单一路线代码视频榜”，而是**首个在同一套无偏任务与跨范式协议下，联合刻画 Pure-Code（`C`）、Pure-DiT（`D`）与 4 类 Hybrid（`W3`–`W6`）能力相变边界的基准**。

| Benchmark | 年份/出处 | 规模 | 测 Pure Code? | 测 Pure DiT? | 测 Hybrid (W3–W6)? | 物理仿真真值 | 多轮局部不漂移 | 确定性重算代理 | 核心盲区 / 与本课题关系 |
|---|---|---|---|---|---|---|---|---|---|
| **VBench-2.0** (`2503.21755`) | 2025 arXiv | 1,330 prompts | ✗ | ✓ | ✗ | 部分常识 | ✗ | ✗ | 纯单轮 DiT；缺精确程序控制与 Hybrid 协同维度 |
| **T2V-CompBench** (`2407.14505`) | 2025 CVPR | 1,400 prompts | ✗ | ✓ | ✗ | ✗ | ✗ | ✗ | 揭示 DiT 计数/空间/顺序组合短板，但未对比 Code 或 Hybrid 解法 |
| **PhyGenBench** (`2410.05363`) | 2024 ICML | 160 prompts | ✗ | ✓ | ✗ | VLM 分层 | ✗ | ✗ | 隐式常识评测，缺解析/RK4 定量参数真值比对 |
| **VideoPhy-2** (`2503.06800`) | 2025 ICLR | ~4,000 prompts | ✗ | ✓ | ✗ | 规则+人评 | ✗ | ✗ | 报告联合通过率偏低，但不涉及 Code/3D 耦合管线 |
| **RigidBench** (`2608.15555`) | 2026 arXiv | 3D 刚体集 | ✗ | ✓ | ✗ | 3D 轨迹 | ✗ | ✗ | 关键发现：SSIM 与轨迹误差正相关 `r=0.89`；我们据此禁用“唯画质总分” |
| **VTR-Bench** (`2610.01499`) | 2026 arXiv | 300 prompts | ✗ | ✓ | ✗ | OCR+Query | ✗ | ✗ | 专注屏幕文字渲染；我们复用目标条件 OCR 并对比 Code 叠加 vs 全屏 DiT |
| **FiVE** (`2503.13684`) | 2025 ICCV | 100 视频 / 420 对 | ✗ | ✗ | V2V | ✗ | 单轮 | Runtime | 奠定 mask 外 PSNR/SSIM 保真协议；我们拓展到多轮累积漂移 |
| **ChatVE-Bench** (`2611.35928`) | 2026 arXiv | 144 会话×5–8 轮 | ✗ | ✗ | 纯像素编辑 | ✗ | ✓ | ✗ | 仅测纯像素域多轮编辑；缺乏参数化 Code 层带来的“零重算改稿”对比 |
| **Code2Video-Compass** (`2610.28416`) | 2026 arXiv | 2,104 任务 | ✓ | ✗ | ✗ | ✗ | ✗ | ✗ | 仅测单轮 Pure Code；证明了纯 Code 在人像/3D 动效上的天花板 |
| **FrontierVideo** (`2611.39988`) | 2026 arXiv | 100 任务 | ✓ | ✗ | ✗ | ✗ | ✗ | ✗ | Pure Code *Motion Fusion* 最高仅 26.4/100；缺 DiT 与 Hybrid 对照 |
| **CodeVid-Bench (CodeV)** (`2612.07890`) | 2026 arXiv | 60 题 | 限参考 | 限参考 | 仅单一 W6 | 偏常识 | ✗ | ✗ | 绑定“Three.js 全屏扩散重绘”单一方法（W6），全屏重绘易损失小字清晰度 |
| **CodingVBench** (`2611.36927`) | 2026 arXiv | 120 prompts | 评估器 | 评估器 | ✗ | ✗ | ✗ | ✗ | 暴露旧 VBench 会误杀 26.1% Code 视频；推动我们设计原子 Rubric + 程序评估器 |
| **CodeDiT-Bench (Ours, v1)** | **2026 飞书课题** | **60 题 + 8 极小对比对** | **✓ (R1)** | **✓ (R2)** | **✓ (W3/W4/W5/W6)** | **✓ (<1% 解析/RK4)** | **✓ (2–3 轮累积 UCR)** | **✓ (网络无关代理)** | **首个统一相图级基准，直接验证“何时 Code / 何时 DiT / 何时动态 Hybrid”** |

---

## 2. 本课题（飞书计划）的 5 大独特研究 Insight

### Insight 1：用正交三维相图替代“单维总榜”——能力边界与相变临界面
行业常见榜单把“做动画的 Code”和“画电影的 DiT”分别在不同题目上打分。CodeDiT-Bench 将全部 60 题精确锚定到三维正交空间 **`Precision × Realism × Coupling`**：
- `R1_pure_code`（高控制 × 低有机写实 × 无耦合）刻画符号/UI/CAD 边界；
- `R2_pure_dit`（低硬约束 × 高有机写实 × 无耦合）刻画人手脸/流体/物理光学边界；
- `R3_hybrid`（高控制 × 高写实 × 耦合增强）按 `weak (W3) → keyframe (W4) → local_strong (W5) → global_strong (W6)` 递增，验证单一范式同时失效的必然区间。

### Insight 2：Intra-Hybrid 内部工作流分工证明“动态路由 > 任何单一固定 Hybrid 管线”
不同于 `CodeV` 只用 W6（3D proxy → 全屏重绘）或 `VideoCoCo` 只做物理灰模重绘，我们显式区分四类 Hybrid 并引入 **`Dynamic Routing Oracle Upper Bound`** 指标：
- 若 W3/W4 在局部强交互与多轮改稿（`R3c`）跌落、或 W6 全屏重绘丢掉 HUD 小字精度，论文即可用定量数据证明：**没有任何单一固定工作流（C、D、W3、W4、W5、W6）能在 11 个子类上通吃，自适应动态路由存在显著的结构性增益。**

### Insight 3：用 **8 组极小对比反例（Minimal-Contrast Capability-Flip Pairs）** 直接定位范式翻转点
借鉴 `MMVP` / `VideoPhy-2` 的对比构造思想并服务于本课题能力边界主题，`tasks/v1/contrast_pairs.json` 设计了 8 对只改变单一正交控制轴的姊妹题：
- **`C ↔ H` 翻转**（如 `CP_01`: 纯机械齿轮 `R1_05` → 叠加写实拿铁拉花流体 `R3a_09`）；
- **`D ↔ H` 翻转**（如 `CP_02`: 东京雨夜街景 `R2_05` → 叠加精确比例实时人流柱状图 `R3a_08`；`CP_06`: 自然风吹树叶 `R2_04` → `v0=6.0 m/s, 45°` 定量抛体 `R3d_02`）；
- **Hybrid 内部 `W3/W4 ↔ W5/W6` 翻转**（如 `CP_04`: 单轮 HUD `R3a_01` → 两轮蒸气变蓝雾+仪表盘调数 `R3c_01`；`CP_07`: 无摩擦 30° 钢斜坡 `a=4.905` vs 有摩擦木斜坡 `mu=0.15, a=3.631`）。

### Insight 4：用“网络无关的确定性重算代理”+“Turn 1→k 累积 UCR”量化改稿结构优势
遵照组内讨论（`epsilon` 提醒：API 耗时与账单受网络波动影响不公平），我们在 `eval/preservation.py` 与 `eval/compare_systems.py` 中：
1. 在第 3 轮编辑同时检测 **相邻轮局部性（Turn `k-1 → k`）** 与 **跨轮累积漂移（Turn `1 → k` `cumulative_ucr` / `cumulative_psnr`）**；
2. 用 **确定性重算代理**（`dit_calls`、`dit_pixel_fraction`、`frames_reused_from_prev_turn`）刻画 W3/W5 在局部改稿时相对全屏 DiT 重绘的零重算优势。

### Insight 5：防偏置双轨评估解决 `RigidBench (r=0.89)` 与 `CodingVBench (26.1% 误杀)` 陷阱
* **Track 1 确定性专家**（`physics_gt.py` 解析/RK4 + 多色跟踪 + OCR + 累积 UCR）以 `<1%` GT 误差兜底物理与文字准确性；
* **Track 2 原子化 VLM Rubric + `Accuracy-Aware Penalty`** 保证任何“画质满分的物理错题”（`JointScore = Realism * (0.25 + 0.75 * TaskCompletion)`）无法靠画质蒙混拿高分，也避免了传统 VBench 识别器对 Code 渲染样式的系统性歧视。
