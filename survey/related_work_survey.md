# 相关工作调研：Code × DiT 混合视频生成 Bench（Step 1）

> 作者视角：luyang（Data 组）｜调研日期：2026-12-12｜配套数据：[benchmark_matrix.csv](benchmark_matrix.csv)（约 95 条，含链接）
>
> 说明：所有条目来自联网检索并附 arXiv/项目链接；检索中未能确认的字段标注"未确认"。arXiv 编号属于检索摘要结果，**写论文引用前请逐条点开核对**（尤其是 2026 年的新论文）。

## 0. TL;DR

1. **没有一个现有 benchmark 同时覆盖 "Code+DiT 混合 × 多轮局部修改 × 端到端 Cost"**。最接近的是三个"各占一角"的工作（见 §5）。
2. **Cost 几乎没人测**：VBench/WorldScore/PhyGenBench/VideoPhy 等 DiT 评测全是 N；仅 Code2Video-Compass（token/API 成本）、VidRouteBench（T2V 路由，$/clip）、CodeV（$/视频 + 分钟）、BlenderGym、FiVE（Runtime）涉及。
3. **多轮视频编辑评测只有 ChatVE-Bench（2026-11，144 会话×5–8 轮）**，且是纯对话式 V2V 编辑，没有"改代码参数 vs 重绘像素"的对比，也没有成本。
4. **⚠ 新颖性威胁（需组内确认定位）**：**CodeV（arXiv 2612.07890，CodeVid-Bench）** 已经是 "agentic coding 生成 3D 代理 → 扩散渲染"（≈ 我们的 W6），并报告了 $/视频与耗时，且含自适应精修。但它是**方法论文、仅 60 题、无用户多轮局部改稿、无 Hybrid 必要性论证**。另 **Video-Coder（2611.09894）** 用 Blender 代码草稿视频引导 H3 类 DiT，也属于同路线。我们的 Bench 必须强调 "分类学 + 多路径对比（W1–W6）+ 多轮改稿 + Cost 帕累托"，而不是单一路线。
5. **Code 侧已有成熟的评测范式可借**：确定性验证器（MotionGraphicsBench pass@k、Vector-Bench 的 Unintended Change Rate）、对象契约（FrontierVideo）、二值 rubric（BlenderWorld 2651 条）。
6. **DiT 侧可借的自动指标**：文字 → OCR/WER（VTR-Bench、TextVBench）；关键帧 → KeyFrame-Compass 6 指标；mask 外锁死 → FiVE（PSNR/LPIPS/SSIM outside mask）；准确性惩罚 → OmniEdit-Bench。
7. **评测方法趋势**：自动指标 + VLM 带 checklist 打分 + 与人类相关性验证（Spearman/PLCC）。需在 Step 4 里复用。

## 1. 我们的目标（来自飞书文档）

- 目标：兼顾视觉真实感与细粒度可控性（含多轮局部修改），显著降低端到端生成与迭代 Cost。
- Bench 想法：Pure Code / Pure DiT / Hybrid 三类题 + 测不同模型 Cost 与质量。
- Pipeline：W1 纯 Code、W2 纯 DiT、W3 分层合成、W4 关键帧→DiT 补全、W5 Code 基底+局部重绘、W6 代理→全屏 DiT。

## 2. 分赛道综述

### A. DiT 侧视频生成评测（22 条）

| 名称 | 年/会议 | 规模 | 评测方式 | 可借鉴 / 缺口 |
|---|---|---|---|---|
| VBench / ++ / 2.0 [1–3] | 2023–25 | 16 维 / 1330 prompts(2.0) | auto 专家模型 | 维度化指标；全为单轮 T2V，无 Cost |
| EvalCrafter [4] | CVPR24 | 700 | 17 客观指标+人评回归 | 指标→人类偏好回归 |
| T2V-CompBench [6] | CVPR25 | 1400 | MLLM+检测+跟踪 | 数量/空间/运动绑定的自动评测，可复用 |
| PhyGenBench / VideoPhy(-2) / Physics-IQ [9–12] | 2024–25 | 160 / 688 / ~4000 / 396 | VLM / 人评 / 参考对比 | 证明纯 DiT 物理弱（VideoPhy-2 联合通过率低）→ 支撑 Code 路线动机 |
| WorldScore [13] | ICCV25 | 3000 | SLAM/深度/光流自动管线 | 相机轨迹可控性指标 |
| WorldModelBench [14] | 2025 | 350 + 67K 标签 | 人评+VLM judge | 人类标签训 judge |
| VideoScore(2) / Video-Bench / AIGVE [16–20] | 2024–25 | — | 学习型/MLLM judge | 可直接当 realism 打分器 |
| FilmBench [21] | 2026 | 1169 | 3 级分类+30+ 子指标 | 分级指标体系设计参考 |

