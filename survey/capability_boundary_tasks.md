# Code × DiT 能力边界：任务、方案与评测指标（Step 1.5）

> 背景：师兄/师姐讨论后，先聚焦 **Code 与 DiT 的能力边界**；API 时延受网络影响，**Cost 暂不作主指标**。
> 目标：找一批 task，对比 **纯 Code / 纯 DiT / Code+DiT（多种结合）** 的评测指标，验证类似
> "人物类 Code 很差，纯 Code < 纯 DiT/结合" 与 "物理严谨类，Code+DiT > 纯 DiT" 的假设。
> 注：arXiv 编号来自检索摘要，引用前请逐条核对；"未确认"为检索中没拿到的字段。

## 1. 被测方案（"结合方式"本身是自变量）

| 记号 | 方案 | 说明 |
|---|---|---|
| **C** | 纯 Code（W1） | Manim / Remotion / Three.js / Blender 直接出片 |
| **D** | 纯 DiT（W2） | T2V / I2V 直出 |
| **H1** | 分层合成（W3） | DiT 背景 + Code 前景/文字叠加 |
| **H2** | 代码关键帧→DiT 补全（W4） | Code 画首尾帧，I2V/首尾帧补中间 |
| **H3** | 代码基底+局部重绘（W5） | Code 出基底，局部 mask 内 DiT 重绘，框外锁死 |
| **H4** | 代码代理→全屏 DiT（W6） | 3D 灰模/深度/轨迹 → ControlNet 全屏重绘（CodeV、Video-Coder 路线） |
| **H5** | 仿真引擎→DiT 渲染 | 物理引擎出轨迹（H4 的物理特例；PhysGen / NEWTON / PhysAgent 路线） |
| **H6** | 生成→诊断→修复 | DiT 出片后用程序/度量诊断，局部再生成（PhysRepair / PhysSpec 路线） |

## 2. 能力维度 × 预期（假设）× 已有证据 × 指标

> 预期记法：`>` 优于，`≈` 相当。每条都是**待验证的假设**，不是结论。

### 维度 1 人物 / 生物（外观与动作）
- **假设**：D ≳ H4 > C。纯 Code 画有机体差（人体细节、皮肤、毛发、非刚体）。
- **证据**：Code2Video-Compass（2610.28416）指出代码路线在 *Illustrative & Character Narrative*、*3D Motion* 类别上随复杂度显著掉点，存在写实/有机形体上限；CodeV（2612.07890）对高难人体动作（武术/后空翻）需路由到 text-to-motion 先验+骨骼资产才能保 Body Integrity，原生视频扩散在复杂约束下常有肢体幻觉。
- **指标**（均可自动化）：
  - VBench-2.0 Human Fidelity：Human Anatomy（ViT 异常检测，手/脸/身体）、Identity Consistency（ArcFace+RetinaFace）、Clothing Consistency（VLM 多问答）[2503.21755]
  - CodeVid-Bench 的 Action Completeness / Body Integrity / Motion Naturalness（VLM judge）[2612.07890]
  - VideoScore2 视觉质量；VLM judge 真实感
- **候选 task**：走路/跑步/挥手/做家务；两人交互（握手、传球）；复杂动作序列（≥5 个顺序动作，CodeVid-Bench 约 70% 题如此）。

### 维度 2 物理严谨
- **假设**：H5/H4/H6 > D；C 在刚体上可很强但缺写实（C ≈ H 的物理分，写实分 H > C）。
- **证据**：
  - Video-Coder（2611.09894）：Blender 草稿视频引导 MiniMax-H3，PhyGenBench 约 **+7 分**（报道值，待核实）。
  - NEWTON（2605.18396）：物理引擎+关键帧等工具，VideoPhy-2 联合通过率 LTX-Video 21.4%→29.7%，Veo-3.1 30.7%→37.4%。
  - RigidBench（2608.15555）：仿真器对照，**SSIM/画质与 3D 轨迹误差高度正相关（r=0.89）**，即画得越像、轨迹越可能不对——说明必须用仿真真值指标，不能只用画质指标。
  - PhysSpec（"Simulate, Render, Measure"，2026-12，600 刚体任务）：先仿真→扩散渲染→从像素测加速度/周期/回弹比，出"物理账单"。
  - PhysAgent（2607.16355）、PhysRepair（2610.23677）：生成-诊断-修复闭环。
- **指标**：
  - **仿真真值类**（最硬）：6-DoF 轨迹误差、接触/碰撞时刻误差、守恒量误差（能量/动量）、从像素回归的加速度/周期/回弹系数与指令值的相对误差（RigidBench、PhysSpec 做法）
  - **判分类**：PhyGenEval（PhyGenBench 2410.05363）、VideoPhy-2 joint pass（2503.06800）、Physics-IQ 的 Spatial/Spatiotemporal IoU（2501.09038）、T2VPhysBench（2505.00337，12 条物理定律）、PhyWorldBench（2507.13428，含 Anti-Physics 反物理类）
