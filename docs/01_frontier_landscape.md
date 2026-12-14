# Step 1：2026 前沿 Code 与 DiT 能力边界调研综述

> 配套数据矩阵：[benchmark_matrix.csv](../survey/benchmark_matrix.csv)（95 篇核验文献）｜完整综述：[related_work_survey.md](../survey/related_work_survey.md)

## 1. 为什么必须瞄准 2026 前沿模型，淘汰“玩具级任务”？

早期的 Toy 任务（单色圆球匀速移动、3 秒单行大字、简单几何平移）在 2026 年的评测语境下已经失效：
1. **前沿 Pure DiT（如 MiniMax-H3、Veo 3.1、Seedance 2.5、Wan 2.x）** 已经能够轻松生成视觉逼真、甚至带偶发可读短词的 5 秒常规片段；只有**高密度数值约束、多步因果/物理守恒、长程精确排版与多轮局部锁死编辑**，才能稳定击穿其概率生成上限。
2. **前沿 Pure Code（如 Claude/GPT/Gemini 驱动 Manim、Remotion、Three.js、Blender `bpy`）** 已经能稳定写出单幕数学动画与基础 3D 场景（Render Pass@1 > 90%）；只有**非刚体有机表现（微表情、手部灵巧接触、流体/火焰/毛发、自然大气光影）**以及**高频跨层耦合**，才是其难以逾越的物理与审美天花板。

因此，CodeDiT-Bench 的每一道题都必须直指**前沿模型的真实断点**。

---

## 2. 2026 前沿 Pure Code 与 Pure DiT 真实能力天花板

### 2.1 前沿 Pure Code 的优势区与断点
* **实证基线**：`Code2Video-Compass`（arXiv:2610.28416，2,104 任务）、`FrontierVideo`（arXiv:2611.39988，100 任务）、`BlenderWorld`（arXiv:2610.23986，223 任务）、`MotionGraphicsBench`（arXiv:2611.10592，100 实例）、`TheoremExplainBench`（arXiv:2502.19400）。
* **优势区**：
  * 精确公式推导、多序列实时联动图表、确定性 UI 状态机、参数化几何与机构传动比（零像素漂移）。
  * 参数修改几乎零增量代价（只改脚本参数并重渲染，无需重新采样像素）。
* **真实断点**：
  * **有机写实与生物细节天花板**：`Code2Video-Compass` 显示在 *Illustrative & Character Narrative* 与 *3D Motion* 类目中，模型质量随 Construction / Dynamic Animation 复杂度急剧下滑；人体皮肤次表面散射、发丝、布料物理褶皱、面部微表情与手部接触难以用程序化脚本达到电影级写实。
  * **多元素运动耦合瓶颈**：`FrontierVideo` 显示即使强 Coding Agent 在 *Motion Fusion* 任务上最高分仍 ≤ 26.4/100，且端到端试错耗时极高。
  * **流体与开放环境开销**：写入海浪、火焰湍流、真实街道人群环境会导致代码量与 3D 资产开销爆炸。

### 2.2 前沿 Pure DiT 的优势区与断点
* **实证基线**：`VBench-2.0`（arXiv:2503.21755）、`RigidBench`（arXiv:2608.15555）、`PhyGenBench`（arXiv:2410.05363）、`VideoPhy-2`（arXiv:2503.06800）、`VTR-Bench`（arXiv:2610.01499）、`TextVBench`（arXiv:2610.13412）、`ChatVE-Bench`（arXiv:2611.35928）。
* **优势区**：
  * 单次高视觉密度写实场景（自然风景、动物毛发、流体飞溅、复杂火光/体积光、全身人物表演与微表情）。
* **真实断点**：
  * **定量物理与守恒律失效**：`RigidBench` 证明纯 DiT 的视觉结构相似度（SSIM）与 3D 物理轨迹误差呈现高达 `r = 0.89` 的正相关——**画得越像，物理轨迹往往越错**；`VideoPhy-2` 中强模型在“语义+物理常识联合通过率”上仍远低于 50%。
  * **密集屏幕文字与精确数值**：`VTR-Bench` 评测 11 个前沿视频模型后指出，动态多词、公式、实时数值读数仍存在极高词错误率（WER）；`CodeV` 也承认全屏条件 DiT 仍容易丢失小字清晰度。
  * **组合计数、顺序与长程状态记忆**：`T2V-CompBench`（arXiv:2407.14505）与 `CodeVid-Bench` 指出多目标严格时间表、多镜头跨视角物体状态持久保持是纯文本 DiT 的高频失效区。
  * **多轮局部改稿的累积漂移**：`ChatVE-Bench`（144 会话×5–8 轮）与 `Memory-V2V`（arXiv:2601.16296）揭示纯像素空间迭代修改极易覆盖历史编辑并引发背景漂移。

---

## 3. 与最相近前沿工作的差异定位

| 相近工作 | 核心路线 / 评测范围 | 我们的差异化贡献 |
|---|---|---|
| **CodeV / CodeVid-Bench** (`2612.07890`) | 方法论文；用 Three.js 代理 → 扩散全屏重绘（对应单一 W6 路线），60 题 | 1) 我们是**范式无关的能力边界基准**，同时覆盖 Pure-Code、Pure-DiT 与 W3/W4/W5/W6 四类 Hybrid；2) 引入**多轮局部改稿与框外锁死**；3) 不绑死全屏重绘（全屏重绘易丢清晰文字） |
| **Video-Coder** (`2611.09894`) | RL 训练 Blender `bpy` 草稿视频引导 MiniMax-H3 | 方法工作，借用 PhyGenBench/VBench-2.0，无独立多能力象限基准与局部编辑评测 |
| **VideoCoCo** (`github.com/micky-li-hd/VideoCoCo`) | Blender 灰模物理 CoT → OmniWeaving 重绘，8 个物理 toy case | 聚焦物理单轮重绘；无符号/UI/人像对照与多轮编辑 |
| **Code2Video-Compass** (`2610.28416`) | 2,104 题通用代码视频（HTML/SVG/Three.js/Remotion） | 仅测**纯 Code 单轮**，无 DiT 基线与 Hybrid 耦合任务 |
| **ChatVE-Bench** (`2611.35928`) | 144 会话多轮对话式视频编辑 | 仅测**纯像素域 V2V** 编辑，无参数化 Code 层与跨范式对照 |
| **CodingVBench** (`2611.36927`) | 诊断评估器在 code-rendered vs pixel-generated 上的偏差 | 只评“评估器本身”（120 prompts），不是面向生成系统的任务基准 |

结论：**目前没有任何一个基准能够在同一套任务与跨路线公平评测协议下，同时刻画 Pure Code、Pure DiT 以及多类 Hybrid（W3–W6 + 多轮局部编辑）的精确能力边界。**