缺口：全部单轮、纯文本/首帧输入、**无代码/结构化中间表示、无 Cost**。

### B. 可控/条件视频生成评测（14 条）

- **相机/运动**：CameraBench（理解）、CameraCtrl（RotErr/TransErr）、MotionCtrl、Tora（TrajError，185 测试集）、Boximator、TrackGo、Ctrl-V、MoveBench/Wan-Move（1000+ 视频，EPE）。
- **文字渲染**：VTR-Bench（300 prompts，WER）、TextVBench（300 T2V + 200 Ref2V，TextVScore）、T2VTextBench（纯人评）。→ **对应 W1/W3 的"清晰文字/UI"优势，可直接作为 Code 优势类题的自动评测。**
- **关键帧/I2V**：KeyFrame-Compass（386 样本，presence/fidelity/order/localization/persistence/uniqueness）、UI2V-Bench、I2V-Bench。→ W4 的评测直接借用。

缺口：这些多是方法论文自带的小评测；没有跨"Code 优势/DiT 优势"的统一题集。

### C. 视频编辑 / 修复 / 多轮编辑（21 条）

- **视频编辑**：TGVE、EditBoard、FiVE（420 prompt 对 + mask，含 mask 外保持与 Runtime）、IVEBench（600 视频/8 类 35 子类）、V2V-Bench、VEditBench、EditVerseBench、OmniEdit-Bench。
- **修复/移除**：VPBench（VideoPainter，390K clips）、BeyondMasks（物理后效 CORE 协议）、VOID。→ W5 局部重绘评测可借。
- **多轮**：**ChatVE-Bench（唯一的多轮视频编辑 bench）**、Sora100K（多轮创作轨迹数据集）、Memory-V2V（跨轮一致性方法）；图像域类比：MagicBrush、ImgEdit-Bench（含 multi-turn suite）、MSE-Bench、MTEdit-Bench（最多 8 轮漂移）。

缺口：编辑都是"像素域"改；**没有"改代码参数（0 DiT 重算）vs 重绘"的 Cost 对比**。

### D. Code 驱动生成与 agent（27 条）

- **Manim/教学**：TheoremExplainBench（240，唯一报告总成本≈1500 美元）、Code2Video（117 主题）、ManimCode。
- **通用代码视频**：Code2Video-Compass（2104 任务，T2V/I2V/V2V，12 客观指标含 token，"cost buys little quality"）、FrontierVideo（100 任务，交付可编辑工程 + 对象契约，6h 预算）、MotionGraphicsBench（100，确定性验证）、CodingVBench（评估评估器）。
- **图表/SVG**：ChartMimic、Plot2Code、SVGenius、Vector-Bench。
- **Blender/3D**：BlenderGym（245，迭代循环 + 成本）、BlenderWorld（223 任务/2651 rubric）、BlenderFORGE、SceneCraft、MeshCoder、3DCodeBench。
- **逆向**：PhySimCode、Animation2Code。
- **管线**：FilmAgent、MovieAgent、AniMaker。
- **混合路线**：**CodeV**、**Video-Coder**（见 §5）。

缺口：纯 Code 评测的最终视觉（真实感）上限低；**没有与纯 DiT 的同题对比**（CodingVBench 做了 code-rendered vs pixel-generated 的"评估器"对比，但题量仅 120 prompts）。

### E. 混合 / 成本 / 路由（12 条）

- **混合方法**：Diffusion as Shader、GEN3C、PhysGen（物理仿真+扩散 I2V）、VideoFrom3D、3DProxyImg、SpatialCrafter、CoDeR（代码规划+扩散渲染世界模型）、ProgGen。
- **Cost/路由**：**VidRouteBench**（16 arms×1625 prompts，$0.0025–$0.298/clip，121× 差距）、RouterBench、VL-RouterBench、Lights, Camera, Carbon（能耗模型，<3% MAPE）。

缺口：路由工作只在"同类 T2V 模型 + 配置"之间路由，**没有在 Code / DiT / Hybrid 三种范式之间路由**。——这正是我们的 Pipeline 创新点。

## 3. 横向分析

### 3.1 任务分类的做法（输入 Step 2）
- 按**能力维度**分（VBench/T2V-CompBench）：属性绑定、空间、数量、运动…
- 按**输入/条件形式**分（WorldScore/KeyFrame-Compass/Code2Video-Compass 的 T2V/I2V/V2V）。
- 按**复杂度轴**分（Code2Video-Compass：Construction / Dynamic Animation / State Dependency）。
- 按**场景/领域**分（WorldModelBench 7 域；FilmBench 20 类型）。
- **建议**：我们的 Bench 用"需求维度"（精确性、写实性、耦合度、改稿轮数）作主轴，W1–W6 作为被测方案而不是题目标签，避免循环论证。