- **候选 task**：斜面滑块（给定倾角/摩擦）、抛体（给定初速/角度）、两球碰撞（给定质量）、单摆（给定摆长→周期）、骨牌连锁、液体倒入（流体，H5 难点，C 通常最弱）。
- **注意**：RigidBench 的结论决定我们**物理题必须配仿真真值**，否则 VLM judge 会偏爱"好看但不对"的 DiT 视频。

### 维度 3 精确文字 / 公式 / UI / 图表
- **假设**：C ≥ H1 ≫ D（DiT 文字易糊、会乱码）。
- **证据**：VTR-Bench（2610.01499）显示头部视频模型 WER 仍高；Code2Video-Compass 的优势类别是排版/UI/动画；CodeV 论文中承认全屏 DiT 重绘易丢清晰文字（飞书文档 W6 栏也写了这点）。
- **指标**：OCR WER/CER + 目标条件化匹配（TextVBench 的 TextVScore，2610.13412；VTR-Bench）；元素位置 IoU；数值读出误差（图表）；MotionGraphicsBench 式确定性验证程序（2611.10592）。
- **候选 task**：公式逐步推导动画、柱状图随数据变化、屏幕录制式 UI 操作、字幕/标题按时间出现。

### 维度 4 数量 / 空间关系 / 轨迹 / 时序精确
- **假设**：C ≈ H2/H4 > D。
- **证据**：T2V-CompBench（2407.14505）测数量、空间、动作/运动绑定，纯 DiT 偏弱；MotionGraphicsBench（2611.10592）用确定性验证器检查轨迹、事件协同、时序；CodeV 消融：去掉代码执行校验后 action acc 0.945→0.855、camera acc 0.924→0.833，说明程序校验对精确约束贡献大。
- **指标**：计数准确率（检测器）、目标轨迹误差（跟踪器；Tora 的 TrajError）、事件时刻误差、顺序正确率；确定性程序断言通过率。
- **候选 task**：N 个物体按指定顺序/时刻进入画面；指定路径移动；多元素同步动画。

### 维度 5 相机 / 构图控制
- **假设**：H4 > D；C 可达最精确但视觉质量受限。
- **证据**：CodeV 的相机准确率与 Seedance 2.5 并列最高（代码显式规划相机路径）；WorldScore（2504.00983）提供 DROID-SLAM 位姿误差指标；Diffusion as Shader / GEN3C 走 3D 条件路线。
- **指标**：RotErr/TransErr（SLAM 估计，CameraCtrl 2404.02101 / WorldScore）、起止构图 IoU。
- **候选 task**：指定半径环绕、推拉+摇、多镜头切换。

### 维度 6 写实环境 + 精确主体（弱耦合混合）
- **假设**：H1 > C 且 H1 > D（同时要写实与精确）。
- **指标**：**双指标同时报**——精确性（OCR/位置）+ 写实性（VideoScore2/VLM judge），以及融合边界/光影一致性（VLM + 边界区域指标）。
- **候选 task**：真实街景中的精确标牌文字；写实桌面上带精确读数的仪表。

### 维度 7 首尾状态精确、中间自然
- **假设**：H2 > D（首尾不准）且 H2 > C（过渡生硬）。
- **指标**：KeyFrame-Compass 6 指标（presence/fidelity/order/localization/persistence/uniqueness，2607.14202）+ 过渡平滑度。
- **候选 task**：两个精确构图间的有机转场；物体形态渐变（花开、冰融）且起止形态指定。

### 维度 8 局部强交互 + 多轮局部修改
- **假设**：H3 在"改稿后非修改区保持"上 > D（全重绘必漂移）。
- **指标**：mask 外 PSNR/LPIPS/SSIM（FiVE 2503.13684、VPBench 2503.05639）；修改区指令达成（VLM checklist + 准确性惩罚，OmniEdit-Bench 2608.05049）；逐轮 checklist（ChatVE-Bench 2611.35928）；Unintended Change Rate（Vector-Bench 2607.19056）。
- **候选 task**：手拿杯子倒水后改杯子颜色、改文字不动背景；3 轮连续改稿。

## 3. 汇总：Task 维度 × 方案 预期热力（假设）

| 维度 | C | D | H1 分层 | H2 关键帧 | H3 局部重绘 | H4 代理→DiT | H5 仿真→DiT |
|---|---|---|---|---|---|---|---|
| 人物/生物 | ✗ | ✓ | ◐ | ◐ | ◐ | ✓ | – |
| 物理（刚体） | ✓精度/✗写实 | ✗ | ◐ | ◐ | ◐ | ✓ | ✓✓ |
| 物理（流体/软体） | ✗ | ◐ | – | – | ◐ | ◐ | ◐ |
| 文字/公式/UI | ✓✓ | ✗ | ✓ | ◐ | ✓ | ✗(丢字) | – |
| 数量/轨迹/时序 | ✓ | ✗ | ◐ | ✓ | ◐ | ✓ | ✓ |
| 相机控制 | ✓精度 | ◐ | ◐ | ◐ | – | ✓ | ✓ |
| 写实+精确主体 | ✗ | ✗ | ✓✓ | ◐ | ✓ | ◐ | – |
| 首尾精确+中间自然 | ✗ | ✗ | – | ✓✓ | – | ◐ | – |
| 局部交互+多轮改 | ◐ | ✗ | ◐ | – | ✓✓ | ✗ | – |