### 3.2 评测方法的做法（输入 Step 4）
| 方法 | 代表 | 备注 |
|---|---|---|
| 确定性程序验证 | MotionGraphicsBench、Vector-Bench、FrontierVideo | 最可靠、零 judge 成本；适合 Code 优势类 |
| 专家模型自动指标 | OCR/WER、检测器 IoU、SLAM 位姿、光流、DINO | 文字/位置/轨迹/相机 |
| mask 外保持 | FiVE、VPBench | PSNR/LPIPS/SSIM outside mask → 评多轮改稿的"非修改区域不漂" |
| VLM + checklist/rubric | BlenderWorld(2651 条二值 rubric)、Code2Video-Compass、ChatVE-Bench | 与人类相关性验证是标配 |
| 人评 | Movie Gen Bench、T2VTextBench | 贵，作校准用 |
| 准确性惩罚 | OmniEdit-Bench | 先判指令是否做对，再给画质分 |
| 成本记账 | VidRouteBench、Code2Video-Compass、CodeV、BlenderGym | $/clip、token、分钟 |

### 3.3 数据/格式惯例（输入 Step 6）
- 题目：`prompt + 约束列表 + 参考资产(图/视频/3D/SVG)`（CodeVid-Bench 1–9 张参考图；FrontierVideo 的 object contracts/probes）。
- 提交物：**FrontierVideo 要求同时交付"可编辑源工程 + 渲染 MP4"**，非常适合我们的"改稿 0 DiT 重算"评测。
- 评测脚本：VBench 式 `prompts/` 目录 + pip 包；ChronoMagic 用 `*-Input.json`；Hugging Face 托管样例视频。

## 4. 缺口矩阵（✓ 有 / ✗ 无 / ◐ 部分）

| Benchmark | 写实度 | 精确控制 | 文字/数值 | 多轮局部改 | Cost | Code 可解 | DiT 可解 | Hybrid 必要 |
|---|---|---|---|---|---|---|---|---|
| VBench-2.0 | ✓ | ◐ | ✗ | ✗ | ✗ | ✗ | ✓ | ✗ |
| WorldScore | ✓ | ✓(相机) | ✗ | ✗ | ✗ | ✗ | ✓ | ✗ |
| VTR-Bench / TextVBench | ◐ | ◐ | ✓ | ✗ | ✗ | ◐ | ✓ | ✗ |
| FiVE | ✓ | ◐ | ✗ | ✗ | ◐(Runtime) | ✗ | ✓ | ✗ |
| ChatVE-Bench | ✓ | ◐ | ✗ | ✓ | ✗ | ✗ | ✓ | ✗ |
| Code2Video-Compass | ✗ | ✓ | ✓ | ✗ | ✓(token/$) | ✓ | ✗ | ✗ |
| FrontierVideo | ◐ | ✓ | ✓ | ✓(agent 循环) | ✗(时间预算) | ✓ | ✗ | ✗ |
| MotionGraphicsBench | ✗ | ✓ | ✓ | ✗ | ✗ | ✓ | ✗ | ✗ |
| BlenderGym / BlenderWorld | ✗ | ✓ | ◐ | ◐ | ◐ | ✓ | ✗ | ✗ |
| VidRouteBench | ✓ | ✗ | ✗ | ✗ | ✓ | ✗ | ✓ | ✗ |
| CodingVBench | ◐ | ✓ | ✗ | ✗ | ✗ | ✓ | ✓ | ◐(code vs pixel 对比) |
| **CodeVid-Bench (CodeV)** | ✓ | ✓ | ◐ | ◐(自动精修) | ✓ | ◐ | ✓ | ✓(方法本身) |
| **我们的目标** | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |

## 5. 新颖性风险与定位（需组内讨论）

| 竞品 | 重叠 | 我们的差异 |
|---|---|---|
| **CodeV / CodeVid-Bench** (2612.07890) | Code→3D 代理→DiT 渲染；$/时间；精修 | 它是单一路线（≈W6）方法；60 题；无纯 Code/纯 DiT 对照；无用户多轮局部改稿 |
| **Video-Coder** (2611.09894) | Blender 草稿→下游 DiT（用 MiniMax-H3） | 方法；评测借用 PhyGenBench/VBench-2.0 |
| **Code2Video-Compass** (2610.28416) | 代码视频 + token 成本 | 纯 Code，无 DiT；单轮 |
| **ChatVE-Bench** (2611.35928) | 多轮视频编辑 | 像素域；无 Code；无 Cost |
| **VidRouteBench** (2611.28099) | 成本-质量路由 | 同范式 T2V 内部路由；无 Code/编辑 |
| **CodingVBench** (2611.36927) | code vs pixel 对比 | 只评"评估器"，120 prompts |