（✓✓ 最强 / ✓ 较好 / ◐ 视情况 / ✗ 弱 / – 不适用。以上全部是**待试跑验证**的预期。）

## 4. 评测协议建议（避免 Cost 争议）

- **不测墙钟时间 / API 费用。** 如需保留，只在附录报告**确定性代理量**：生成帧数、DiT 调用次数、DiT 重绘面积占比（W5）、Code 迭代轮数/行数、改稿后需要重新生成的帧比例。这些与网络无关，可复现。
- **每题三类指标分开报**：① 精确/可控（程序校验为主）② 真实感（VLM/学习型 judge）③ 物理/一致性（仿真真值或判分）。避免一个总分掩盖边界。
- **自动化优先级**：确定性程序断言 > 专家模型指标 > VLM checklist > 人评（仅校准 judge 的 Spearman/PLCC）。
- **Judge 公平性**：CodingVBench（2611.36927）指出原生语义指标会**误杀代码渲染视频**（26.1% 人类判定完成的 code 视频被拒），同时**放过未完成事件的像素视频**（约 75% 失败的 MiniMax-H3 片段被接受）。→ **跨路线比较必须用"任务完成"导向的多帧 VLM judge + 程序断言，不能直接用 VBench 的识别类分数。**
- **Hybrid 题判定**：以试跑结果定标签——在该题上 C 与 D 都低于阈值、且至少一种 H 达标，才记为 Hybrid 必要题。

## 5. 可直接复用的现成题库 / 指标（避免重造）

| 维度 | 可复用 | 链接 ID |
|---|---|---|
| 物理判分 | PhyGenBench(160)、VideoPhy-2、T2VPhysBench(12 定律)、PhyWorldBench(含 Anti-Physics)、Physics-IQ | 2410.05363 / 2503.06800 / 2505.00337 / 2507.13428 / 2501.09038 |
| 物理仿真真值 | RigidBench、PhysSpec(600 刚体任务) | 2608.15555 / PhysSpec 2026-12（ID 未确认） |
| 人物 | VBench-2.0 Human Fidelity、CodeVid-Bench 动作/身体指标 | 2503.21755 / 2612.07890 |
| 文字 | VTR-Bench(300)、TextVBench(300+200) | 2610.01499 / 2610.13412 |
| 精确/组合 | T2V-CompBench(1400)、MotionGraphicsBench(100，确定性验证) | 2407.14505 / 2611.10592 |
| 相机 | WorldScore、CameraCtrl | 2504.00983 / 2404.02101 |
| 关键帧 | KeyFrame-Compass(386) | 2607.14202 |
| 局部/多轮编辑 | FiVE、VPBench、ChatVE-Bench、OmniEdit-Bench | 2503.13684 / 2503.05639 / 2611.35928 / 2608.05049 |
| 代码侧基线 | Code2Video-Compass(2104)、FrontierVideo(100)、BlenderWorld(223) | 2610.28416 / 2611.39988 / 2610.23986 |

## 6. 与现有工作的关系（保持定位）

- 物理+混合方向已有一批**方法论文**（Video-Coder、VideoCoCo、NEWTON、PhysAgent、PhysRepair、PhysSpec、CodeV），各用自己的评测。其中本地已有的 **VideoCoCo**（2026-07，`https://github.com/micky-li-hd/VideoCoCo`）通过 Blender 灰模物理代理 + OmniWeaving/HunyuanVideo-1.5 重绘来保证物理因果与形变（并自带 8 个公开 toy case：浮力、应力、熔化、表面张力、升华、弹性、沸腾），可直接作为物理混合路线的参考基线。**我们的差异**：不绑定某一种结合方式，而是用同一套题和指标，**系统地画出"任务维度 × 结合方式"的能力边界图**，并回答"什么任务该用哪种组合"——这直接支撑 Method 组的路由。
- 假设需要用我们自己的试跑数据确认，尤其"人物 C 差"和"物理 H > D"两条，已有文献只给出间接证据。

## 7. 下一步（建议）

1. 先选 **4–5 个维度**（建议：人物、刚体物理、文字/UI、轨迹/时序、局部多轮改稿）各做 5–6 题的 v0，共约 25–30 题。
2. 每题写好：约束清单、可程序校验的断言、真值/仿真脚本（物理题）、VLM checklist。
3. 用 C（Manim/Three.js）、D（H3/Wan 等）、H4（Blender 灰模+ControlNet）至少三种方案试跑，出第一张热力图。
4. 与组内确认：物理题的仿真器选型（PyBullet / Blender rigid body）与资产来源。