**可主张的贡献（草案）**：
1. 首个跨 **Pure Code / Pure DiT / Hybrid(W3–W6)** 的同题对照 benchmark，并通过 pilot 验证"混合必要题"（纯 Code 与纯 DiT 都难以通过）。
2. 首个把**多轮局部改稿**与 **Cost（GPU·s / wall / token / $）** 同时纳入的视频 bench，并报告**增量改稿 Cost**。
3. 提出 **Quality–Cost–Controllability** 三维帕累托评测与 Hybrid 路由（Pipeline）的对照。
4. 统一的**可程序化验证约束契约**（借鉴 FrontierVideo/MotionGraphicsBench）+ VLM checklist（借鉴 BlenderWorld）。

## 6. 对后续步骤的输入

### Step 2 候选分类（草案）
按需求维度：① 精确符号类（公式/图表/UI/文字）② 写实自然类 ③ 弱耦合分层类 ④ 首尾锁定类 ⑤ 局部强交互类 ⑥ 全局强耦合类；正交附加轴：**多轮改稿（1/3/5 轮）**、**时长**、**是否有参考资产**。

### Step 4 候选指标与可复用工具
| 维度 | 指标 | 复用 |
|---|---|---|
| 文字/数值 | OCR WER / 目标条件化匹配 | VTR-Bench、TextVBench 管线 |
| 位置/轨迹/相机 | IoU、TrajError、RotErr/TransErr | Tora、CameraCtrl、WorldScore(DROID-SLAM) |
| 首尾帧/关键帧 | presence/fidelity/order/localization | KeyFrame-Compass |
| 改稿非修改区 | mask 外 PSNR/LPIPS/SSIM；Unintended Change Rate | FiVE、VPBench、Vector-Bench |
| 逐轮正确性 | 逐轮 checklist + 准确性惩罚 | ChatVE-Bench、OmniEdit-Bench |
| 真实感 | VideoScore2 / VBench 质量维 / VLM judge | VideoScore2 |
| 物理 | PhyGenEval / VideoPhy-2 judge | PhyGenBench、VideoPhy-2 |
| Cost | gpu_seconds / wall_seconds / tokens / $ / 改稿增量 Cost | Infra 统一返回格式；VidRouteBench 记账方式 |
| Judge 可信度 | 与人评 Spearman/PLCC | FilmBench、PhyGenBench |

### Step 6 候选 `task.json` 字段
`task_id, category, subcategory, coupling_level, turns[{instruction, expected_state_checks, mask/region(optional)}], assets[{type,path,license}], constraints[{type: text|position|trajectory|camera|duration|keyframe|preserve_region, spec, verifier}], resolution, fps, duration_s, eval_rubric[], budget_hint{max_gpu_s,max_usd}, reference_workflows[W1..W6]`；提交物：`output.mp4` + `source_project/`（可选）+ `cost.json`（统一 Infra 字段）。

## 7. 下一步建议
1. 组内确认 §5 的定位（CodeV 威胁）。
2. 我可继续：起草 Step 2 分类树 + 每类 3–5 道种子题，以及 `task.json` Schema 与 `cost.json` 规范。
3. 针对 CodeV / ChatVE-Bench / Code2Video-Compass / FrontierVideo / VidRouteBench 5 篇做**精读卡片**（数据构造、评测协议细节）。

## 参考文献（均见 CSV 链接列）
[1] VBench 2311.17982 · [2] VBench++ 2411.13503 · [3] VBench-2.0 2503.21755 · [4] EvalCrafter 2310.11440 · [6] T2V-CompBench 2407.14505 · [9] PhyGenBench 2410.05363 · [10] VideoPhy 2406.03520 · [11] VideoPhy-2 2503.06800 · [12] Physics-IQ 2501.09038 · [13] WorldScore 2504.00983 · [14] WorldModelBench 2502.20694 · [16] VideoScore 2406.15252 · [17] VideoScore2 2509.22799 · [18] Video-Bench 2504.04907 · [21] FilmBench 2607.24241 · CodeV 2612.07890 · Video-Coder 2611.09894 · Code2Video-Compass 2610.28416 · FrontierVideo 2611.39988 · ChatVE-Bench 2611.35928 · VidRouteBench 2611.28099 · CodingVBench 2611.36927 · FiVE 2503.13684 · OmniEdit-Bench 2608.05049 · KeyFrame-Compass 2607.14202 · VTR-Bench 2610.01499 · TextVBench 2610.13412 · BlenderWorld 2610.23986 · MotionGraphicsBench 2611.10592 · 其余见 [benchmark_matrix.csv](benchmark_matrix.csv)。
