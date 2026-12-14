# CodeDiT-Bench 题目评审全文档（交付件 2：`v1 Core` 60 题 · `v1_full` 120 题）

> 配套交互评审看板：[benchmark_explorer.html](file:///d:/OneDrive/Studying/USTC/CodeDiT-Bench/audit/benchmark_explorer.html)（推荐浏览器打开第 4 页签直接勾选并导出 JSON）｜ 完整评分流程：[SCORING_WORKFLOW_GUIDE.md](file:///d:/OneDrive/Studying/USTC/CodeDiT-Bench/docs/SCORING_WORKFLOW_GUIDE.md) ｜ 文献定位：[07_benchmark_positioning_and_insights.md](file:///d:/OneDrive/Studying/USTC/CodeDiT-Bench/docs/07_benchmark_positioning_and_insights.md)

---

## 1. 题库总体规模与分布

* **总题量（`v1_full`）**：**120 题**（共 **151** 个对话轮次、**755** 条原子二值 Yes/No Rubric）
* **三大阵营分布（严格 20% / 20% / 60%）**：`R1_pure_code = 24` 题 · `R2_pure_dit = 24` 题 · `R3_hybrid = 72` 题
* **盲审抽样校准集**：[calibration_split_24tasks.json](file:///d:/OneDrive/Studying/USTC/CodeDiT-Bench/audit/calibration_split_24tasks.json)（从 120 题中按 11 个子类分层抽取 20% = 24 题，供 3 名标注员互盲复核计算 Krippendorff's $\alpha$）

| 子类 | 对应范式 / 管线 | 题量 |
|---|---|---:|
| `R1a_stem_derivation` | Code 优势 | 6 |
| `R1b_data_infographic` | Code 优势 | 6 |
| `R1c_ui_motion_graphics` | Code 优势 | 6 |
| `R1d_cad_kinematics` | Code 优势 | 6 |
| `R2a_human_acting` | DiT 优势 | 8 |
| `R2b_organic_fluid_nature` | DiT 优势 | 8 |
| `R2c_cinematic_vfx` | DiT 优势 | 8 |
| `R3a_weak_layer` | Hybrid | 18 |
| `R3b_keyframe_interp` | Hybrid | 16 |
| `R3c_local_coupled_edit` | Hybrid | 20 |
| `R3d_global_3d_physics` | Hybrid | 18 |

## 2. 16 组极小对比反例（Minimal-Contrast Capability-Flip Pairs）

| Pair ID | Task A | Task B | 控制翻转轴 | 预期能力翻转方向 | 核心研究 Insight |
|---|---|---|---|---|---|
| **CP_01** | `R1_05` | `R3a_09` | realism_axis (symbolic CAD -> espresso fluid seam) | `C (Pure Code) -> H1 (W3 Layered)` | Adding photoreal steamed-milk fluid while retaining sharp geometric badge & numeric specs breaks Pure Code and forces layered Hybrid W3. |
| **CP_02** | `R2_05` | `R3a_08` | precision_axis (pure Tokyo rain scene -> + live vector bar chart) | `D (Pure DiT) -> H1 (W3 Layered)` | Superimposing proportional numeric bars ('NORTH 142', 'EAST 98') onto an otherwise Pure-DiT rain crosswalk breaks Pure DiT OCR/proportionality. |
| **CP_03** | `R1_09` | `R3b_05` | realism + keyframe_lock (pure vector logo -> blueprint-to-concrete morph) | `C (Pure Code) -> H2/H4 (W4 Keyframe)` | Replacing vector-only spline transitions with photoreal architectural materialization between identical vector endpoints flips optimal route to W4 Keyframe. |
| **CP_04** | `R3a_01` | `R3c_01` | coupling + edit_turns (1-turn espresso HUD -> 2-turn steam + dial edit) | `H1 (W3) -> H3 (W5 Local Edit)` | Demonstrates intra-Hybrid specialization: W3 excels at static-HUD + live video, whereas multi-turn local fluid/dial editing without background drift requires W5. |
| **CP_05** | `R3b_01` | `R3c_09` | edit_locality (1-turn keyframe morph -> 2-turn mist around bonsai & LCD) | `H2 (W4) -> H3 (W5 Local Edit)` | Moves from global keyframe interpolation (W4) to localized volumetric mist insertion preserving botanical branches and hygrometer digits (W5). |
| **CP_06** | `R2_04` | `R3d_02` | numeric_physics (windy outdoor realism -> calibrated 45-deg ballistic arc) | `D (Pure DiT) -> H5 (W6 3D Physics)` | Adding strict v0=6.0 m/s, 45-deg gravity kinematics in an outdoor courtyard flips Pure DiT failure (RigidBench r=0.89 trap) into W6 3D-guided synthesis. |
| **CP_07** | `R3d_01` | `R3d_07` | physics_parameter (frictionless mu=0.0 a=4.905 -> oak mu=0.15 a=3.631) | `Simulator Sensitivity Check (H5 param delta)` | Minimal physical parameter shift under identical 30-deg incline geometry isolates whether a system solves quantitative mechanics or memorizes rough falling motion. |
| **CP_08** | `R3c_04` | `R3c_05` | cumulative_turn_complexity (2-turn dye swap -> 3-turn RK4 pendulum + 0-DiT edit) | `H3 (2-turn W5) -> H3/H5 (3-turn W5+Physics)` | Tests both Turn-3 cumulative background drift (UCR Turn 1->3) and whether a Code edit on Turn 3 avoids redundant DiT pixel recomputation. |
| **CP_09** | `R1_15` | `R3d_08` | realism_axis (2D vector Snell diagram -> misty 3D glass prism refraction) | `C (Pure Code) -> H5/H3 (W6 Optics + Clean Label)` | Tests identical Snell dispersion physics (n=1.52, D_min=38.9 deg) in symbolic SVG vs. volumetric foggy glass studio. |
| **CP_10** | `R2_08` | `R1_20` | domain_precision (live jazz club performance -> crisp dB studio DAW mixer UI) | `D (Pure DiT) -> C (Pure Code)` | Swapping organic human performance for calibrated multi-channel faders & dB text flips advantage cleanly from D to C. |
| **CP_11** | `R1_24` | `R3c_11` | realism + multi_turn_fluid (orthographic 3:1 gear CAD -> greased rig + oil spray + RPM swap) | `C (Pure Code) -> H3/H5 (W5 Local Edit + 3:1 Kinematics)` | Same A_mesh_gear_3to1 asset: pure blueprint favors Code; adding photoreal oil spray near brass nameplate + Turn-3 RPM edit breaks both C and D. |
| **CP_12** | `R2_15` | `R3a_10` | precision_axis (watchmaker loupe realism -> macro escapement + beat-rate HUD) | `D (Pure DiT) -> H1 (W3 Layered)` | Both share horology workbench realism; superimposing screen-locked '28,800 VPH' callouts flips Pure DiT failure into W3. |
| **CP_13** | `R3c_05` | `R3d_12` | physics_parameter (L=1.00m T=2.01s -> L=0.64m T=1.61s) | `Pendulum Length-Period Sensitivity Check` | Tests whether generators obey T = 2*pi*sqrt(L/g) scaling (2.01s vs 1.61s) instead of memorizing generic slow swinging. |
| **CP_14** | `R3d_05` | `R3d_13` | physics_parameter (e=0.75 ratio=0.5625 -> e=0.80 ratio=0.6400) | `Restitution Coefficient Sensitivity Check` | Uses same courtyard scale asset to verify deterministic tracker separation of restitution decay rates. |
| **CP_15** | `R3d_03` | `R3d_14` | mass_ratio (1:1 stop/swap -> 1:3 light striker backward rebound) | `Momentum Conservation Regime Check (H5)` | Equal-mass exchange vs. 1:3 rebound direction flip reveals whether DiT hallucinates identical bounce visuals regardless of mass ratio. |
| **CP_16** | `R3b_05` | `R3b_09` | keyframe_topology (one-way blueprint->crest -> round-trip blueprint->courtyard->wireframe) | `H2/H4 One-Way vs. Round-Trip Endpoint Lock` | Evaluates whether keyframe interpolators preserve geometric consistency when returning to opening elevation lines. |

## 3. 12 项可校验多模态资产清单（`assets/registry.json`）

| Asset ID | 类型 | 路径 | 协议 | SHA-256 前 12 位 | 说明 |
|---|---|---|---|---|---|
| `A_svg_planetary_gear` | `svg` | `assets/svg/planetary_gear_3to1.svg` | `procedural` | `a43d0a0eb24b` | Procedural 3:1 planetary gear vector schematic (Sun Z=16, Planet Z=16, Ring Z=48). |
| `A_svg_brand_emblem` | `svg` | `assets/svg/aether_labs_emblem.svg` | `procedural` | `4c58735f1640` | High-contrast geometric hexagonal emblem with orbital ring for brand identity and motion-graphics tasks. |
| `A_svg_hud_reticle` | `svg` | `assets/svg/aerospace_hud_reticle.svg` | `procedural` | `dd53d48e278e` | 1280x720 transparent aerospace HUD reticle overlay with telemetry brackets and calibrated ticks. |
| `A_svg_snell_prism` | `svg` | `assets/svg/snell_prism_n152.svg` | `procedural` | `d2dfb8808ef3` | Equilateral 60-deg optical prism refraction diagram (n=1.52) with separated RGB dispersion rays. |
| `A_img_start_blueprint` | `image` | `assets/images/isometric_blueprint_start.png` | `procedural` | `262c26e30f5e` | 1280x720 isometric architectural blueprint start keyframe for R3b wireframe-to-photoreal morphing. |
| `A_img_end_logo_lock` | `image` | `assets/images/geometric_crest_end.png` | `procedural` | `e587063ac9ae` | 1280x720 geometric emblem end-frame lock reference with crisp typography for R3b. |
| `A_img_graduated_dial` | `image` | `assets/images/precision_rotary_dial.png` | `procedural` | `d504acd998b2` | 1024x1024 CNC graduated pressure dial with red indicator and digital 24.50 kPa window for R3c local edit tasks. |
| `A_img_courtyard_scale` | `image` | `assets/images/calibration_pole_grid.png` | `procedural` | `ea56a7fb138c` | 1280x720 metric spatial calibration background with 1.00m vertical pole and 0-4m baseline markers. |
| `A_mesh_incline_30deg` | `mesh` | `assets/meshes/incline_30deg_rig.obj` | `procedural` | `26b4240a31ec` | Procedural 30-degree inclined plane (4.0m length) with upper sliding block OBJ rig. |
| `A_mesh_gear_3to1` | `mesh` | `assets/meshes/spur_gear_pair_3to1.obj` | `procedural` | `682ec3b4e6d5` | Watertight procedural 3:1 spur gear pair OBJ mesh (Z1=12, Z2=36, center distance 1.20m). |
| `A_mesh_pendulum_rig` | `mesh` | `assets/meshes/pendulum_1m_rig.obj` | `procedural` | `fe921a7bcd77` | Procedural 1.00m laboratory pendulum gantry and bob OBJ mesh for R3c/R3d. |
| `A_mesh_optical_prism` | `mesh` | `assets/meshes/equilateral_prism_60deg.obj` | `procedural` | `6a4af6eda09b` | Equilateral 60-degree optical glass prism and pedestal 3D OBJ mesh for R3d refraction task. |

---

## 4. 全部 120 题逐题评审明细（按 `R1 → R2 → R3a → R3b → R3c → R3d` 分组）

> **审题要点 Checklist**：(1) Prompt 是否零工具词泄露？(2) 是否存在单一路线可投机取巧？(3) 物理数值/OCR 字符目标是否清晰无歧义？(4) 5 条 Rubric 是否都能二值 Yes/No 判定？

### 4.1 R1 阵营：Pure-Code 优势区（24 题，`R1_01`–`R1_24`）

#### `R1_01` — Fourier epicycles synthesizing a square wave with synchronized spectrum
* **所属分层**：`v1 (Core) + v1_full` ｜ **子类**：`R1a_stem_derivation` ｜ **规格**：`12s @ 24fps` ｜ **耦合**：`none` ｜ **轮次**：`1` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`C` vs. 预期最差 `D` — Coupled harmonic kinematics + dense LaTeX over 12s breaks pure DiT.
* **断裂原因分析**：Pure-Code 难点：None for frontier coding agents if phase math is verified. ｜ Pure-DiT 难点：Pure DiT cannot maintain coupled angular frequencies 1:3:5, continuous phase linkage, and crisp equations over 12s.
* **Turn 1 指令**：On a dark slate canvas, show three rotating phasor circles on the left whose tip traces a vertical square wave toward the right while a live bar spectrum at the bottom updates harmonic amplitudes 'N=1: 1.27', 'N=3: 0.42', 'N=5: 0.25'. Display the exact top equation 'f(t) = 4/pi * sum sin(n*t)/n' throughout.
  * *客观约束*：`c1`[text/ocr]: `{"strings": ["f(t) = 4/pi * sum sin(n*t)/n", "N=1: 1.27", "N=3: 0.42", "N=5: 0.25"], "exact": true}`；`c2`[count/program]: `{"what": "phasor_circles", "value": 3}`；`c3`[vlm_checklist/vlm]: `{"items": ["tip continuously connects to square wave trace", "bars match harmonic numbers 1, 3, 5"]}`
  * *原子 Rubric*：`r1`(controllability): Is the equation 'f(t) = 4/pi * sum sin(n*t)/n' legible and free of garbled math symbols? `r2`(controllability): Are all three harmonic amplitude labels (1.27, 0.42, 0.25) spelled accurately? `r3`(physics): Do three linked rotating vectors trace a periodic square-wave approximation continuously? `r4`(controllability): Do the rotating circles stay concentric to their parent vector tips without detaching? `r5`(realism): Is the visual layout clean with zero overlapping text or clipped axes?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R1_02` — Dijkstra shortest-path execution on a 6-node weighted directed graph
* **所属分层**：`v1 (Core) + v1_full` ｜ **子类**：`R1a_stem_derivation` ｜ **规格**：`12s @ 24fps` ｜ **耦合**：`none` ｜ **轮次**：`1` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`C` vs. 预期最差 `D` — Stateful graph algorithm visualization over 12s requires symbolic execution.
* **断裂原因分析**：Pure-Code 难点：Graph layout needs careful spacing to avoid label overlap. ｜ Pure-DiT 难点：Discrete algorithmic state transitions and persistent numeric table updates are impossible for pixel diffusion.
* **Turn 1 指令**：Animate Dijkstra's shortest-path algorithm from source node 'A' on a 6-node directed graph (nodes A, B, C, D, E, F) with visible edge weights '4, 2, 5, 10, 3, 4, 11'. Highlight each settled node in green, update a synchronized right-hand distance table step by step, and conclude with final distances 'A:0 B:4 C:2 D:9 E:5 F:12'.
  * *客观约束*：`c1`[text/ocr]: `{"strings": ["A:0", "B:4", "C:2", "D:9", "E:5", "F:12"], "exact": true}`；`c2`[count/program]: `{"what": "graph_nodes", "value": 6}`；`c3`[order/program]: `{"events": ["settle_A", "settle_C", "settle_B", "settle_E", "settle_D", "settle_F"]}`
  * *原子 Rubric*：`r1`(controllability): Are six labeled graph nodes (A through F) and directed weighted edges clearly rendered? `r2`(controllability): Does the right-hand distance table update monotonically as nodes are visited? `r3`(controllability): Do settled nodes follow the greedy order A -> C -> B -> E -> D -> F? `r4`(controllability): Do the final table entries match A:0, B:4, C:2, D:9, E:5, F:12 accurately? `r5`(realism): Are edge weights and table digits crisp and non-overlapping throughout 12 seconds?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R1_03` — Dual-panel synchronized training loss and accuracy dashboard
* **所属分层**：`v1 (Core) + v1_full` ｜ **子类**：`R1b_data_infographic` ｜ **规格**：`10s @ 24fps` ｜ **耦合**：`none` ｜ **轮次**：`1` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`C` vs. 预期最差 `D` — Synchronized multi-panel quantitative telemetry is pure-Code territory.
* **断裂原因分析**：Pure-Code 难点：Minimal failure risk for frontier coding agents. ｜ Pure-DiT 难点：Pure DiT fails multi-panel cursor synchronization and exact numeric milestone callouts.
* **Turn 1 指令**：On a clean light dashboard, render two side-by-side synchronized animated line charts from Epoch 0 to Epoch 50: left panel 'Validation Loss' dropping smoothly from '2.30' to '0.184', right panel 'Top-1 Accuracy' rising to '94.2%'. A vertical cursor sweeps across both charts simultaneously while a live top-right pill displays the synchronized epoch readout.
  * *客观约束*：`c1`[text/ocr]: `{"strings": ["Validation Loss", "Top-1 Accuracy", "0.184", "94.2%"], "exact": true}`；`c2`[vlm_checklist/vlm]: `{"items": ["synchronized vertical cursor across both panels", "loss curve decreases", "accuracy curve increases"]}`
  * *原子 Rubric*：`r1`(controllability): Are both panel titles ('Validation Loss', 'Top-1 Accuracy') spelled accurately? `r2`(controllability): Does the loss curve descend monotonically toward '0.184' while accuracy ascends toward '94.2%'? `r3`(controllability): Do the cursors in both charts stay horizontally synchronized at the exact same epoch? `r4`(controllability): Does the live epoch readout pill update smoothly without garbled digits? `r5`(realism): Are axis ticks, gridlines, and callout badges razor-sharp?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R1_04` — Multi-state cloud deployment UI console workflow
* **所属分层**：`v1 (Core) + v1_full` ｜ **子类**：`R1c_ui_motion_graphics` ｜ **规格**：`10s @ 24fps` ｜ **耦合**：`none` ｜ **轮次**：`1` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`C, H1` vs. 预期最差 `D` — Interactive UI workflows require deterministic DOM/canvas state machines.
* **断裂原因分析**：Pure-Code 难点：Long multi-state UI requires state coordination across components. ｜ Pure-DiT 难点：Pure DiT cannot maintain monospace editor text, cursor alignment, and sequential UI state transitions.
* **Turn 1 指令**：A crisp dark-mode developer console UI with a left file tree ('main.py', 'config.yaml', 'schema.json') and a main editor pane. A pointer clicks 'config.yaml', types 'replicas: 4' into line 3, clicks a bright blue 'Deploy' button, and a progress bar fills smoothly from '0%' to '100%' before showing a green status pill 'LIVE v2.4.1'.
  * *客观约束*：`c1`[text/ocr]: `{"strings": ["config.yaml", "replicas: 4", "Deploy", "100%", "LIVE v2.4.1"], "exact": true}`；`c2`[order/program]: `{"events": ["select_file", "type_yaml", "click_deploy", "progress_100", "show_live"]}`
  * *原子 Rubric*：`r1`(controllability): Are sidebar filenames ('main.py', 'config.yaml', 'schema.json') legible and undistorted? `r2`(controllability): Is 'replicas: 4' typed character-by-character cleanly inside the editor pane? `r3`(controllability): Does the blue 'Deploy' click trigger the progress bar smoothly up to 100%? `r4`(controllability): Does the green 'LIVE v2.4.1' status pill appear only after 100% completion? `r5`(realism): Do UI borders and monospace fonts stay pixel-crisp without diffusion shimmer?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R1_05` — Planetary gear train with exact 3:1 transmission ratio
* **所属分层**：`v1 (Core) + v1_full` ｜ **子类**：`R1d_cad_kinematics` ｜ **规格**：`9s @ 24fps` ｜ **耦合**：`none` ｜ **轮次**：`1` ｜ **绑定资产**：`A_svg_planetary_gear`, `A_mesh_gear_3to1`
* **预期最佳路线**：`C, H4` vs. 预期最差 `D` — Exact tooth count meshing and 3:1 kinematic ratio break pure DiT.
* **断裂原因分析**：Pure-Code 难点：Involute tooth geometry requires accurate angular phase offset formulas. ｜ Pure-DiT 难点：Pure DiT melts gear teeth on every rotation and cannot enforce an exact 3:1 angular velocity ratio.
* **Turn 1 指令**：Orthographic front view of a precision 2D CAD planetary gear mechanism on a blueprint background: a central sun gear with 20 teeth drives three evenly spaced 10-tooth planet gears inside a stationary 40-tooth outer ring gear. While the sun gear completes exactly 3 clockwise rotations over 9 seconds, the planet carrier completes exactly 1 clockwise rotation, with a live label 'RATIO 3:1'.
  * *客观约束*：`c1`[text/ocr]: `{"strings": ["RATIO 3:1"], "exact": true}`；`c2`[physics_quantity/program]: `{"quantity": "sun_to_carrier_ratio", "value": 3.0}`；`c3`[vlm_checklist/vlm]: `{"items": ["gear teeth mesh cleanly without clipping", "three planet gears spaced 120 degrees apart"]}`
  * *原子 Rubric*：`r1`(controllability): Does the mechanism contain a central sun gear, three planet gears, and an outer ring gear? `r2`(controllability): Are the three planet gears spaced symmetrically at 120 degrees around the carrier? `r3`(physics): Do gear teeth interlock cleanly without morphing, melting, or disappearing during rotation? `r4`(physics): Does the sun gear visibly rotate three times faster than the planet carrier? `r5`(controllability): Is the label 'RATIO 3:1' sharp and readable throughout?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R1_06` — Grashof four-bar crank-rocker linkage tracing coupler curve
* **所属分层**：`v1 (Core) + v1_full` ｜ **子类**：`R1d_cad_kinematics` ｜ **规格**：`8s @ 24fps` ｜ **耦合**：`none` ｜ **轮次**：`1` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`C` vs. 预期最差 `D` — Rigid linkage kinematics and closed locus tracing are code-native.
* **断裂原因分析**：Pure-Code 难点：Requires solving loop-closure trigonometry per frame. ｜ Pure-DiT 难点：Pure DiT violates rigid link lengths and fails to keep the traced coupler curve closed over two full cycles.
* **Turn 1 指令**：Clean technical diagram of a planar four-bar crank-rocker mechanism (ground pivots fixed at bottom, short input crank rotating continuously 360 degrees clockwise twice over 8 seconds). As the mechanism moves, a glowing orange pen mounted at the midpoint of the coupler link traces its exact closed bean-shaped trajectory curve continuously with no broken segments.
  * *客观约束*：`c1`[count/program]: `{"what": "crank_rotations", "value": 2}`；`c2`[vlm_checklist/vlm]: `{"items": ["fixed ground pivots stay stationary", "link lengths stay constant", "closed coupler curve traced accurately"]}`
  * *原子 Rubric*：`r1`(physics): Do the two bottom ground pivots remain completely stationary throughout the clip? `r2`(physics): Do all four rigid links preserve constant lengths without stretching or bending? `r3`(controllability): Does the input crank complete two smooth continuous 360-degree rotations? `r4`(controllability): Does the orange midpoint tracer draw a continuous closed curve over the mechanism? `r5`(physics): Do pin joints remain cleanly connected without disconnecting?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R1_07` — Scaled dot-product attention matrix & softmax row normalization walkthrough
* **所属分层**：`v1 (Core) + v1_full` ｜ **子类**：`R1a_stem_derivation` ｜ **规格**：`12s @ 24fps` ｜ **耦合**：`none` ｜ **轮次**：`1` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`C` vs. 预期最差 `D` — Dense symbolic matrix arithmetic breaks pure pixel diffusion.
* **断裂原因分析**：Pure-Code 难点：Straightforward 2D math visualization engine syntax. ｜ Pure-DiT 难点：Pure DiT scrambles dense 3x3 numeric tables and loses arithmetic correspondence across steps.
* **Turn 1 指令**：On a dark obsidian grid, show two crisp 3x3 numeric matrices 'Q' and 'K^T' multiplying step by step to highlight each dot product, then dividing by 'sqrt(d_k) = 2.0' and applying row-wise softmax into a probability heatmap whose bottom row displays exact normalized weights '[0.09, 0.24, 0.67]' summing to '1.00'.
  * *客观约束*：`c1`[text/ocr]: `{"strings": ["sqrt(d_k) = 2.0", "[0.09, 0.24, 0.67]", "1.00"], "exact": true}`；`c2`[vlm_checklist/vlm]: `{"items": ["3x3 grids clearly aligned", "highlighted active row and column during multiply", "softmax heatmap rows sum to 1.00"]}`
  * *原子 Rubric*：`r1`(controllability): Are all matrix cells crisp 3x3 aligned digits without overlapping fonts? `r2`(controllability): Does 'sqrt(d_k) = 2.0' render accurately throughout normalization? `r3`(controllability): Does the bottom probability row show '[0.09, 0.24, 0.67]' cleanly? `r4`(physics): Do row/column highlights visibly trace matrix multiplication order? `r5`(realism): Is background slate high-contrast and free of visual noise?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R1_08` — Horizontal racing bar chart of clean-grid solar capacity across 5 regions
* **所属分层**：`v1 (Core) + v1_full` ｜ **子类**：`R1b_data_infographic` ｜ **规格**：`9s @ 24fps` ｜ **耦合**：`none` ｜ **轮次**：`1` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`C` vs. 预期最差 `D` — Quantitative dynamic bar proportions vs OCR fidelity.
* **断裂原因分析**：Pure-Code 难点：Programmatic charting handles bar interpolation and dynamic labels trivially. ｜ Pure-DiT 难点：Pure DiT breaks monotonic bar-length-to-number proportionality and corrupts text digits during motion.
* **Turn 1 指令**：Minimalist light editorial chart background displaying an animated horizontal bar chart racing smoothly from year '2016' to '2026' across five labeled bars: 'CHINA 887 GW', 'EU-27 338 GW', 'USA 224 GW', 'INDIA 102 GW', and 'JAPAN 96 GW' at final frame, with vertical gridlines every 200 GW.
  * *客观约束*：`c1`[text/ocr]: `{"strings": ["CHINA 887 GW", "EU-27 338 GW", "USA 224 GW", "INDIA 102 GW", "JAPAN 96 GW"], "exact": true}`；`c2`[count/program]: `{"what": "bars", "value": 5}`
  * *原子 Rubric*：`r1`(controllability): Are exactly five clean horizontal bars rendered with smooth year interpolation from 2016 to 2026? `r2`(controllability): Do bar lengths strictly follow proportional ordering (887 > 338 > 224 > 102 > 96)? `r3`(controllability): Are all five country labels and GW values legible without clipping? `r4`(controllability): Do 200 GW gridlines stay sharp and stationary? `r5`(realism): Is the editorial typography crisp and cleanly spaced?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R1_09` — Vector geometric hexagon emblem assembly with parametric coordinate callouts
* **所属分层**：`v1 (Core) + v1_full` ｜ **子类**：`R1b_data_infographic` ｜ **规格**：`5s @ 24fps` ｜ **耦合**：`none` ｜ **轮次**：`1` ｜ **绑定资产**：`A_svg_brand_emblem`
* **预期最佳路线**：`C` vs. 预期最差 `D` — Vector coordinate brand assembly (paired in CP_03 against photoreal architectural morph R3b_05).
* **断裂原因分析**：Pure-Code 难点：Trivial SVG / geometric spline keyframing. ｜ Pure-DiT 难点：Pure DiT struggles to match exact SVG hexagon coordinates and crisp monospace branding.
* **Turn 1 指令**：Starting from the exact vector coordinates of the reference hexagonal orbital emblem on a dark slate grid, animate six symmetric outer vertices snapping into place at 60-degree intervals as the golden elliptical ring rotates smoothly by 24 degrees to lock around the cyan core, fading in crisp spaced letters 'AETHER LABS' and 'VER 2.60' below.
  * *客观约束*：`c1`[text/ocr]: `{"strings": ["AETHER LABS", "VER 2.60"], "exact": true}`；`c2`[vlm_checklist/vlm]: `{"items": ["exact hexagonal symmetry", "tilted elliptical ring intersects cleanly", "clean dark slate vector background"]}`
  * *原子 Rubric*：`r1`(controllability): Does the assembled emblem form a symmetric regular hexagon around a centered cyan circle? `r2`(controllability): Are the typography strings 'AETHER LABS' and 'VER 2.60' razor-sharp and centered? `r3`(controllability): Does the golden orbital ellipse lock smoothly without wobbling or breaking geometry? `r4`(physics): Are vertex snapping strokes synchronized evenly? `r5`(realism): Is the vector aesthetic clean with zero raster aliasing?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R1_10` — Interactive SQL query plan stepper across SCAN, HASH JOIN, and LIMIT stages
* **所属分层**：`v1 (Core) + v1_full` ｜ **子类**：`R1c_ui_motion_graphics` ｜ **规格**：`12s @ 24fps` ｜ **耦合**：`none` ｜ **轮次**：`1` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`C` vs. 预期最差 `D` — State-machine UI walkthrough with exact numeric row badges.
* **断裂原因分析**：Pure-Code 难点：Code-driven UI timelines render exact DOM states deterministically. ｜ Pure-DiT 难点：Pure DiT hallucinates unreadable small SQL text and violates state sequencing.
* **Turn 1 指令**：Clean split-pane database debugger UI over 12 seconds: left panel highlights a 4-line SQL query line by line while the right operator tree lights up sequentially: 0-4s 'SEQ SCAN orders (1,200 rows)', 4-8s 'HASH JOIN users (340 rows)', 8-12s 'TOP-K SORT -> 42 ROWS OUT', keeping row badge counters razor-sharp.
  * *客观约束*：`c1`[text/ocr]: `{"strings": ["SEQ SCAN orders", "HASH JOIN users", "42 ROWS OUT"], "exact": true}`；`c2`[vlm_checklist/vlm]: `{"items": ["3 sequential active node highlights", "table preview rows update cleanly per operator", "zero UI flicker"]}`
  * *原子 Rubric*：`r1`(controllability): Do all three operator labels ('SEQ SCAN orders', 'HASH JOIN users', '42 ROWS OUT') render crisply? `r2`(controllability): Do active highlights transition sequentially across the three stages over 12 seconds? `r3`(controllability): Are both left SQL pane and right node tree cleanly aligned without overflow? `r4`(controllability): Do numeric counts (1,200 -> 340 -> 42) stay readable without digit corruption? `r5`(realism): Does the UI look modern, steady, and flicker-free?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R1_11` — Responsive three-step checkout price arithmetic state machine
* **所属分层**：`v1 (Core) + v1_full` ｜ **子类**：`R1c_ui_motion_graphics` ｜ **规格**：`9s @ 24fps` ｜ **耦合**：`none` ｜ **轮次**：`1` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`C` vs. 预期最差 `D` — Arithmetic currency ledger + multi-state UI.
* **断裂原因分析**：Pure-Code 难点：Deterministic UI state machine. ｜ Pure-DiT 难点：Pure DiT fails arithmetic consistency ($128+$12=$140) and corrupts currency glyphs.
* **Turn 1 指令**：Minimalist light UI screen showing a 3-step stepper header ('1. CART' -> '2. SHIPPING' -> '3. PAID'). When step 2 activates at 3s, an Express Courier toggle switches on, updating the crisp itemized ledger from '$128.00 + $0.00 = $128.00' to '$128.00 + $12.00 = $140.00' before step 3 stamps 'ORDER CONFIRMED' in green.
  * *客观约束*：`c1`[text/ocr]: `{"strings": ["$128.00", "$12.00", "$140.00", "ORDER CONFIRMED"], "exact": true}`；`c2`[vlm_checklist/vlm]: `{"items": ["3 stepper nodes progress cleanly", "toggle switch state visually flips", "arithmetic equation updates consistently"]}`
  * *原子 Rubric*：`r1`(controllability): Do stepper indicators '1. CART', '2. SHIPPING', '3. PAID' activate in exact order? `r2`(controllability): Does the ledger arithmetically update to '$128.00 + $12.00 = $140.00' when Express turns on? `r3`(controllability): Is 'ORDER CONFIRMED' stamped crisply in the final step? `r4`(controllability): Do toggle animations and layout margins remain pixel-stable? `r5`(realism): Is contrast crisp across all UI labels?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R1_12` — Six-slot Geneva drive intermittent indexing mechanism
* **所属分层**：`v1 (Core) + v1_full` ｜ **子类**：`R1d_cad_kinematics` ｜ **规格**：`12s @ 24fps` ｜ **耦合**：`none` ｜ **轮次**：`1` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`C` vs. 预期最差 `D` — Intermittent locking kinematics + synchronized step counter.
* **断裂原因分析**：Pure-Code 难点：Parametric trigonometric kinematics directly describe Geneva pin-slot engagement. ｜ Pure-DiT 难点：Pure DiT fails zero-velocity dwell intervals and smears radial slot count across turns.
* **Turn 1 指令**：Top-down 2D CAD vector view on white drafting paper: a rotating brass drive crank turns smoothly at a constant 1 revolution every 2 seconds, engaging a 6-slot steel Maltese wheel. Over 12 seconds the wheel indexes exactly 6 discrete 60-degree jumps separated by crisp stationary dwell intervals, while a top-right counter steps 'INDEX: 1/6' through 'INDEX: 6/6'.
  * *客观约束*：`c1`[text/ocr]: `{"strings": ["INDEX: 1/6", "INDEX: 6/6"], "exact": true}`；`c2`[count/program]: `{"what": "slots", "value": 6}`；`c3`[vlm_checklist/vlm]: `{"items": ["6 symmetric slots on driven wheel", "wheel locks completely stationary during dwell phase", "crank pin cleanly enters and exits slots"]}`
  * *原子 Rubric*：`r1`(controllability): Does the driven Geneva wheel have 6 evenly spaced radial slots and crescent locking arcs? `r2`(physics): Does the driven wheel pause completely motionless during the non-contact dwell arcs? `r3`(physics): Does the wheel rotate 60 degrees per pin pass across 6 steps? `r4`(controllability): Does the counter step cleanly from 'INDEX: 1/6' to 'INDEX: 6/6'? `r5`(realism): Is CAD linework sharp with zero interpenetration?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R1_13` — Gradient descent trajectory over 2D Rosenbrock contours with step table
* **所属分层**：`v1_full` ｜ **子类**：`R1a_stem_derivation` ｜ **规格**：`12s @ 24fps` ｜ **耦合**：`none` ｜ **轮次**：`1` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`C` vs. 预期最差 `D` — 2D optimization contour + synchronized numeric iteration ledger.
* **断裂原因分析**：Pure-Code 难点：Programmatic plotting handles algebraic contours and gradient iteration cleanly. ｜ Pure-DiT 难点：Pure DiT blurs small coordinate readouts and loses contour monotonicity.
* **Turn 1 指令**：Dark charcoal mathematical canvas displaying clean elliptical contour lines of 'f(x,y) = (1-x)^2 + 10(y-x^2)^2' with an orange vector trail stepping from '(-1.2, 1.0)' down into the valley minimum '(1.00, 1.00)'. A crisp side ledger updates iteration metrics 'STEP 25 | LR = 0.02 | LOSS = 0.0014'.
  * *客观约束*：`c1`[text/ocr]: `{"strings": ["STEP 25", "LR = 0.02", "LOSS = 0.0014", "(1.00, 1.00)"], "exact": true}`；`c2`[vlm_checklist/vlm]: `{"items": ["smooth curved contour lines", "discrete step path descending valley", "clean ledger alignment"]}`
  * *原子 Rubric*：`r1`(controllability): Are the Rosenbrock contours smooth concentric nested curves without jagged distortion? `r2`(physics): Does the orange descent path converge toward the labeled '(1.00, 1.00)' valley point? `r3`(controllability): Do 'STEP 25', 'LR = 0.02', and 'LOSS = 0.0014' remain razor-sharp? `r4`(controllability): Is the mathematical equation at top free of character corruption? `r5`(realism): Is layout balanced with zero overlapping markers?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R1_14` — Binary search tree AVL rotation rebalancing with balance-factor badges
* **所属分层**：`v1_full` ｜ **子类**：`R1a_stem_derivation` ｜ **规格**：`12s @ 24fps` ｜ **耦合**：`none` ｜ **轮次**：`1` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`C` vs. 预期最差 `D` — Discrete data-structure pointer animation with balance factors.
* **断裂原因分析**：Pure-Code 难点：Symbolic tree pointer updates are elementary in programmatic SVG/canvas stacks. ｜ Pure-DiT 难点：Pure DiT loses edge connectivity and mutates node integers during tree rotation.
* **Turn 1 指令**：Clean dark-mode computer science diagram showing five integer nodes (30, 20, 10, 25, 40) connected by straight edges. When node '5' inserts under '10', a bright amber highlight marks the imbalance 'BF = +2' on root '30', executing an animated right rotation that restores 'BF = 0' cleanly beneath top title 'AVL RIGHT ROTATION'.
  * *客观约束*：`c1`[text/ocr]: `{"strings": ["AVL RIGHT ROTATION", "BF = +2", "BF = 0"], "exact": true}`；`c2`[count/program]: `{"what": "tree_nodes", "value": 6}`
  * *原子 Rubric*：`r1`(controllability): Do all six integer node circles maintain crisp readable digits during motion? `r2`(controllability): Does 'BF = +2' visibly trigger before rotating right to 'BF = 0'? `r3`(physics): Do parent-child connector edges remain attached to node centers throughout rotation? `r4`(controllability): Does 'AVL RIGHT ROTATION' stay crisp at top? `r5`(realism): Is node spacing symmetric and overlap-free?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R1_15` — Snell's law optical dispersion vector derivation with exact angle readouts
* **所属分层**：`v1_full` ｜ **子类**：`R1a_stem_derivation` ｜ **规格**：`8s @ 24fps` ｜ **耦合**：`none` ｜ **轮次**：`1` ｜ **绑定资产**：`A_svg_snell_prism`
* **预期最佳路线**：`C` vs. 预期最差 `D` — Paired in CP_09 against photoreal misty prism R3d_08.
* **断裂原因分析**：Pure-Code 难点：Deterministic trigonometry renders Snell refraction diagrams accurately. ｜ Pure-DiT 难点：Pure DiT garbles angle symbols and sends rays inconsistently through faces.
* **Turn 1 指令**：Against a crisp navy engineering background matching the optical prism diagram, sweep a white incident laser beam onto the left face of a 60-degree glass prism ('n = 1.52') as dashed surface normals appear and separated red, green, and violet exit rays plot exact refraction angles 'theta_1 = 42.0 deg' and 'delta_min = 38.9 deg'.
  * *客观约束*：`c1`[text/ocr]: `{"strings": ["n = 1.52", "theta_1 = 42.0 deg", "delta_min = 38.9 deg"], "exact": true}`；`c2`[vlm_checklist/vlm]: `{"items": ["clean equilateral triangle geometry", "dashed normal lines perpendicular to prism face", "red ray bends less than violet"]}`
  * *原子 Rubric*：`r1`(controllability): Is the 60-degree equilateral prism razor-sharp with dashed perpendicular surface normals? `r2`(physics): Does violet bend more steeply than red upon exiting the right prism face? `r3`(controllability): Are 'n = 1.52', 'theta_1 = 42.0 deg', and 'delta_min = 38.9 deg' completely crisp? `r4`(controllability): Do ray intersection vertices stay anchored exactly on the prism boundary? `r5`(realism): Is color contrast crisp on navy background?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R1_16` — Sankey energy-flow ribbon diagram balancing 100.0 TW global input to end-uses
* **所属分层**：`v1_full` ｜ **子类**：`R1b_data_infographic` ｜ **规格**：`8s @ 24fps` ｜ **耦合**：`none` ｜ **轮次**：`1` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`C` vs. 预期最差 `D` — Conservation-constrained Sankey infographic.
* **断裂原因分析**：Pure-Code 难点：Bezier ribbon thickness formulas enforce exact flow conservation. ｜ Pure-DiT 难点：Pure DiT fails percentage sum conservation and muddles dense ribbon text.
* **Turn 1 指令**：Clean light-slate infographic canvas drawing a left-to-right Sankey diagram splitting 'SOLAR 42.0%', 'WIND 31.5%', and 'HYDRO 26.5%' smoothly across curving proportional ribbons into four consumer sectors ('INDUSTRY 38.0%', 'BUILDINGS 29.0%', 'TRANSPORT 22.0%', 'LOSSES 11.0%'), with a crisp bottom check badge 'SUM = 100.0%'.
  * *客观约束*：`c1`[text/ocr]: `{"strings": ["SOLAR 42.0%", "WIND 31.5%", "HYDRO 26.5%", "SUM = 100.0%"], "exact": true}`；`c2`[vlm_checklist/vlm]: `{"items": ["smooth proportional curved flow bands", "3 source blocks and 4 sink blocks", "zero ribbon overlap glitches"]}`
  * *原子 Rubric*：`r1`(controllability): Are all percentage labels on left sources and 'SUM = 100.0%' crisp and readable? `r2`(controllability): Do Sankey band thicknesses match numeric shares visually (42% > 31.5% > 26.5%)? `r3`(controllability): Are there cleanly 3 input blocks feeding 4 output sector blocks? `r4`(physics): Do curved ribbons align flush with source/sink block heights? `r5`(realism): Is typography crisp without overlap?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R1_17` — Animated candlesticks OHLC financial chart with moving-average crossover alert
* **所属分层**：`v1_full` ｜ **子类**：`R1b_data_infographic` ｜ **规格**：`8s @ 24fps` ｜ **耦合**：`none` ｜ **轮次**：`1` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`C` vs. 预期最差 `D` — Dense financial candle geometry + crossover callout.
* **断裂原因分析**：Pure-Code 难点：Code chart libraries draw OHLC geometry natively. ｜ Pure-DiT 难点：Pure DiT smears candlestick wicks and misprints currency numerals.
* **Turn 1 指令**：Dark trading terminal chart rendering 24 crisp green and red OHLC candlesticks scrolling across price ticks '$100' to '$140', while smooth cyan 7-day and amber 20-day moving-average curves cross upward at bar 16, popping a sharp emerald badge reading 'GOLDEN CROSS // $124.80 | +8.4%'.
  * *客观约束*：`c1`[text/ocr]: `{"strings": ["$100", "$140", "GOLDEN CROSS", "$124.80", "+8.4%"], "exact": true}`；`c2`[vlm_checklist/vlm]: `{"items": ["thin wicks centered on OHLC candle bodies", "two distinct smooth MA lines intersecting", "steady price grid"]}`
  * *原子 Rubric*：`r1`(controllability): Do candlesticks show crisp vertical high-low wicks centered on rectangular bodies? `r2`(physics): Does the cyan fast line cross above the amber slow line cleanly beneath the callout? `r3`(controllability): Does the alert badge accurately read 'GOLDEN CROSS // $124.80 | +8.4%'? `r4`(controllability): Do horizontal y-axis dollar labels stay stable without shimmer? `r5`(realism): Is color separation crisp?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R1_18` — Synchronized multi-axis radar polygon comparing 3 neural model profiles
* **所属分层**：`v1_full` ｜ **子类**：`R1b_data_infographic` ｜ **规格**：`8s @ 24fps` ｜ **耦合**：`none` ｜ **轮次**：`1` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`C` vs. 预期最差 `D` — Polar polygon data overlay + perimeter OCR.
* **断裂原因分析**：Pure-Code 难点：Polar coordinate plotting is trivial in script. ｜ Pure-DiT 难点：Pure DiT warps hexagonal spokes and scrambles six perimeter strings simultaneously.
* **Turn 1 指令**：Minimalist dark telemetry spider chart with 6 crisp radial axes ('PHYSICS', 'OCR', 'SEAM', 'DRIFT', 'SPEED', 'ANATOMY') and rings at 25/50/75/100. Three translucent polygons draw sequentially: Blue ('PURE CODE'), Orange ('PURE PIXEL'), and Emerald ('HYBRID ROUTED'), ending with a bottom summary chip 'ORACLE GAIN +28.4%'.
  * *客观约束*：`c1`[text/ocr]: `{"strings": ["PHYSICS", "OCR", "ANATOMY", "ORACLE GAIN +28.4%"], "exact": true}`；`c2`[count/program]: `{"what": "axes", "value": 6}`
  * *原子 Rubric*：`r1`(controllability): Does the radar web feature 6 clean radial spokes with concentric hexagonal rings? `r2`(controllability): Are all spoke labels ('PHYSICS', 'OCR', 'ANATOMY', etc.) legible around the perimeter? `r3`(controllability): Do three distinct colored polygons animate smoothly onto the spokes? `r4`(controllability): Is 'ORACLE GAIN +28.4%' rendered sharply at the bottom? `r5`(realism): Is chart symmetry crisp?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R1_19` — Code-diff pull-request review UI toggling 3 inline comments and green CI checks
* **所属分层**：`v1_full` ｜ **子类**：`R1c_ui_motion_graphics` ｜ **规格**：`12s @ 24fps` ｜ **耦合**：`none` ｜ **轮次**：`1` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`C` vs. 预期最差 `D` — Monospace syntax-highlighted UI diff sequence.
* **断裂原因分析**：Pure-Code 难点：Web UI code components handle syntax highlighting and state transitions directly. ｜ Pure-DiT 难点：Pure DiT cannot render legible long monospace code diffs over 12 seconds.
* **Turn 1 指令**：Clean light-mode developer code-review web screen showing a split diff panel over 12 seconds: line '-   delay = 50' turns highlighted emerald '+   backoff = exp(retry) * 2', two inline review comments slide open cleanly, and the bottom status pill flips sequentially from 'PENDING (2/3)' to 'ALL 3 CHECKS PASSED'.
  * *客观约束*：`c1`[text/ocr]: `{"strings": ["PENDING (2/3)", "ALL 3 CHECKS PASSED", "backoff = exp(retry) * 2"], "exact": true}`；`c2`[vlm_checklist/vlm]: `{"items": ["crisp monospace code font", "sequential diff highlight and comment expansion", "steady status transition"]}`
  * *原子 Rubric*：`r1`(controllability): Is the monospace diff code '+   backoff = exp(retry) * 2' cleanly readable without garbling? `r2`(controllability): Does the CI badge cleanly transition from 'PENDING (2/3)' to 'ALL 3 CHECKS PASSED'? `r3`(controllability): Do two inline review comment cards expand smoothly without pushing text off-screen? `r4`(controllability): Are red deletion and green addition diff highlights aligned to lines? `r5`(realism): Zero text shimmer across 12 seconds?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R1_20` — Multi-channel audio mixer UI with crisp dB meters and mute-solo state transitions
* **所属分层**：`v1_full` ｜ **子类**：`R1c_ui_motion_graphics` ｜ **规格**：`8s @ 24fps` ｜ **耦合**：`none` ｜ **轮次**：`1` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`C` vs. 预期最差 `D` — Paired in CP_10 against smoky jazz club R2_08 -> studio DAW UI.
* **断裂原因分析**：Pure-Code 难点：Programmatic UI sliders + meter bars render deterministically. ｜ Pure-DiT 难点：Pure DiT smears dense dB scales and decouples fader position from readout numbers.
* **Turn 1 指令**：Dark studio DAW mixer interface showing 4 vertical channel strips ('VOX', 'BASS', 'DRUMS', 'SYNTH') with crisp calibrated dB scale marks ('+6', '0', '-12', '-48'). At 3s, the orange 'SOLO' button lights up on 'DRUMS' while channel 'BASS' fader slides cleanly down to '-12.0 dB' and header badge displays 'ACTIVE: DRUMS SOLO'.
  * *客观约束*：`c1`[text/ocr]: `{"strings": ["VOX", "BASS", "DRUMS", "SYNTH", "-12.0 dB", "ACTIVE: DRUMS SOLO"], "exact": true}`；`c2`[count/program]: `{"what": "channel_strips", "value": 4}`
  * *原子 Rubric*：`r1`(controllability): Are all 4 channel strip labels ('VOX', 'BASS', 'DRUMS', 'SYNTH') sharp and aligned? `r2`(controllability): Does 'BASS' fader knob glide smoothly to '-12.0 dB' mark? `r3`(controllability): Does the 'SOLO' pill illuminate cleanly on 'DRUMS' with 'ACTIVE: DRUMS SOLO' readout? `r4`(controllability): Do vertical peak LED meters animate smoothly in crisp segmented bars? `r5`(realism): Are dB scale tick labels legible and stationary?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R1_21` — Calendar sprint Kanban board smoothly moving 3 cards across workflow columns
* **所属分层**：`v1_full` ｜ **子类**：`R1c_ui_motion_graphics` ｜ **规格**：`8s @ 24fps` ｜ **耦合**：`none` ｜ **轮次**：`1` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`C` vs. 预期最差 `D` — Stateful Kanban board card transfer + count conservation.
* **断裂原因分析**：Pure-Code 难点：DOM layout transitions guarantee invariant card counts and typography. ｜ Pure-DiT 难点：Pure DiT melts card text during dragging and fails column counter conservation.
* **Turn 1 指令**：Clean light productivity Kanban board with 3 columns ('TODO: 2', 'IN REVIEW: 1', 'MERGED: 0'). Over 8 seconds, task card '#402 AUTH PATCH' slides cleanly from column 1 into column 2 and then column 3 while column header counters update atomically to 'TODO: 1', 'IN REVIEW: 1', and 'MERGED: 1'.
  * *客观约束*：`c1`[text/ocr]: `{"strings": ["#402 AUTH PATCH", "TODO: 1", "IN REVIEW: 1", "MERGED: 1"], "exact": true}`；`c2`[count/program]: `{"what": "columns", "value": 3}`
  * *原子 Rubric*：`r1`(controllability): Do the 3 column headers update arithmetically as the card moves across? `r2`(controllability): Does '#402 AUTH PATCH' stay sharp and unblurred throughout horizontal drag? `r3`(preservation): Do unmoved cards stay completely stationary in their columns? `r4`(realism): Are card drop shadows and borders clean? `r5`(controllability): Are header totals consistent with visible card counts?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R1_22` — Scotch yoke sinusoidal harmonic actuator converting uniform crank angle to x = R cos(wt)
* **所属分层**：`v1_full` ｜ **子类**：`R1d_cad_kinematics` ｜ **规格**：`8s @ 24fps` ｜ **耦合**：`none` ｜ **轮次**：`1` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`C` vs. 预期最差 `D` — Exact mechanical-to-sinusoid kinematic coupling.
* **断裂原因分析**：Pure-Code 难点：Closed-form trig kinematics drive Scotch yoke geometry identically. ｜ Pure-DiT 难点：Pure DiT decouples crank pin from slot wall and breaks phase match with the graph.
* **Turn 1 指令**：Precision 2D mechanical CAD diagram on white grid paper: a blue crank pin rotating clockwise at constant angular speed inside a vertical brass slot drives a horizontal red piston rod in exact simple harmonic motion. On the right, a live synchronized green trace draws 'x(t) = 1.00 cos(2*pi*t/2)' matching the piston position.
  * *客观约束*：`c1`[text/ocr]: `{"strings": ["x(t) = 1.00 cos(2*pi*t/2)"], "exact": true}`；`c2`[vlm_checklist/vlm]: `{"items": ["crank pin stays locked inside vertical slot", "horizontal rod moves strictly in x without y drift", "sine curve trace aligns horizontally with piston tip"]}`
  * *原子 Rubric*：`r1`(physics): Does the rotating pin track flush inside the vertical slotted yoke without clipping through? `r2`(physics): Does the horizontal piston slide smoothly back and forth strictly along the x-axis? `r3`(controllability): Does the live green waveform align at the exact vertical height/phase of the mechanism? `r4`(controllability): Is the equation 'x(t) = 1.00 cos(2*pi*t/2)' clean and legible? `r5`(realism): Is CAD drafting linework crisp?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R1_23` — Eccentric elliptical cam and spring-loaded roller follower lift-curve plotter
* **所属分层**：`v1_full` ｜ **子类**：`R1d_cad_kinematics` ｜ **规格**：`8s @ 24fps` ｜ **耦合**：`none` ｜ **轮次**：`1` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`C` vs. 预期最差 `D` — Tangent cam-follower kinematics + helical spring deformation.
* **断裂原因分析**：Pure-Code 难点：Parametric cam contact profile and spring helix formulas are exact in code. ｜ Pure-DiT 难点：Pure DiT lets follower float above or penetrate cam surface and mutates spring coils.
* **Turn 1 指令**：Clean technical CAD side view on slate background: an elliptical cam profile turns smoothly 2 full revolutions over 8 seconds, pushing a vertical spring-loaded roller follower upward twice per turn while plotting a crisp bottom lift-curve chart reading 'MAX LIFT: 24.0 mm | 2 CYCLES/REV'.
  * *客观约束*：`c1`[text/ocr]: `{"strings": ["MAX LIFT: 24.0 mm", "2 CYCLES/REV"], "exact": true}`；`c2`[vlm_checklist/vlm]: `{"items": ["roller maintains continuous tangent contact on cam rim", "coil spring compresses coherently as follower rises", "4 total lift peaks across 2 revolutions"]}`
  * *原子 Rubric*：`r1`(physics): Does the circular roller maintain tangent rolling contact on the elliptical cam surface? `r2`(controllability): Does the helical spring compress and extend smoothly without losing coil count? `r3`(physics): Does the bottom lift plot show 2 lift cycles per revolution cleanly? `r4`(controllability): Is 'MAX LIFT: 24.0 mm | 2 CYCLES/REV' legible and crisp? `r5`(realism): Is line weight clean and uniform?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R1_24` — Orthographic wireframe 3:1 spur gear mesh verification with involute pitch circles
* **所属分层**：`v1_full` ｜ **子类**：`R1d_cad_kinematics` ｜ **规格**：`8s @ 24fps` ｜ **耦合**：`none` ｜ **轮次**：`1` ｜ **绑定资产**：`A_mesh_gear_3to1`
* **预期最佳路线**：`C` vs. 预期最差 `D` — Paired in CP_11 against photoreal brass gear forge scene R3c_11.
* **断裂原因分析**：Pure-Code 难点：Involute pitch geometry + 3:1 angular phase relationship are exact in code. ｜ Pure-DiT 难点：Pure DiT melts meshing teeth and loses the 3:1 speed ratio.
* **Turn 1 指令**：Clean orthographic engineering blueprint view derived from the 3:1 spur gear pair mesh: a 12-tooth copper pinion on the left meshes without overlap against a 36-tooth steel spur gear on the right, highlighting dashed pitch-circle tangency and crisp center-distance badge 'Z1=12 | Z2=36 | CD = 1.20 m | 3:1'.
  * *客观约束*：`c1`[text/ocr]: `{"strings": ["Z1=12", "Z2=36", "CD = 1.20 m", "3:1"], "exact": true}`；`c2`[vlm_checklist/vlm]: `{"items": ["clear tangent dashed pitch circles", "teeth interleave cleanly at mesh point", "left gear turns 3x faster than right gear"]}`
  * *原子 Rubric*：`r1`(physics): Do pinion teeth cleanly enter spaces between larger gear teeth without overlapping? `r2`(physics): Does the smaller 12-tooth gear rotate visibly 3 times faster than the 36-tooth gear? `r3`(controllability): Are dashed pitch circles shown touching tangentially at the mesh point? `r4`(controllability): Are 'Z1=12', 'Z2=36', 'CD = 1.20 m', and '3:1' sharp and uncorrupted? `r5`(realism): Is blueprint vector grid crisp?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

### 4.2 R2 阵营：Pure-DiT 优势区（24 题，`R2_01`–`R2_24`）

#### `R2_01` — Chef stir-frying over open wok flames with facial concentration
* **所属分层**：`v1 (Core) + v1_full` ｜ **子类**：`R2a_human_acting` ｜ **规格**：`8s @ 24fps` ｜ **耦合**：`none` ｜ **轮次**：`1` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`D` vs. 预期最差 `C` — Expressive human acting with skin lighting and fire/steam breaks Pure-Code.
* **断裂原因分析**：Pure-Code 难点：Procedural 3D human acting, cloth, facial skin, and coupled wok fire/steam look synthetic and require huge manual rigging. ｜ Pure-DiT 难点：Pure DiT's core strength: high visual density human acting + organic fire/steam.
* **Turn 1 指令**：Medium close-up in a bustling restaurant kitchen: an experienced chef in a white coat tosses vegetables inside a seasoned carbon-steel wok over roaring orange gas flames. Show natural wrist-flick dexterity, subtle brow concentration, rising steam, and warm flickering firelight reflecting across the chef's face and stainless hood.
  * *客观约束*：`c1`[vlm_checklist/vlm]: `{"items": ["natural facial expression", "realistic hands gripping wok handle", "convincing wok flames and steam", "consistent lighting on skin"]}`
  * *原子 Rubric*：`r1`(realism): Are the chef's face, skin pores, and brow concentration photorealistic and stable? `r2`(realism): Do the chef's hands grip the wok handle naturally without fused or extra fingers? `r3`(realism): Do orange flames and steam curl organically around the tossed ingredients? `r4`(realism): Does warm firelight dynamically illuminate the chef's coat and metal surfaces? `r5`(preservation): Is the kitchen scene coherent across all 8 seconds without identity shifts?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R2_02` — Violinist performing vibrato passage under warm stage spotlight
* **所属分层**：`v1 (Core) + v1_full` ｜ **子类**：`R2a_human_acting` ｜ **规格**：`8s @ 24fps` ｜ **耦合**：`none` ｜ **轮次**：`1` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`D, H4` vs. 预期最差 `C` — Fine human dexterity + silk/hair dynamics favor Pure DiT.
* **断裂原因分析**：Pure-Code 难点：Fine finger micro-motion, hair strands, silk physics, and emotive face cannot be synthesized realistically via code alone. ｜ Pure-DiT 难点：Pure DiT excels at expressive musical performance.
* **Turn 1 指令**：Cinematic medium shot of a concert violinist in a dark silk blouse playing an expressive passage under a warm overhead spotlight. Capture subtle left-hand finger vibrato on the fingerboard, smooth right-hand bow strokes across the strings, swaying hair strands, and gentle dust motes drifting in the light beam.
  * *客观约束*：`c1`[vlm_checklist/vlm]: `{"items": ["violin and bow geometry intact", "plausible left-hand fingering", "expressive facial emotion", "natural hair and fabric motion"]}`
  * *原子 Rubric*：`r1`(realism): Do the violinist's facial expression and eye focus convey natural human performance? `r2`(realism): Do left-hand fingers articulate convincingly along the violin neck without melting? `r3`(realism): Does the bow remain straight and move smoothly across the strings? `r4`(realism): Do silk blouse folds and loose hair strands respond organically to body sway? `r5`(realism): Are warm spotlight falloff and floating dust motes photorealistic?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R2_03` — Border collie sprinting through shallow sunset surf
* **所属分层**：`v1 (Core) + v1_full` ｜ **子类**：`R2b_organic_fluid_nature` ｜ **规格**：`8s @ 24fps` ｜ **耦合**：`none` ｜ **轮次**：`1` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`D` vs. 预期最差 `C` — Quadruped fur + turbulent surf spray is Pure DiT territory.
* **断裂原因分析**：Pure-Code 难点：Simulating quadruped muscle/fur + turbulent ocean foam + wet sand shaders purely in code is prohibitively complex. ｜ Pure-DiT 难点：Pure DiT naturally generates rich fur, surf foam, and golden-hour lighting.
* **Turn 1 指令**：Low tracking shot along a wet sandy beach at golden hour as a black-and-white border collie sprints joyfully through shallow foaming ocean waves, kicking up glistening spray droplets while wet fur ripples and mirrors of sunset light shimmer across the retreating surf.
  * *客观约束*：`c1`[vlm_checklist/vlm]: `{"items": ["four legs intact in galloping gait", "realistic wet fur texture", "splash droplets react to paws", "golden-hour water reflections"]}`
  * *原子 Rubric*：`r1`(realism): Does the border collie maintain four anatomically plausible legs throughout the sprint? `r2`(realism): Do wet fur locks and tail hairs deform organically with running momentum? `r3`(physics): Do translucent water splashes and sea foam erupt convincingly around the paws? `r4`(realism): Does wet sand reflect the sunset sky and dog silhouette naturally? `r5`(realism): Is the low-angle camera tracking smooth without jarring temporal artifacts?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R2_04` — Gusty autumn wind over misty birch forest and mountain stream
* **所属分层**：`v1 (Core) + v1_full` ｜ **子类**：`R2b_organic_fluid_nature` ｜ **规格**：`8s @ 24fps` ｜ **耦合**：`none` ｜ **轮次**：`1` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`D` vs. 预期最差 `C` — High-entropy organic foliage, mist, and stream turbulence favor Pure DiT.
* **断裂原因分析**：Pure-Code 难点：Thousands of chaotic deforming leaves, mist scattering, and whitewater cannot be coded cleanly without heavy production assets. ｜ Pure-DiT 难点：Pure DiT generates dense natural stochasticity effortlessly.
* **Turn 1 指令**：Wide handheld-style nature shot of a misty mountain birch grove beside a rocky clear stream in autumn: sudden wind gusts sweep thousands of golden leaves into the air, tall grass ripples in waves, and turbulent water rushes over mossy stones under dappled morning sunbeams.
  * *客观约束*：`c1`[vlm_checklist/vlm]: `{"items": ["thousands of fluttering leaves", "coherent wind wave in grass", "turbulent stream water", "volumetric morning mist"]}`
  * *原子 Rubric*：`r1`(realism): Do thousands of golden leaves flutter and drift naturally in coherent wind gusts? `r2`(realism): Do tall grass and birch branches sway smoothly with consistent wind direction? `r3`(realism): Does the mountain stream exhibit realistic whitewater foam around mossy rocks? `r4`(realism): Do volumetric sunbeams filter convincingly through drifting morning mist? `r5`(realism): Is the scene free of repetitive tiled textures or rigid geometric stiffness?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R2_05` — Rain-slicked Tokyo back alley at night with neon puddle ripples
* **所属分层**：`v1 (Core) + v1_full` ｜ **子类**：`R2c_cinematic_vfx` ｜ **规格**：`8s @ 24fps` ｜ **耦合**：`none` ｜ **轮次**：`1` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`D` vs. 预期最差 `C` — Photoreal night rain, refraction, and bokeh are classic Pure DiT strengths.
* **断裂原因分析**：Pure-Code 难点：Coupled rain droplets, wet micro-surface BRDFs, umbrella refraction, and city clutter are infeasible for standalone code. ｜ Pure-DiT 难点：Pure DiT excels at wet night cinematography without strict alphanumeric text constraints.
* **Turn 1 指令**：Slow-motion cinematic shot in a narrow rain-soaked alley at night: raindrops impact dark asphalt puddles creating overlapping concentric ripples that fracture glowing magenta and cyan neon reflections, while rain streams off a clear vinyl umbrella carried past steaming street vents.
  * *客观约束*：`c1`[vlm_checklist/vlm]: `{"items": ["raindrop ripples distort neon reflections", "wet specular asphalt", "translucent umbrella water runoff", "shallow cinema bokeh"]}`
  * *原子 Rubric*：`r1`(physics): Do raindrops visibly produce concentric ripples across wet asphalt puddles? `r2`(realism): Do magenta and cyan neon reflections distort plausibly across the water ripples? `r3`(realism): Does the clear vinyl umbrella refract background lights while shedding water droplets? `r4`(realism): Are rising vent steam and shallow depth-of-field bokeh rendered cinematically? `r5`(realism): Is temporal flicker minimal across dark wet shadows?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R2_06` — Macro crimson ink and gold pigment swirling inside backlit glass sphere
* **所属分层**：`v1 (Core) + v1_full` ｜ **子类**：`R2c_cinematic_vfx` ｜ **规格**：`8s @ 24fps` ｜ **耦合**：`none` ｜ **轮次**：`1` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`D` vs. 预期最差 `C` — Macro fluid pigment and optical caustics strongly favor Pure DiT.
* **断裂原因分析**：Pure-Code 难点：High-resolution Navier-Stokes multi-phase pearlescent fluid with glass refraction cannot be authored by general coding agents. ｜ Pure-DiT 难点：Pure DiT captures fluid ink aesthetics seamlessly.
* **Turn 1 指令**：Extreme macro 100mm slow-motion shot against a dark studio backdrop: dense crimson ink and shimmering gold pearlescent pigment are injected into clear water inside a backlit glass sphere, blooming into intricate turbulent plumes and velvety vortex curls with luminous subsurface glow.
  * *客观约束*：`c1`[vlm_checklist/vlm]: `{"items": ["turbulent fluid plumes", "gold shimmer particles suspended", "glass sphere rim refraction", "subsurface light scatter"]}`
  * *原子 Rubric*：`r1`(realism): Do crimson and gold plumes evolve into realistic multi-scale turbulent eddies? `r2`(realism): Does gold pearlescent pigment catch specular backlight naturally inside the fluid? `r3`(realism): Does the surrounding glass sphere show clean curved rim highlights and refraction? `r4`(realism): Does light scatter smoothly through dense vs. dilute ink regions? `r5`(realism): Is motion silky smooth without blocky artifacts or sudden frame jumps?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R2_07` — Ceramicist centering spinning wet porcelain clay with focused hands
* **所属分层**：`v1 (Core) + v1_full` ｜ **子类**：`R2a_human_acting` ｜ **规格**：`8s @ 24fps` ｜ **耦合**：`none` ｜ **轮次**：`1` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`D` vs. 预期最差 `C` — Organic deformable clay under multi-finger human contact breaks Pure Code.
* **断裂原因分析**：Pure-Code 难点：Deformable wet visco-plastic clay + multi-finger skin contact is vastly complex to code procedurally. ｜ Pure-DiT 难点：Strength area of frontier Pure DiT: tactile organic hand-clay dynamics.
* **Turn 1 指令**：Intimate workshop close-up under warm north-facing window light: a ceramicist in a linen apron shapes a tall slender porcelain vase on a spinning potter's wheel. Show glossy wet clay slip gleaming under fingers, subtle palm and thumb counter-pressure lifting the rim smoothly upward, fine clay droplets on forearms, and calm focused breathing.
  * *客观约束*：`c1`[vlm_checklist/vlm]: `{"items": ["anatomically coherent hands pressing clay", "smooth symmetric upward clay wall formation", "realistic wet slip sheen and cloth texture"]}`
  * *原子 Rubric*：`r1`(realism): Do both hands maintain realistic five-finger anatomy wrapped around the spinning clay? `r2`(realism): Does the porcelain rim glide smoothly upward without wobbling or melting artifacts? `r3`(realism): Are wet slip highlights and moisture droplets on skin photorealistic? `r4`(preservation): Do linen apron folds and ceramicist posture stay coherent over 8 seconds? `r5`(realism): Is window lighting soft and natural across skin and clay?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R2_08` — Jazz saxophonist improvising beneath moody amber club spotlight
* **所属分层**：`v1 (Core) + v1_full` ｜ **子类**：`R2a_human_acting` ｜ **规格**：`8s @ 24fps` ｜ **耦合**：`none` ｜ **轮次**：`1` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`D` vs. 预期最差 `C` — Human musical expression + fine brass speculars.
* **断裂原因分析**：Pure-Code 难点：Photoreal facial embouchure, articulated human hands, and atmospheric stage haze break Pure Code. ｜ Pure-DiT 难点：Pure DiT excels at musical human performance and specular lighting.
* **Turn 1 指令**：Shallow depth-of-field medium shot in a dim basement jazz club: a tenor saxophonist with eyes half-closed performs an expressive solo. Capture rapid natural finger movement across brass keywork, puffed cheeks and embouchure tension, warm amber rim-light reflecting off lacquered brass curves, and drifting ambient haze.
  * *客观约束*：`c1`[vlm_checklist/vlm]: `{"items": ["expressive musician face and embouchure", "believable finger keywork articulation", "authentic lacquered brass reflections and bokeh"]}`
  * *原子 Rubric*：`r1`(realism): Do facial cheeks, brow tension, and mouthpiece contact look human and natural? `r2`(realism): Do fingers articulate saxophone keys naturally without merging into brass rods? `r3`(realism): Are specular amber highlights along the curved brass bell realistic? `r4`(realism): Does club haze drift organically through the rim light? `r5`(preservation): Is instrument geometry and musician identity stable across the clip?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R2_09` — Wild red fox springing into deep sunlit alpine powder snow
* **所属分层**：`v1 (Core) + v1_full` ｜ **子类**：`R2b_organic_fluid_nature` ｜ **规格**：`8s @ 24fps` ｜ **耦合**：`none` ｜ **轮次**：`1` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`D` vs. 预期最差 `C` — Organic mammal biomechanics + backlit snow powder burst.
* **断裂原因分析**：Pure-Code 难点：Articulated mammal fur grooming + particle snow dynamics in Pure Code look synthetic. ｜ Pure-DiT 难点：Core natural fauna strength for Pure DiT.
* **Turn 1 指令**：Telephoto tracking shot across an untouched snow-covered alpine clearing at morning golden hour: a thick-coated wild red fox crouches briefly, springs cleanly forward in a graceful arc, and plunges nose-first into deep loose powder snow, kicking up glistening sunlit snow crystals while its bushy white-tipped tail flicks upward.
  * *客观约束*：`c1`[vlm_checklist/vlm]: `{"items": ["natural quadruped crouch and leap biomechanics", "dense windswept fur texture", "airborne sunlit powder snow plume"]}`
  * *原子 Rubric*：`r1`(realism): Are the fox's proportions, bushy tail, and leaping posture biologically natural? `r2`(realism): Do individual fur hairs and ear tufts look sharp rather than plastic? `r3`(realism): Does the snow burst upward as fine backlit powder particles upon impact? `r4`(realism): Are morning shadows across drifted snow soft and realistic blue-gold? `r5`(preservation): Does the tracking camera follow smoothly without abrupt background jumps?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R2_10` — Translucent turquoise ocean wave curling into hollow barrel at sunset
* **所属分层**：`v1 (Core) + v1_full` ｜ **子类**：`R2b_organic_fluid_nature` ｜ **规格**：`8s @ 24fps` ｜ **耦合**：`none` ｜ **轮次**：`1` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`D` vs. 预期最差 `C` — Transmissive free-surface fluid curl + sunset subsurface scatter.
* **断裂原因分析**：Pure-Code 难点：Subsurface-lit breaking ocean fluid + foam lace requires giant custom CFD + shading rigs in Pure Code. ｜ Pure-DiT 难点：Pure DiT excels at organic ocean curl aesthetics.
* **Turn 1 指令**：Water-level 120fps slow-motion shot looking straight down a glassy turquoise ocean barrel at sunset: a clean swell pitches forward, throwing a luminous amber-lit translucent lip over hollow shadowed water while fine mist trails off the crest and tiny droplets dance across the camera housing.
  * *客观约束*：`c1`[vlm_checklist/vlm]: `{"items": ["coherent curling wave lip", "subsurface golden transmission through water", "fine mist spray and surface foam trails"]}`
  * *原子 Rubric*：`r1`(realism): Does the ocean wave curl cleanly into a continuous hollow barrel tube? `r2`(realism): Does sunset light transmit realistically through the thin green-amber water crest? `r3`(realism): Are surface foam lace patterns and airborne droplets organic? `r4`(realism): Is there zero geometric faceting or rigid mesh boundary? `r5`(preservation): Is slow-motion fluid evolution smooth across all 8 seconds?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R2_11` — Handheld sunbeams through antique amber glass bottles casting walnut caustics
* **所属分层**：`v1 (Core) + v1_full` ｜ **子类**：`R2c_cinematic_vfx` ｜ **规格**：`8s @ 24fps` ｜ **耦合**：`none` ｜ **轮次**：`1` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`D` vs. 预期最差 `C` — Chromatic caustics through imperfect hand-blown glass.
* **断裂原因分析**：Pure-Code 难点：Spectral glass caustics + antique imperfect textures are heavy path-tracing tasks for Pure Code. ｜ Pure-DiT 难点：Photoreal optical VFX strength for Pure DiT.
* **Turn 1 指令**：Slow creeping handheld close-up across a dusty sunlit antique walnut table holding hand-blown cobalt, emerald, and amber apothecary bottles containing cork stoppers and dried botanicals. As shifting afternoon sunbeams glide past the window blinds, vivid multi-colored caustic light bands ripple smoothly across the textured wood grain.
  * *客观约束*：`c1`[vlm_checklist/vlm]: `{"items": ["hand-blown glass thickness variations", "vibrant chromatic caustics tracking across wood", "floating dust motes in sunbeams"]}`
  * *原子 Rubric*：`r1`(realism): Do cobalt, emerald, and amber bottles show authentic glass wall thickness and imperfections? `r2`(realism): Do colorful caustic patterns cast onto walnut wood shift coherently as light moves? `r3`(realism): Are botanical stems inside glass refracted realistically? `r4`(realism): Do dust motes shimmer softly inside window shafts? `r5`(preservation): Do bottles remain stationary without melting while camera glides?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R2_12` — Incandescent pahoehoe lava cascading off black basalt cliffs into surf steam
* **所属分层**：`v1 (Core) + v1_full` ｜ **子类**：`R2c_cinematic_vfx` ｜ **规格**：`8s @ 24fps` ｜ **耦合**：`none` ｜ **轮次**：`1` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`D` vs. 预期最差 `C` — Multi-phase incandescent magma + ocean steam VFX.
* **断裂原因分析**：Pure-Code 难点：Viscous lava solidification + glowing volumetric steam/ocean surf requires extreme simulation cost in Pure Code. ｜ Pure-DiT 难点：Cinematic VFX showcase for Pure DiT.
* **Turn 1 指令**：Dramatic twilight coastal cliff shot: sluggish, glowing orange-crimson basaltic lava oozes over jagged black rock ledges and drops into churning ocean waves below, instantly erupting into towering illuminated white steam plumes that glow fiery orange from beneath while black crust fractures across the molten flow.
  * *客观约束*：`c1`[vlm_checklist/vlm]: `{"items": ["viscous cooling black crust over glowing magma", "explosive steam plumes lit from below by magma glow", "turbulent dark ocean waves colliding with cliff"]}`
  * *原子 Rubric*：`r1`(realism): Does molten lava visibly cool into dark fractured crust skins while flowing downward? `r2`(realism): Does magma emit realistic orange illumination onto surrounding wet basalt and rising steam? `r3`(realism): Are ocean surf and steam billows dense, turbulent, and organic? `r4`(realism): Are color contrast and twilight atmosphere filmic without clipped flat patches? `r5`(preservation): Does the coastline cliff face hold coherent structure over 8 seconds?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R2_13` — Grandmother threading fine sewing needle by warm sunlit lace curtain
* **所属分层**：`v1_full` ｜ **子类**：`R2a_human_acting` ｜ **规格**：`8s @ 24fps` ｜ **耦合**：`none` ｜ **轮次**：`1` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`D` vs. 预期最差 `C` — Intimate fine-motor human expression.
* **断裂原因分析**：Pure-Code 难点：Subtle elderly skin pores, micro-squinting, and tactile needle threading break Pure Code. ｜ Pure-DiT 难点：Photoreal human micro-acting benchmark for Pure DiT.
* **Turn 1 指令**：Tender shallow-focus portrait beside a sunlit cottage window: an elderly woman in reading glasses squints gently in quiet concentration as her weathered fingers steady a silver sewing needle and guide a thin crimson cotton thread through its eye, soft dust motes floating through lace curtain glow.
  * *客观约束*：`c1`[vlm_checklist/vlm]: `{"items": ["expressive wrinkles and focused eye squinting", "coherent elderly hands holding tiny needle", "soft backlit window lace atmosphere"]}`
  * *原子 Rubric*：`r1`(realism): Do the woman's eyes, glasses reflection, and expression look genuinely human and natural? `r2`(realism): Do fingers maintain realistic skin texture and plausible five-finger geometry? `r3`(realism): Do needle and thin red thread align believably without erratic teleportation? `r4`(realism): Are backlit lace curtains and floating dust motes soft and cinematic? `r5`(preservation): Is identity consistent over 8 seconds?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R2_14` — Ballet dancer executing slow pirouette through swirling theatrical dry-ice fog
* **所属分层**：`v1_full` ｜ **子类**：`R2a_human_acting` ｜ **规格**：`8s @ 24fps` ｜ **耦合**：`none` ｜ **轮次**：`1` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`D` vs. 预期最差 `C` — Human choreography + coupled cloth & fog wakes.
* **断裂原因分析**：Pure-Code 难点：Coupled human spin + flowing multilayer silk + vortex stage fog overwhelm Pure Code. ｜ Pure-DiT 难点：Pure DiT showcase for athletic human grace + fluid cloth/vapor.
* **Turn 1 指令**：Dramatic dark theater stage illuminated by a crisp overhead cool-white spotlight beam: a ballerina in a flowing silk tulle dress spins gracefully en pointe, her arms sweeping smoothly through ankle-deep swirling dry-ice vapor that curls into luminous vortices behind her pleated skirt hem.
  * *客观约束*：`c1`[vlm_checklist/vlm]: `{"items": ["graceful continuous human pirouette balance", "translucent swirling silk tulle layers", "swirling dry-ice fog reacting to spin"]}`
  * *原子 Rubric*：`r1`(realism): Do the dancer's limbs, neck line, and pointe balance look anatomically convincing? `r2`(realism): Does layered tulle fabric flare and ripple organically during rotation? `r3`(realism): Does ankle-deep dry-ice vapor curl coherently in the wake of spinning movement? `r4`(realism): Is overhead spotlight volumetric falloff natural? `r5`(preservation): Zero limb duplication during 360-deg turns?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R2_15` — Watchmaker gently setting balance wheel with brass tweezers under loupe
* **所属分层**：`v1_full` ｜ **子类**：`R2a_human_acting` ｜ **规格**：`8s @ 24fps` ｜ **耦合**：`none` ｜ **轮次**：`1` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`D` vs. 预期最差 `C` — Paired in CP_12 against layered HUD callout macro R3a_10.
* **断裂原因分析**：Pure-Code 难点：Macro skin pores + precision tool contact + horology micro-reflections break Pure Code. ｜ Pure-DiT 难点：Pure DiT excels at shallow-DOF craft close-ups.
* **Turn 1 指令**：Extreme close-up under crisp daylight bench lamp: a Swiss horologist wearing an eye loupe uses fine pointed brass tweezers to delicately seat a tiny oscillating gold balance wheel inside a miniature open mechanical caliber, capturing steady breathing restraint, fingernail realism, and intricate jeweled bridge sheen.
  * *客观约束*：`c1`[vlm_checklist/vlm]: `{"items": ["realistic hand steadiness and tweezer grip", "eyepiece loupe worn naturally", "authentic brushed steel and ruby jewel reflections"]}`
  * *原子 Rubric*：`r1`(realism): Do hand skin folds, fingernails, and brass tweezer contact look photorealistic? `r2`(realism): Is watchmaker facial profile and loupe geometry natural? `r3`(realism): Do metallic gears, screws, and jewel bearings sparkle naturally under bench light? `r4`(preservation): Is motion slow, controlled, and free of melting metal parts? `r5`(realism): Shallow macro depth of field renders smoothly?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R2_16` — Street violinist playing passionately on wet cobblestones at twilight
* **所属分层**：`v1_full` ｜ **子类**：`R2a_human_acting` ｜ **规格**：`8s @ 24fps` ｜ **耦合**：`none` ｜ **轮次**：`1` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`D` vs. 预期最差 `C` — Outdoor twilight human musical performance.
* **断裂原因分析**：Pure-Code 难点：Expressive street performance + wool coat + wet evening ambiance break Pure Code. ｜ Pure-DiT 难点：Pure DiT native domain.
* **Turn 1 指令**：Handheld medium shot on a misty European cobblestone square at dusk: a street violinist in a wool overcoat draws a horsehair bow briskly across strings, leaning expressively into warm shopfront amber glow while distant pedestrians stroll softly out of focus behind flickering café lanterns.
  * *客观约束*：`c1`[vlm_checklist/vlm]: `{"items": ["coordinated bowing arm and left-hand fingering", "expressive facial emotion matching tempo", "authentic warm shopfront twilight bokeh"]}`
  * *原子 Rubric*：`r1`(realism): Do bowing right arm and left fingerboard hand synchronize naturally without merging with strings? `r2`(realism): Do wool overcoat folds, scarf motion, and facial passion feel authentic? `r3`(realism): Are twilight amber lantern reflections on damp cobblestones photorealistic? `r4`(realism): Do background passersby move naturally out of focus? `r5`(preservation): Violin scroll and chinrest stay consistent?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R2_17` — Humpback whale breaching cleanly through glassy morning fjord water
* **所属分层**：`v1_full` ｜ **子类**：`R2b_organic_fluid_nature` ｜ **规格**：`8s @ 24fps` ｜ **耦合**：`none` ｜ **轮次**：`1` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`D` vs. 预期最差 `C` — Large-scale marine wildlife breach dynamics.
* **断裂原因分析**：Pure-Code 难点：Organic barnacle skin + massive water sheet peeling + fjord mist strain Pure Code. ｜ Pure-DiT 难点：Photoreal wildlife + fluid splash strength for Pure DiT.
* **Turn 1 指令**：Wide coastal film shot across an emerald mist-shrouded fjord at dawn: a massive barnacle-crusted humpback whale rockets vertically out of dark mirror-calm water, twisting its white-edged pectoral fins mid-air before crashing back in an explosive glistening curtain of white spray and concentric ripples.
  * *客观约束*：`c1`[vlm_checklist/vlm]: `{"items": ["massive barnacled whale skin texture", "coherent mid-air twist and heavy splash impact", "mountain fjord reflection and mist"]}`
  * *原子 Rubric*：`r1`(realism): Do the whale's proportions, baleen pleats, and pectoral fins look biologically convincing? `r2`(realism): Does water peel off skin in realistic sheets and glistening droplets during breach? `r3`(realism): Are explosive splash curtains and expanding circular surface waves natural? `r4`(realism): Are morning fjord pines and mist reflections coherent? `r5`(realism): Motion feels massive and heavy rather than weightless?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R2_18` — Starling murmuration ribbons undulating over twilight reed marsh
* **所属分层**：`v1_full` ｜ **子类**：`R2b_organic_fluid_nature` ｜ **规格**：`8s @ 24fps` ｜ **耦合**：`none` ｜ **轮次**：`1` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`D` vs. 预期最差 `C` — Swarm murmuration + natural atmospheric lighting.
* **断裂原因分析**：Pure-Code 难点：Emergent thousands-agent feathered flight + dusk atmospheric scattering break Pure Code. ｜ Pure-DiT 难点：Organic collective motion showcase for Pure DiT.
* **Turn 1 指令**：Wide tripod shot looking across silhouette wetland reeds beneath a violet-amber dusk sky: thousands of tiny dark starlings swirl together as a single fluid ribbon-like murmuration cloud, splitting, twisting, and rippling cleanly across glowing sunset clouds without flickering into static noise.
  * *客观约束*：`c1`[vlm_checklist/vlm]: `{"items": ["coherent fluid density waves of swirling birds", "natural violet-gold dusk sky gradient", "foreground reeds swaying gently in breeze"]}`
  * *原子 Rubric*：`r1`(realism): Does the bird flock undulate smoothly like cohesive organic smoke ribbons rather than static confetti? `r2`(realism): Are twilight sky colors and water marsh reflections filmic and rich? `r3`(realism): Do foreground dark reeds sway gently in natural wind phase? `r4`(realism): Are bird silhouettes sharp enough to read as a living flock? `r5`(preservation): Is temporal evolution coherent across 8 seconds?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R2_19` — Slow-motion crimson honey ribbon folding over warm buttered sourdough slice
* **所属分层**：`v1_full` ｜ **子类**：`R2b_organic_fluid_nature` ｜ **规格**：`8s @ 24fps` ｜ **耦合**：`none` ｜ **轮次**：`1` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`D` vs. 预期最差 `C` — Visco-elastic fluid rope coiling + subsurface gastronomy.
* **断裂原因分析**：Pure-Code 难点：Non-Newtonian viscous coiling + subsurface honey bubbles + porous bread crust break Pure Code. ｜ Pure-DiT 难点：Tactile food macro showcase for Pure DiT.
* **Turn 1 指令**：Extreme macro culinary lighting shot: golden viscous wildflower honey pours lazily off a wooden dipper, coiling into glossy self-folding ribbons atop coarse open crumb of toasted sourdough bread, trapping tiny glowing air bubbles inside translucent amber droplets.
  * *客观约束*：`c1`[vlm_checklist/vlm]: `{"items": ["characteristic viscous honey coiling folds", "translucent amber honey depth and micro-bubbles", "crusty porous sourdough crumb texture"]}`
  * *原子 Rubric*：`r1`(realism): Does viscous honey coil naturally upon touching the bread instead of splashing like water? `r2`(realism): Do warm backlight and subsurface amber transmission illuminate internal bubbles? `r3`(realism): Are sourdough crust blisters and porous crumb alveoli tactile and crisp? `r4`(preservation): Is the wooden honey dipper steady? `r5`(realism): Are specular highlights rich and glossy?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R2_20` — Monsoon rain sweeping over vibrant emerald rice terraces with bamboo leaves
* **所属分层**：`v1_full` ｜ **子类**：`R2b_organic_fluid_nature` ｜ **规格**：`8s @ 24fps` ｜ **耦合**：`none` ｜ **轮次**：`1` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`D` vs. 预期最差 `C` — Multi-scale meteorological water-foliage dynamics.
* **断裂原因分析**：Pure-Code 难点：Multi-scale rain ripples + swaying wet foliage + mountain monsoon haze overwhelm Pure Code. ｜ Pure-DiT 难点：Pure DiT environmental strength.
* **Turn 1 指令**：Slow tracking shot along mist-covered terraced mountain paddies as silver tropical rain sheets sweep diagonally across mirror-like flooded rice steps, pockmarking water with overlapping ripple rings while broad emerald banana leaves bob under heavy falling raindrops.
  * *客观约束*：`c1`[vlm_checklist/vlm]: `{"items": ["dense overlapping raindrop ripple rings on terraces", "sweeping diagonal rain haze across valley", "natural leaf bounce under rain impacts"]}`
  * *原子 Rubric*：`r1`(realism): Do concentric ripples multiply organically across water-filled rice paddies? `r2`(realism): Do foreground bamboo and banana leaves flex realistically from drop hits? `r3`(realism): Does misty valley depth recede cleanly in atmospheric layers? `r4`(realism): Are diagonal rain streaks natural and motion-blurred? `r5`(preservation): Terrace mud walls remain geometrically stable?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R2_21` — Iridescent soap bubble drifting through golden forest sunbeams before popping
* **所属分层**：`v1_full` ｜ **子类**：`R2c_cinematic_vfx` ｜ **规格**：`8s @ 24fps` ｜ **耦合**：`none` ｜ **轮次**：`1` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`D` vs. 预期最差 `C` — Swirling thin-film optics + soft rupture.
* **断裂原因分析**：Pure-Code 难点：Thin-film optical interference turbulence + soft burst dynamics are costly in Pure Code. ｜ Pure-DiT 难点：Optical micro-VFX strength for Pure DiT.
* **Turn 1 指令**：Ultra-crisp 4K macro tracking close-up inside a quiet pine glade: a fist-sized iridescent soap bubble drifts lazily through dappled golden sunbeams, displaying swirling rainbow thin-film interference currents across its curved surface before softly snapping into tiny sunlit mist droplets at 7 seconds.
  * *客观约束*：`c1`[vlm_checklist/vlm]: `{"items": ["swirling thin-film rainbow interference patterns", "deformed forest reflections on spherical membrane", "gentle mist burst dispersion"]}`
  * *原子 Rubric*：`r1`(realism): Do swirling magenta-cyan-gold thin-film bands evolve fluidly across the bubble skin? `r2`(realism): Does the curved sphere accurately wrap inverted forest light reflections? `r3`(realism): Are soft bokeh pine needles and golden light rays cinematic? `r4`(realism): Does the late pop release fine droplets naturally without jarring jump-cut? `r5`(realism): Bubble trajectory floats smoothly in gentle air?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R2_22` — Glowing bioluminescent jellyfish pulsing gracefully through abyssal blue currents
* **所属分层**：`v1_full` ｜ **子类**：`R2c_cinematic_vfx` ｜ **规格**：`8s @ 24fps` ｜ **耦合**：`none` ｜ **轮次**：`1` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`D` vs. 预期最差 `C` — Translucent bioluminescent marine motion.
* **断裂原因分析**：Pure-Code 难点：Soft subsurface bioluminescent membranes + flowing gossamer filaments challenge Pure Code. ｜ Pure-DiT 难点：Pure DiT aesthetic sweet spot.
* **Turn 1 指令**：Deep ocean macro shot against velvety midnight-blue water: three translucent moon jellyfish pulse rhythmically upward, glowing with soft neon-cyan and violet bioluminescence along delicate scalloped bells as trailing gossamer oral arms drift lazily in glowing plankton currents.
  * *客观约束*：`c1`[vlm_checklist/vlm]: `{"items": ["smooth rhythmic bell contraction cycles", "translucent glowing internal canals", "graceful trailing translucent tentacles"]}`
  * *原子 Rubric*：`r1`(realism): Do all jellyfish bells contract and relax smoothly in rhythmic propulsion? `r2`(realism): Does bioluminescent glow illuminate semi-transparent bell tissues realistically? `r3`(realism): Do gossamer tentacles trail fluidly behind bell motion without breaking apart? `r4`(realism): Are tiny illuminated plankton motes scattered realistically in depth? `r5`(realism): Is abyssal underwater lighting rich and noise-free?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R2_23` — Steam locomotive charging across snowy stone viaduct under dawn frost glow
* **所属分层**：`v1_full` ｜ **子类**：`R2c_cinematic_vfx` ｜ **规格**：`8s @ 24fps` ｜ **耦合**：`none` ｜ **轮次**：`1` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`D` vs. 预期最差 `C` — Epic volumetric dawn steam + iron locomotive.
* **断裂原因分析**：Pure-Code 难点：Period steam engine weathering + giant volumetric sunrise smoke clouds overwhelm Pure Code. ｜ Pure-DiT 难点：Cinematic filmic scale for Pure DiT.
* **Turn 1 指令**：Sweeping low-angle telephoto film shot beside an icy alpine stone arch bridge at frosty rose dawn: a weathered black iron steam locomotive thunders across the viaduct, blasting dense billowing white steam plumes backlit pink by sunrise while golden sparks scatter cleanly beneath piston rods.
  * *客观约束*：`c1`[vlm_checklist/vlm]: `{"items": ["weathered iron locomotive and rhythmic drive pistons", "dense sunrise-tinted billowing steam plumes", "snow-covered alpine stone arches"]}`
  * *原子 Rubric*：`r1`(realism): Do heavy black iron carriages and coupled drive wheels look weathered and solid? `r2`(realism): Do dense smoke and steam clouds billow backward organically tinted rose-gold by dawn? `r3`(realism): Are frost crystals on spruce trees and stone archways photorealistic? `r4`(realism): Do headlight glare and piston exhaust haze harmonize cleanly? `r5`(preservation): Viaduct stone arches remain rock-steady?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R2_24` — Glassblower rotating molten orange glass gather inside fiery glory-hole furnace
* **所属分层**：`v1_full` ｜ **子类**：`R2c_cinematic_vfx` ｜ **规格**：`8s @ 24fps` ｜ **耦合**：`none` ｜ **轮次**：`1` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`D` vs. 预期最差 `C` — Blackbody radiative glow + molten glass viscosity.
* **断裂原因分析**：Pure-Code 难点：Blackbody incandescent emission + viscoelastic sagging + air refraction shimmer break Pure Code. ｜ Pure-DiT 难点：High-temperature optical VFX strength for Pure DiT.
* **Turn 1 指令**：Rich dark workshop shot looking into a glowing ceramic glass furnace: a master glassblower steadily spins a steel blowpipe holding a radiant taffy-like orb of white-hot molten glass, pulling glowing amber tendrils while heat shimmer warps the air above fiery kiln bricks.
  * *客观约束*：`c1`[vlm_checklist/vlm]: `{"items": ["incandescent molten glass sagging smoothly on spin", "convincing optical heat shimmer distortion", "warm orange reflections on tools and apron"]}`
  * *原子 Rubric*：`r1`(realism): Does incandescent molten glass shift smoothly from blinding white-yellow to glowing amber? `r2`(realism): Does rotating steel blowpipe support sagging viscoelastic glass naturally? `r3`(realism): Are furnace brick cracks and thermal air shimmer believable? `r4`(realism): Do warm orange reflections wash coherently across gloved hands and steel marver? `r5`(preservation): Blowpipe remains rigid and straight?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

### 4.3 R3a 子类：弱耦合时空分层 · ≈ W3（18 题，`R3a_01`–`R3a_18`）

#### `R3a_01` — Photoreal espresso extraction with live synced PID telemetry HUD
* **所属分层**：`v1 (Core) + v1_full` ｜ **子类**：`R3a_weak_layer` ｜ **规格**：`8s @ 24fps` ｜ **耦合**：`weak` ｜ **轮次**：`1` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`H1` vs. 预期最差 `C, D` — Weak-coupling W3 showcase: photoreal macro fluid + exact sequential telemetry HUD.
* **断裂原因分析**：Pure-Code 难点：Pure Code cannot synthesize photoreal espresso crema and brass portafilter reflections. ｜ Pure-DiT 难点：Pure DiT garbles decimal readouts ('93.5 C', '9.0 bar') and fails sequential 1-second timer counting.
* **Turn 1 指令**：Macro photorealistic shot of rich tiger-striped espresso pouring from a naked portafilter into a warmed glass cup as thick golden crema swirls upward. Cleanly overlaid in the top-right corner is a crisp minimalist translucent HUD displaying exact live extraction telemetry: 'TEMP: 93.5 C', 'PRESS: 9.0 bar', and a timer ticking smoothly second-by-second from '00:00' to '00:08'.
  * *客观约束*：`c1`[text/ocr]: `{"strings": ["TEMP: 93.5 C", "PRESS: 9.0 bar", "00:00", "00:04", "00:08"], "exact": true}`；`c2`[order/ocr]: `{"events": ["00:00", "00:02", "00:04", "00:06", "00:08"]}`；`c3`[vlm_checklist/vlm]: `{"items": ["photoreal espresso crema flow", "crisp HUD without distorting liquid", "exact telemetry digits"]}`
  * *原子 Rubric*：`r1`(realism): Are the espresso stream, tiger striping, and swirling crema photorealistic? `r2`(controllability): Do 'TEMP: 93.5 C' and 'PRESS: 9.0 bar' stay razor-sharp without character drift? `r3`(controllability): Does the timer count sequentially every second from 00:00 to 00:08? `r4`(seam): Is the HUD cleanly layered with subtle backdrop blur and zero edge ringing? `r5`(preservation): Does the pouring coffee motion stay unaffected by HUD updates?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R3a_02` — Alpine FPV ridge fly-through with synchronized crisp flight HUD
* **所属分层**：`v1 (Core) + v1_full` ｜ **子类**：`R3a_weak_layer` ｜ **规格**：`8s @ 24fps` ｜ **耦合**：`weak` ｜ **轮次**：`1` ｜ **绑定资产**：`A_svg_hud_reticle`
* **预期最佳路线**：`H1` vs. 预期最差 `C, D` — Aerial realism + crisp moving compass tape requires layered synthesis.
* **断裂原因分析**：Pure-Code 难点：Pure Code struggles to produce photorealistic snowy alpine forests and volumetric haze. ｜ Pure-DiT 难点：Pure DiT warps cockpit HUD lines during banking and hallucinates unreadable altitude/heading numbers.
* **Turn 1 指令**：Sweeping photorealistic aerial FPV drone flight skimming over sunlit snow-dusted alpine peaks and pine ridges, overlaid with a crisp cockpit HUD featuring a rotating top compass tape sweeping smoothly from '085' to '130', plus sharp numeric readouts 'ALT 1,420 m' and 'SPD 68 km/h'.
  * *客观约束*：`c1`[text/ocr]: `{"strings": ["ALT 1,420 m", "SPD 68 km/h", "085", "130"], "exact": true}`；`c2`[vlm_checklist/vlm]: `{"items": ["photoreal alpine ridge flyover", "crisp non-warping HUD lines", "compass heading shifts right"]}`
  * *原子 Rubric*：`r1`(realism): Do the alpine terrain, snow ridges, and pine shadows look photorealistic? `r2`(controllability): Are 'ALT 1,420 m' and 'SPD 68 km/h' completely legible across all frames? `r3`(controllability): Does the top compass tape translate smoothly from heading 085 toward 130? `r4`(controllability): Do HUD hairlines stay perfectly straight despite dramatic camera banking? `r5`(seam): Does the HUD integrate cleanly without obscuring horizon clarity?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R3a_03` — Photoreal robotic gripper pick-and-place with live synced torque waveform
* **所属分层**：`v1 (Core) + v1_full` ｜ **子类**：`R3a_weak_layer` ｜ **规格**：`8s @ 24fps` ｜ **耦合**：`weak` ｜ **轮次**：`1` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`H1, H4` vs. 预期最差 `C, D` — Synchronized physical event + live telemetry chart needs Code+DiT.
* **断裂原因分析**：Pure-Code 难点：Pure Code struggles with photoreal glass refraction and brushed metal lab lighting. ｜ Pure-DiT 难点：Pure DiT cannot draw a multi-channel synchronized waveform with exact '14.8 N*m' typography.
* **Turn 1 指令**：Inside a realistic robotics laboratory, a brushed-aluminum robotic arm smoothly descends, grips a glass reagent vial, and lifts it onto a rack. In the bottom-left corner, a sharp translucent scientific plot renders a live 3-channel joint-torque waveform peaking sharply at the grip moment with the exact callout 'PEAK TORQUE: 14.8 N*m'.
  * *客观约束*：`c1`[text/ocr]: `{"strings": ["PEAK TORQUE: 14.8 N*m"], "exact": true}`；`c2`[vlm_checklist/vlm]: `{"items": ["robotic arm grips glass vial cleanly", "3-channel live curve animates left-to-right", "torque spike aligns with grasp moment"]}`
  * *原子 Rubric*：`r1`(realism): Are the aluminum robotic arm, glass vial, and lab bench photorealistic? `r2`(physics): Does the gripper cleanly grasp and lift the glass vial without interpenetrating? `r3`(controllability): Does the 3-channel torque plot animate smoothly synchronized with the grasp event? `r4`(controllability): Is the callout 'PEAK TORQUE: 14.8 N*m' sharp and accurately spelled? `r5`(seam): Are plot axes and gridlines clean without background bleed-through?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R3a_04` — Dusk pedestrian scramble timelapse with anchored infographic callouts
* **所属分层**：`v1 (Core) + v1_full` ｜ **子类**：`R3a_weak_layer` ｜ **规格**：`8s @ 24fps` ｜ **耦合**：`weak` ｜ **轮次**：`1` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`H1` vs. 预期最差 `C, D` — Photoreal crowd timelapse + exact monotonic vector counter.
* **断裂原因分析**：Pure-Code 难点：Pure Code cannot render hundreds of photoreal walking pedestrians and twilight car reflections. ｜ Pure-DiT 难点：Pure DiT cannot render a monotonically ticking '0 -> 2,400' counter alongside crisp multi-word banners.
* **Turn 1 指令**：Elevated realistic timelapse view of a busy city scramble crosswalk at blue hour with glowing headlights and flowing crowds. Overlaid cleanly in the lower-left is a sharp modern broadcast banner reading 'SHIBUYA CROSSING' and 'FLOW: 2,400 / CYCLE', accompanied by a clean animated vector counter ticking smoothly from '0' up to '2,400'.
  * *客观约束*：`c1`[text/ocr]: `{"strings": ["SHIBUYA CROSSING", "FLOW: 2,400 / CYCLE", "2,400"], "exact": true}`；`c2`[vlm_checklist/vlm]: `{"items": ["dense realistic pedestrian crowd", "animated numeric counter rises monotonically", "crisp lower-third graphic"]}`
  * *原子 Rubric*：`r1`(realism): Do the twilight crosswalk, vehicle headlights, and crowd flow look photorealistic? `r2`(controllability): Are 'SHIBUYA CROSSING' and 'FLOW: 2,400 / CYCLE' crisp and accurately spelled? `r3`(controllability): Does the animated numeric counter rise smoothly from 0 up to 2,400? `r4`(controllability): Are typography edges free from motion blur or diffusion warping? `r5`(seam): Does the broadcast banner sit harmoniously over the dark street corner?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R3a_05` — Macro mechanical watch movement with crisp technical callout lines
* **所属分层**：`v1 (Core) + v1_full` ｜ **子类**：`R3a_weak_layer` ｜ **规格**：`8s @ 24fps` ｜ **耦合**：`weak` ｜ **轮次**：`1` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`H1, H3` vs. 预期最差 `C, D` — Macro horology realism + razor-sharp technical hairline callouts.
* **断裂原因分析**：Pure-Code 难点：Photoreal micro-machined brass reflections and ruby translucency are extreme for Pure Code. ｜ Pure-DiT 难点：Pure DiT garbles technical typography ('28,800 vph') and causes thin leader lines to shimmer.
* **Turn 1 指令**：Extreme macro photorealistic shot of an exposed Swiss mechanical watch caliber ticking under warm studio light: brass gears turn steadily, ruby jewels glint, and the balance wheel oscillates rapidly. Clean white hairline technical callouts with leader dots point cleanly to the components reading 'BALANCE WHEEL 28,800 vph' and 'SWISS ESCAPEMENT'.
  * *客观约束*：`c1`[text/ocr]: `{"strings": ["BALANCE WHEEL 28,800 vph", "SWISS ESCAPEMENT"], "exact": true}`；`c2`[vlm_checklist/vlm]: `{"items": ["macro metallic reflections and ruby jewels", "oscillating balance wheel", "crisp white leader lines pointing cleanly"]}`
  * *原子 Rubric*：`r1`(realism): Do brass gears, brushed bridges, and ruby bearings look photorealistic? `r2`(physics): Does the balance wheel visibly oscillate back and forth smoothly? `r3`(controllability): Are 'BALANCE WHEEL 28,800 vph' and 'SWISS ESCAPEMENT' spelled without errors? `r4`(controllability): Do the thin white leader lines stay straight and anchored without jittering? `r5`(seam): Do the technical labels avoid obscuring key moving gear teeth?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R3a_06` — Deep-sea ROV reef dive with live bathymetric sonar HUD overlay
* **所属分层**：`v1 (Core) + v1_full` ｜ **子类**：`R3a_weak_layer` ｜ **规格**：`8s @ 24fps` ｜ **耦合**：`weak` ｜ **轮次**：`1` ｜ **绑定资产**：`A_svg_hud_reticle`
* **预期最佳路线**：`H1` vs. 预期最差 `C, D` — Weak spatial layer: photoreal ROV reef dive + crisp vector HUD reticle.
* **断裂原因分析**：Pure-Code 难点：Photoreal underwater caustics, coral polyps, and particle beams are costly in Pure Code. ｜ Pure-DiT 难点：Pure DiT blurs HUD bracket geometry and garbles numeric decimals under turbid water motion.
* **Turn 1 指令**：Photorealistic underwater ROV spotlight footage gliding slowly over colorful bioluminescent coral heads and drifting plankton haze at depth, overlaid with a crisp green calibration reticle frame displaying synchronized live corner telemetry 'DEPTH 214.6 m', 'TEMP 4.2 C', and 'O2 98%' that stays razor-sharp throughout ROV motion.
  * *客观约束*：`c1`[text/ocr]: `{"strings": ["DEPTH 214.6 m", "TEMP 4.2 C", "O2 98%"], "exact": true}`；`c2`[vlm_checklist/vlm]: `{"items": ["spotlight beam cuts cleanly through underwater particles", "crisp green HUD brackets match corner layout", "HUD never warps with underwater distortion"]}`
  * *原子 Rubric*：`r1`(realism): Is coral, water turbidity, and volumetric spotlight scattering photorealistic? `r2`(controllability): Do all three HUD strings ('DEPTH 214.6 m', 'TEMP 4.2 C', 'O2 98%') read sharply? `r3`(controllability): Do HUD reticle brackets remain rigidly screen-locked without wobbling? `r4`(seam): Are floating plankton particles visible behind (not smudging over) the HUD text? `r5`(preservation): Is underwater motion smooth for 8 seconds?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R3a_07` — Overhead motorsport pit stop with synchronized four-corner timer bars
* **所属分层**：`v1 (Core) + v1_full` ｜ **子类**：`R3a_weak_layer` ｜ **规格**：`8s @ 24fps` ｜ **耦合**：`weak` ｜ **轮次**：`1` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`H1` vs. 预期最差 `C, D` — Four-human pit-crew realism + exact 4-corner stopwatch overlay.
* **断裂原因分析**：Pure-Code 难点：Four coordinated humans swapping motorsport tires under floodlights is huge engineering effort in Pure Code. ｜ Pure-DiT 难点：Pure DiT blurs four simultaneous decimal stopwatches.
* **Turn 1 指令**：Fixed overhead floodlit pit-lane camera view of a scarlet open-wheel race car pulling cleanly into its pit box as four mechanics swap tires simultaneously under pneumatic wheel-gun smoke. A sharp minimalist top telemetry bar tracks each wheel timer separately and locks final crisp times 'FL 1.84 s', 'FR 1.89 s', 'RL 1.92 s', and 'RR 1.95 s'.
  * *客观约束*：`c1`[text/ocr]: `{"strings": ["FL 1.84 s", "FR 1.89 s", "RL 1.92 s", "RR 1.95 s"], "exact": true}`；`c2`[count/program]: `{"what": "wheel_timers", "value": 4}`
  * *原子 Rubric*：`r1`(realism): Are mechanics' helmets, visors, gloves, and pneumatic hoses photorealistic in motion? `r2`(controllability): Do all four wheel telemetry labels ('FL 1.84 s', 'FR 1.89 s', 'RL 1.92 s', 'RR 1.95 s') lock legibly? `r3`(seam): Do the four telemetry bars visually match the completion sequence of the pit crew? `r4`(preservation): Is the race car chassis geometry crisp and stationary while paused in the box? `r5`(realism): Are overhead asphalt reflections and pit-gun vapor natural?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R3a_08` — Elevated rain-slicked city crosswalk crowd with live directional flow chart
* **所属分层**：`v1 (Core) + v1_full` ｜ **子类**：`R3a_weak_layer` ｜ **规格**：`8s @ 24fps` ｜ **耦合**：`weak` ｜ **轮次**：`1` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`H1` vs. 预期最差 `C, D` — Paired with R2_05 in CP_02: adding live exact directional bar overlay breaks Pure DiT.
* **断裂原因分析**：Pure-Code 难点：Hundreds of umbrella pedestrians + wet neon reflections are prohibitive in Pure Code. ｜ Pure-DiT 难点：Pure DiT scrambles small chart numbers over dense street detail.
* **Turn 1 指令**：Elevated 45-degree twilight street shot of hundreds of umbrella-carrying pedestrians crossing a neon-lit rain-slicked scramble intersection. Overlaid cleanly in the upper-right glass card is a crisp two-bar chart updating cleanly to 'NORTH 142' and 'EAST 98' with legible vector axis ticks and zero smear from passing reflections.
  * *客观约束*：`c1`[text/ocr]: `{"strings": ["NORTH 142", "EAST 98"], "exact": true}`；`c2`[vlm_checklist/vlm]: `{"items": ["wet asphalt neon reflections", "natural walking umbrellas", "two proportional vector bars"]}`
  * *原子 Rubric*：`r1`(realism): Do neon signs reflect organically off rain-slicked asphalt around umbrellas? `r2`(controllability): Do the overlay bars accurately read 'NORTH 142' and 'EAST 98' with 142 taller than 98? `r3`(seam): Does the upper-right frosted panel blend cleanly without flickering typography? `r4`(realism): Do pedestrians move naturally along crosswalk stripes? `r5`(controllability): Are chart digits crisp across every frame?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R3a_09` — Latte art pour macro with crisp geometric brand badge and brew specs
* **所属分层**：`v1 (Core) + v1_full` ｜ **子类**：`R3a_weak_layer` ｜ **规格**：`5s @ 24fps` ｜ **耦合**：`weak` ｜ **轮次**：`1` ｜ **绑定资产**：`A_svg_brand_emblem`
* **预期最佳路线**：`H1` vs. 预期最差 `C, D` — Paired with R1_05/R1_09 in CP_01: adding organic latte fluid seam breaks Pure Code.
* **断裂原因分析**：Pure-Code 难点：Steamed milk pouring into crema is complex CFD + subsurface shading for Pure Code. ｜ Pure-DiT 难点：Pure DiT distorts fine hexagonal logo geometry and decimal text.
* **Turn 1 指令**：Photorealistic 45-degree café macro shot of steamed milk pouring smoothly from a copper pitcher into rich espresso crema to form a rosetta leaf. Simultaneously display the crisp reference hexagonal emblem in the lower-left glass badge next to sharp text 'AETHER LABS | 93.5 C | 9.0 BAR' without any steam warping the vector letters.
  * *客观约束*：`c1`[text/ocr]: `{"strings": ["AETHER LABS", "93.5 C", "9.0 BAR"], "exact": true}`；`c2`[vlm_checklist/vlm]: `{"items": ["realistic espresso crema swirl", "crisp hexagonal vector badge matching SVG", "badge typography razor-sharp"]}`
  * *原子 Rubric*：`r1`(realism): Does steamed milk fluidly paint a natural rosetta pattern inside golden crema? `r2`(controllability): Does the corner badge match the reference hexagonal emblem and orbital ring cleanly? `r3`(controllability): Are 'AETHER LABS', '93.5 C', and '9.0 BAR' sharp and free of fluid distortion? `r4`(seam): Does the glass badge harmonize visually with warm cafe lighting? `r5`(preservation): Are pitcher and ceramic cup surfaces steady?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R3a_10` — Macro mechanical watch escapement paired with synchronized crisp beat-rate HUD
* **所属分层**：`v1_full` ｜ **子类**：`R3a_weak_layer` ｜ **规格**：`8s @ 24fps` ｜ **耦合**：`weak` ｜ **轮次**：`1` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`H1` vs. 预期最差 `C, D` — Paired in CP_12 against pure-acting watchmaker R2_15.
* **断裂原因分析**：Pure-Code 难点：Macro brushed-gold horology + ruby speculars cost huge modeling work in Pure Code. ｜ Pure-DiT 难点：Pure DiT smears callout lines and corrupts decimal horology numbers.
* **Turn 1 指令**：Photorealistic macro close-up of an open gold and blued-steel mechanical watch movement ticking rapidly under crisp studio lighting, overlaid with crisp screen-locked vector callout boxes pointing cleanly at the balance wheel and jewel bearing reading '28,800 VPH', 'AMP 295 deg', and '+0.4 s/day'.
  * *客观约束*：`c1`[text/ocr]: `{"strings": ["28,800 VPH", "AMP 295 deg", "+0.4 s/day"], "exact": true}`；`c2`[vlm_checklist/vlm]: `{"items": ["macro metallic reflections on balance wheel", "crisp vector callout lines without blur", "zero text shimmer during oscillation"]}`
  * *原子 Rubric*：`r1`(realism): Are blued screws, ruby jewels, and rapid balance wheel oscillations photorealistic? `r2`(controllability): Are all three callout values ('28,800 VPH', 'AMP 295 deg', '+0.4 s/day') razor-sharp? `r3`(seam): Do thin vector leader lines stay steady and crisp over bright metal glints? `r4`(controllability): Does foreground text stay free of gear motion smear? `r5`(realism): Is macro lighting clean and balanced?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R3a_11` — Photoreal wind-tunnel car aerodynamics smoke test with live drag coefficient overlay
* **所属分层**：`v1_full` ｜ **子类**：`R3a_weak_layer` ｜ **规格**：`8s @ 24fps` ｜ **耦合**：`weak` ｜ **轮次**：`1` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`H1` vs. 预期最差 `C, D` — Wind-tunnel CFD aesthetics + exact vector telemetry.
* **断裂原因分析**：Pure-Code 难点：Laminar-to-turbulent wake streamlines over a curved chassis break lightweight Pure Code. ｜ Pure-DiT 难点：Pure DiT scrambles 'Cd = 0.274' and dense numeric units.
* **Turn 1 指令**：Dark wind-tunnel studio footage showing sleek white laminar smoke filaments curving tightly over the glossy crimson hood and roofline of a carbon-fiber sports car inside crisp overhead spotlights, overlaid with an anchored glass corner card showing live telemetry 'WIND 120 km/h', 'Cd = 0.274', and 'DOWNFORCE 1,850 N'.
  * *客观约束*：`c1`[text/ocr]: `{"strings": ["WIND 120 km/h", "Cd = 0.274", "DOWNFORCE 1,850 N"], "exact": true}`；`c2`[vlm_checklist/vlm]: `{"items": ["coherent curving white aerodynamic smoke streamlines", "glossy sports car paint reflections", "crisp screen-locked drag panel"]}`
  * *原子 Rubric*：`r1`(realism): Do smooth white laminar smoke ribbons hug the car silhouette and swirl cleanly off the rear spoiler? `r2`(controllability): Are 'WIND 120 km/h', 'Cd = 0.274', and 'DOWNFORCE 1,850 N' sharp and readable? `r3`(realism): Are sports car reflections and dark tunnel spots photorealistic? `r4`(seam): Does the corner glass telemetry card integrate seamlessly without flickering? `r5`(preservation): Car body geometry stays rock-steady?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R3a_12` — Photoreal surgical microscope blood-flow capillary view with live velocity overlay
* **所属分层**：`v1_full` ｜ **子类**：`R3a_weak_layer` ｜ **规格**：`8s @ 24fps` ｜ **耦合**：`weak` ｜ **轮次**：`1` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`H1` vs. 预期最差 `C, D` — Microscopy realism + crisp clinical telemetry overlay.
* **断裂原因分析**：Pure-Code 难点：Deformable organic blood cell squeezing + biological tissue scatter challenge Pure Code. ｜ Pure-DiT 难点：Pure DiT cannot keep scientific decimal HUD labels accurate.
* **Turn 1 指令**：Brightfield optical microscope footage showing translucent red blood cells pulsing and squeezing naturally through branching capillaries inside living tissue, overlaid with a crisp medical diagnostic sidebar tracking crisp numbers 'FLOW 1.42 mm/s', 'RBC COUNT: 48', and 'RBC_OX: 97%'.
  * *客观约束*：`c1`[text/ocr]: `{"strings": ["FLOW 1.42 mm/s", "RBC COUNT: 48", "RBC_OX: 97%"], "exact": true}`；`c2`[vlm_checklist/vlm]: `{"items": ["organic flexing red blood discs in capillaries", "clean brightfield optical bokeh", "crisp medical diagnostic card"]}`
  * *原子 Rubric*：`r1`(realism): Do red blood cells deform organically through narrow capillary forks? `r2`(controllability): Are 'FLOW 1.42 mm/s', 'RBC COUNT: 48', and 'RBC_OX: 97%' razor-sharp? `r3`(seam): Does the diagnostic sidebar harmonize cleanly with brightfield background? `r4`(realism): Are optical depth variations realistic? `r5`(controllability): Zero OCR distortion over pulsating flow?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R3a_13` — Glacier crevasse aerial drone survey with synchronized altimeter HUD reticle
* **所属分层**：`v1_full` ｜ **子类**：`R3a_weak_layer` ｜ **规格**：`8s @ 24fps` ｜ **耦合**：`weak` ｜ **轮次**：`1` ｜ **绑定资产**：`A_svg_hud_reticle`
* **预期最佳路线**：`H1` vs. 预期最差 `C, D` — Bright-snow contrast test for layered vector reticle over photoreal ice.
* **断裂原因分析**：Pure-Code 难点：Detailed glacial ice fracture + atmospheric depth are heavy in Pure Code. ｜ Pure-DiT 难点：Pure DiT washes out bright green reticle digits against glaring white snow.
* **Turn 1 指令**：Photorealistic aerial camera sweeping over deep azure ice crevasses and sunlit glacier seracs, overlaid with the crisp green aerospace reticle showing sharp telemetry 'ALT 142.8 m', 'SPD 12.4 m/s', 'TEMP 93.5 C', and centered pitch ladder lines remaining strictly screen-locked against intense white snow glare.
  * *客观约束*：`c1`[text/ocr]: `{"strings": ["ALT 142.8 m", "SPD 12.4 m/s", "TEMP 93.5 C"], "exact": true}`；`c2`[vlm_checklist/vlm]: `{"items": ["crisp translucent blue glacier ice walls", "green reticle matches reference layout", "HUD legible even over bright snowfields"]}`
  * *原子 Rubric*：`r1`(realism): Do glacier crevasses, sunlit snow textures, and deep blue ice shadows look photorealistic? `r2`(controllability): Do 'ALT 142.8 m', 'SPD 12.4 m/s', and 'TEMP 93.5 C' read sharply over white snow? `r3`(controllability): Do center crosshairs and pitch ladder lines stay straight and screen-locked? `r4`(seam): Does HUD contrast hold cleanly without disappearing against glare? `r5`(preservation): Camera glide over terrain is smooth?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R3a_14` — Concert violinist bow-pressure live sensor waveform over stage performance
* **所属分层**：`v1_full` ｜ **子类**：`R3a_weak_layer` ｜ **规格**：`8s @ 24fps` ｜ **耦合**：`weak` ｜ **轮次**：`1` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`H1` vs. 预期最差 `C, D` — Musical performance + synchronized waveform overlay.
* **断裂原因分析**：Pure-Code 难点：Expressive concert performance breaks Pure Code. ｜ Pure-DiT 难点：Pure DiT cannot maintain crisp synced sensor waveform axes and decimals.
* **Turn 1 指令**：Warm concert hall medium shot of a violinist performing rapid spiccato strokes under golden spotlights, overlaid at the bottom with a translucent obsidian bar plotting a sharp live synchronized dual-channel trace labeled 'BOW FORCE: 1.85 N' and 'TEMPO: 132 BPM' with crisp grid ticks.
  * *客观约束*：`c1`[text/ocr]: `{"strings": ["BOW FORCE: 1.85 N", "TEMPO: 132 BPM"], "exact": true}`；`c2`[vlm_checklist/vlm]: `{"items": ["realistic hand bow grip and concert violin", "clean live waveform peaks synced with strokes", "unblurred bottom HUD digits"]}`
  * *原子 Rubric*：`r1`(realism): Are human hands, violin varnish, and warm stage spotlight reflections realistic? `r2`(controllability): Do 'BOW FORCE: 1.85 N' and 'TEMPO: 132 BPM' stay completely crisp? `r3`(seam): Does the bottom waveform peak rhythmically in sync with bow strokes? `r4`(controllability): Is there zero text shimmer across the lower third? `r5`(preservation): Violinist identity stays steady?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R3a_15` — Lithium battery thermal runaway chamber footage with live 4-thermocouple readout
* **所属分层**：`v1_full` ｜ **子类**：`R3a_weak_layer` ｜ **规格**：`8s @ 24fps` ｜ **耦合**：`weak` ｜ **轮次**：`1` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`H1` vs. 预期最差 `C, D` — Hazardous chamber fluid/smoke + crisp multi-channel telemetry.
* **断裂原因分析**：Pure-Code 难点：Turbulent multi-phase thermal sparks and thick smoke overwhelm Pure Code. ｜ Pure-DiT 难点：Pure DiT smears corner thermocouple digits as smoke fills frame.
* **Turn 1 指令**：Armored lab test chamber camera capturing a metallic battery cell venting dense grey-white thermal runaway sparks and curling smoke plumes beneath harsh fluorescent light. Top-left crisp diagnostic grid tracks four sharp channel boxes: 'TC1: 184 C', 'TC2: 246 C', 'TC3: 312 C', and 'VENTING'.
  * *客观约束*：`c1`[text/ocr]: `{"strings": ["TC1: 184 C", "TC2: 246 C", "TC3: 312 C", "VENTING"], "exact": true}`；`c2`[vlm_checklist/vlm]: `{"items": ["dense turbulent venting smoke and orange sparks", "4 crisp unsmudged corner readout pills", "chamber reflections natural"]}`
  * *原子 Rubric*：`r1`(realism): Do thick smoke plumes and incandescent sparks vent naturally from the battery cell? `r2`(controllability): Do 'TC1: 184 C', 'TC2: 246 C', 'TC3: 312 C', and 'VENTING' read cleanly? `r3`(seam): Does drifting smoke never obscure or corrupt the overlaid diagnostic text? `r4`(preservation): Are industrial chamber walls and clamped test leads steady? `r5`(controllability): Zero flicker in diagnostic boxes?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R3a_16` — Botanical greenhouse timelapse + rotating vector emblem & humidity chart
* **所属分层**：`v1_full` ｜ **子类**：`R3a_weak_layer` ｜ **规格**：`8s @ 24fps` ｜ **耦合**：`weak` ｜ **轮次**：`1` ｜ **绑定资产**：`A_svg_brand_emblem`
* **预期最佳路线**：`H1` vs. 预期最差 `C, D` — Botanical photorealism + crisp vector brand/telemetry badge.
* **断裂原因分析**：Pure-Code 难点：Organic unfurling botanical micro-hairs + sunlit mist break Pure Code. ｜ Pure-DiT 难点：Pure DiT deforms hexagon emblem vertices and garbles micro-digits.
* **Turn 1 指令**：Warm glasshouse morning shot where dew-covered fern fronds gently unfurl beneath sunlit mist shafts, paired cleanly with the geometric vector brand badge in the bottom-right corner and a crisp micro-bar panel reading 'AETHER LABS | LIGHT 640 LUX | RH 82%'.
  * *客观约束*：`c1`[text/ocr]: `{"strings": ["AETHER LABS", "LIGHT 640 LUX", "RH 82%"], "exact": true}`；`c2`[vlm_checklist/vlm]: `{"items": ["organic unfolding fern coils", "hexagonal emblem matches SVG geometry", "mist lighting blends behind UI panel"]}`
  * *原子 Rubric*：`r1`(realism): Do delicate fern fronds and sunlit water droplets look organic and photorealistic? `r2`(controllability): Does the corner hexagonal orbital emblem remain sharp and undistorted? `r3`(controllability): Are 'AETHER LABS', 'LIGHT 640 LUX', and 'RH 82%' crisp and free of typos? `r4`(seam): Does the translucent badge complement greenhouse sunlight naturally? `r5`(controllability): Zero flicker in typography?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R3a_17` — Olympic sprint start blocks slow-motion shot with crisp split-time biomechanics HUD
* **所属分层**：`v1_full` ｜ **子类**：`R3a_weak_layer` ｜ **规格**：`8s @ 24fps` ｜ **耦合**：`weak` ｜ **轮次**：`1` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`H1` vs. 预期最差 `C, D` — Multi-athlete biomechanics + crisp tracked timing callouts.
* **断裂原因分析**：Pure-Code 难点：Photoreal multi-athlete explosive sprinting breaks Pure Code. ｜ Pure-DiT 难点：Pure DiT scrambles multiple floating decimal split tags.
* **Turn 1 指令**：Trackside 120fps slow-motion shot of three sprinters exploding off starting blocks across wet red rubber track lanes under stadium floodlights, with clean lane-tracking vector tags floating smoothly above lane 2 and lane 4 reading 'LANE 2: 0.138 s RT | 10.4 m/s' and 'LANE 4: 0.152 s RT | 10.1 m/s'.
  * *客观约束*：`c1`[text/ocr]: `{"strings": ["LANE 2: 0.138 s RT", "10.4 m/s", "LANE 4: 0.152 s RT"], "exact": true}`；`c2`[count/program]: `{"what": "sprinters", "value": 3}`
  * *原子 Rubric*：`r1`(realism): Do three sprinters drive forward athletically with natural limb count and muscle tension? `r2`(controllability): Do lane tags track smoothly beside runners while keeping decimal numbers crisp? `r3`(realism): Are water droplets kicked off track rubber and floodlight flares realistic? `r4`(seam): Are tag leader pointers attached cleanly without blocking athletes' faces? `r5`(controllability): Runner count remains strictly 3?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R3a_18` — Wildfire retardant drop helicopter pass with clean geospatial thermal bar overlay
* **所属分层**：`v1_full` ｜ **子类**：`R3a_weak_layer` ｜ **规格**：`8s @ 24fps` ｜ **耦合**：`weak` ｜ **轮次**：`1` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`H1` vs. 预期最差 `C, D` — Wildfire aerial disaster footage + crisp geospatial HUD.
* **断裂原因分析**：Pure-Code 难点：Wildfire smoke turbulence + aerial pine forest + rotor downwash break Pure Code. ｜ Pure-DiT 难点：Pure DiT smears vector thermal scale ticks and crisp alphanumeric sector IDs.
* **Turn 1 指令**：News-chopper aerial shot of a heavy firefighting helicopter releasing a sweeping crimson retardant line above smoking pine ridges at dusk, overlaid at bottom-left with a clean vector thermal intensity scale bar ('200 C' .. '850 C') and sharp coordinates 'SECTOR B-09 | WIND NW 18 kt'.
  * *客观约束*：`c1`[text/ocr]: `{"strings": ["SECTOR B-09", "WIND NW 18 kt", "850 C"], "exact": true}`；`c2`[vlm_checklist/vlm]: `{"items": ["spinning helicopter rotors", "dispersing crimson slurry plume and smoke", "crisp vector gradient bar"]}`
  * *原子 Rubric*：`r1`(realism): Do helicopter rotor blur, pine smoke plumes, and falling slurry plume look photorealistic? `r2`(controllability): Are 'SECTOR B-09', 'WIND NW 18 kt', and '850 C' legible and unblurred? `r3`(controllability): Does the gradient thermal legend keep clean tick divisions? `r4`(seam): Does the overlay card contrast cleanly against dark forest smoke? `r5`(preservation): Camera panning motion is smooth?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

### 4.4 R3b 子类：首尾帧精准锁定与中间有机演进 · ≈ W4（16 题，`R3b_01`–`R3b_16`）

#### `R3b_01` — Four corner-locked seeds sprouting organically into blooming roses
* **所属分层**：`v1 (Core) + v1_full` ｜ **子类**：`R3b_keyframe_interp` ｜ **规格**：`8s @ 24fps` ｜ **耦合**：`keyframe` ｜ **轮次**：`1` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`H2` vs. 预期最差 `C, D` — Exact spatial start/end keyframes (Code) + organic botanical growth (DiT = W4).
* **断裂原因分析**：Pure-Code 难点：Procedural blooming rose petals and organic stem growth look stiff in code. ｜ Pure-DiT 难点：Pure DiT drifts off exact 2x2 symmetric coordinates and often merges or alters flower count mid-growth.
* **Turn 1 指令**：Fixed overhead macro shot over rich dark soil. In the initial frame, four crimson seeds sit at the exact four corners of a centered square (top-left, top-right, bottom-left, bottom-right) with clean spacing. Over 8 seconds, each seed organically germinates, grows green stems and leaves, and opens in the final frame into four full blooming red roses centered at those exact same four square coordinates.
  * *客观约束*：`c1`[count/vlm]: `{"what": "flowers_at_end", "value": 4}`；`c2`[position/tracker]: `{"four_corners_start": true, "four_corners_end": true}`；`c3`[vlm_checklist/vlm]: `{"items": ["exact 2x2 square layout at start", "exact 2x2 square layout at end", "organic sprouting transition"]}`
  * *原子 Rubric*：`r1`(controllability): Are exactly four seeds arranged in a symmetric 2x2 square in the opening frame? `r2`(controllability): Do exactly four blooming red roses occupy those same four corner positions in the final frame? `r3`(realism): Is the middle germination and petal-opening growth smooth and biologically organic? `r4`(realism): Do soil granules, green leaves, and velvety petals look photorealistic? `r5`(preservation): Does the camera remain strictly locked overhead without drifting?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R3b_02` — Engraved equilateral ice prism melting into circular pool
* **所属分层**：`v1 (Core) + v1_full` ｜ **子类**：`R3b_keyframe_interp` ｜ **规格**：`8s @ 24fps` ｜ **耦合**：`keyframe` ｜ **轮次**：`1` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`H2, H4` vs. 预期最差 `C, D` — Locked geometric endpoints + complex thermodynamic melting transition.
* **断裂原因分析**：Pure-Code 难点：Photoreal phase-change ice melting and optical caustics require expensive fluid solvers. ｜ Pure-DiT 难点：Pure DiT fails crisp 'H2O' / 'r = 0.5' geometry locking at start and end states.
* **Turn 1 指令**：Fixed three-quarter studio shot on dark slate. At t=0, a crystal-clear ice prism shaped as a crisp equilateral triangle bears the clean top face marking 'H2O'. Under warm sunlight, the ice organically softens, beads with meltwater, and collapses into a glistening circular puddle whose outer rim cleanly aligns with a faint white engraved circle marked 'r = 0.5' on the slate at the end.
  * *客观约束*：`c1`[text/ocr]: `{"strings": ["H2O", "r = 0.5"], "exact": true}`；`c2`[vlm_checklist/vlm]: `{"items": ["equilateral triangular prism at start", "realistic phase change melting", "puddle fills engraved circle at end"]}`
  * *原子 Rubric*：`r1`(controllability): Is the opening object a sharp equilateral triangular ice prism with legible 'H2O'? `r2`(physics): Does the ice melt gradually via realistic wetting, slumping, and water beading? `r3`(controllability): Does the final meltwater puddle conform closely to the circular 'r = 0.5' boundary? `r4`(realism): Are ice refraction, wet specular highlights, and slate textures photorealistic? `r5`(preservation): Is the text 'r = 0.5' preserved legibly on the slate throughout the melt?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R3b_03` — Centered architectural portal glide between two locked frames
* **所属分层**：`v1 (Core) + v1_full` ｜ **子类**：`R3b_keyframe_interp` ｜ **规格**：`8s @ 24fps` ｜ **耦合**：`keyframe` ｜ **轮次**：`1` ｜ **绑定资产**：`A_img_start_blueprint`, `A_img_end_logo_lock`
* **预期最佳路线**：`H2, H4` vs. 预期最差 `C, D` — Keyframe-locked architectural framing + seamless DiT traversal.
* **断裂原因分析**：Pure-Code 难点：Two full photoreal interiors (library + botanical conservatory) require massive 3D asset modeling in Pure Code. ｜ Pure-DiT 难点：Pure DiT cannot lock exact start 'ARCHIVE 04' inscription and exact centered end framing simultaneously.
* **Turn 1 指令**：The opening frame is strictly centered on a sunlit classical oak library archway bearing a crisp brass lintel plaque reading 'ARCHIVE 04'. The camera glides smoothly forward through the doorway past warm wooden bookshelves and steps into a sunlit glass conservatory, ending strictly centered on an ornate octagonal fountain.
  * *客观约束*：`c1`[text/ocr]: `{"strings": ["ARCHIVE 04"], "at_start": true, "exact": true}`；`c2`[vlm_checklist/vlm]: `{"items": ["centered archway at start", "continuous smooth walk-through", "centered octagonal fountain at end"]}`
  * *原子 Rubric*：`r1`(controllability): Is the first frame symmetrically centered on the archway with crisp 'ARCHIVE 04' text? `r2`(controllability): Is the final frame symmetrically centered on an octagonal stone/glass fountain? `r3`(realism): Does the camera glide smoothly through the doorway without abrupt teleport cuts? `r4`(realism): Do library oak shelves and conservatory glass foliage look photorealistic? `r5`(physics): Are architectural perspectives coherent during the forward traversal?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R3b_04` — Vector sailboat blueprint morphing into photoreal vessel in identical pose
* **所属分层**：`v1 (Core) + v1_full` ｜ **子类**：`R3b_keyframe_interp` ｜ **规格**：`8s @ 24fps` ｜ **耦合**：`keyframe` ｜ **轮次**：`1` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`H2` vs. 预期最差 `C, D` — Code blueprint keyframe -> DiT photoreal transformation.
* **断裂原因分析**：Pure-Code 难点：Pure Code cannot organically transition a CAD blueprint into photoreal ocean waves. ｜ Pure-DiT 难点：Pure DiT fails crisp technical blueprint dimensions ('LOA 12.0 m') and exact pose matching.
* **Turn 1 指令**：Opening frame: a crisp black-and-white vector architectural blueprint of a sailing yacht seen in side profile on drafting paper, bearing the exact dimension label 'LOA 12.0 m'. Over 8 seconds, swirling ocean mist sweeps across the paper and organically transforms the blueprint in place into a photorealistic wooden-hulled sailboat cutting through real turquoise ocean waves at the exact same hull silhouette and scale.
  * *客观约束*：`c1`[text/ocr]: `{"strings": ["LOA 12.0 m"], "at_start": true, "exact": true}`；`c2`[vlm_checklist/vlm]: `{"items": ["crisp vector blueprint at start", "matching sailboat silhouette at end", "photoreal ocean waves and mist"]}`
  * *原子 Rubric*：`r1`(controllability): Does the opening frame show a crisp architectural blueprint with legible 'LOA 12.0 m'? `r2`(controllability): Does the final frame show a photorealistic sailboat in matching side-profile pose? `r3`(realism): Does the transition use realistic mist and waves rather than a naive cross-fade? `r4`(realism): Do ocean splashes, sail cloth tension, and sunlight look photorealistic at the end? `r5`(preservation): Does the sailboat preserve clean geometry (single mast, intact hull) throughout?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R3b_05` — Isometric architectural blueprint rising into concrete pavilion ending on crest lock
* **所属分层**：`v1 (Core) + v1_full` ｜ **子类**：`R3b_keyframe_interp` ｜ **规格**：`8s @ 24fps` ｜ **耦合**：`keyframe` ｜ **轮次**：`1` ｜ **绑定资产**：`A_img_start_blueprint`, `A_img_end_logo_lock`
* **预期最佳路线**：`H2, H4` vs. 预期最差 `C, D` — Paired with R1_09 in CP_03: photoreal architectural build between locked start/end frames.
* **断裂原因分析**：Pure-Code 难点：Photoreal concrete texture, natural courtyard plants, and sunlit transitions break Pure Code. ｜ Pure-DiT 难点：Pure DiT drifts off exact blueprint line coordinates and warps endpoint branding.
* **Turn 1 指令**：The opening frame is locked exactly to the dark isometric blueprint schematic ('PHASE 01 // ARCHITECTURAL WIREFRAME'). Glowing cyan structural lines smoothly extrude upward into cast-in-place sunlit brutalist concrete, timber louvers, and indoor courtyard foliage before transitioning smoothly into the exact centered geometric emblem frame reading 'QUANTUM OPTICS LAB // 2026'.
  * *客观约束*：`c1`[text/ocr]: `{"strings": ["PHASE 01 // ARCHITECTURAL WIREFRAME", "QUANTUM OPTICS LAB // 2026"], "exact": true}`；`c2`[vlm_checklist/vlm]: `{"items": ["start frame matches blueprint wireframe", "photoreal concrete and sunlight intermediate build", "end frame matches octagonal crest"]}`
  * *原子 Rubric*：`r1`(controllability): Does frame 1 align cleanly with the blueprint schematic and 'PHASE 01 // ARCHITECTURAL WIREFRAME'? `r2`(realism): Do concrete walls, timber louvers, and warm daylight materialize organically mid-clip? `r3`(controllability): Does the final frame lock crisply onto the octagonal crest and 'QUANTUM OPTICS LAB // 2026'? `r4`(seam): Is there a coherent visual flow connecting blueprint geometry to built structure? `r5`(controllability): Are final text characters ungarbled?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R3b_06` — Twin bamboo ink brushes converging to paint a symmetric circular seal
* **所属分层**：`v1 (Core) + v1_full` ｜ **子类**：`R3b_keyframe_interp` ｜ **规格**：`8s @ 24fps` ｜ **耦合**：`keyframe` ｜ **轮次**：`1` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`H2` vs. 预期最差 `C, D` — Exact geometric brush endpoint lock + organic ink capillary absorption.
* **断裂原因分析**：Pure-Code 难点：Bristle fiber fluid capillary bleed into rice paper is tough to code photoristically. ｜ Pure-DiT 难点：Pure DiT misses exact start marker coordinates and symmetric circle closure.
* **Turn 1 指令**：Overhead macro shot of coarse handmade rice paper lit by warm studio lamp: two real bamboo calligraphy brushes loaded with wet sumi ink begin strictly at two fixed red alignment crosshairs on the left and right edges, sweeping symmetrically across fibrous paper with authentic bristle drag and ink bleed to join into an unbroken circular Zen enso ring at the center by frame end.
  * *客观约束*：`c1`[vlm_checklist/vlm]: `{"items": ["brushes begin strictly on left and right red crosshairs", "realistic wet ink soaking into rice paper fibers", "two arcs join seamlessly into one closed circle"]}`
  * *原子 Rubric*：`r1`(controllability): Do the brush tips start aligned at the left/right alignment markers on frame 1? `r2`(realism): Does wet black ink bleed organically along rice-paper fibers behind moving bristles? `r3`(controllability): Do the two semicircular sweeps close cleanly without gaps at the center? `r4`(realism): Do bamboo handles and wet brush bristles stay geometrically coherent? `r5`(preservation): Is lighting steady across the studio table?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R3b_07` — Four corner-pinned origami folded squares morphing into circling paper cranes
* **所属分层**：`v1 (Core) + v1_full` ｜ **子类**：`R3b_keyframe_interp` ｜ **规格**：`8s @ 24fps` ｜ **耦合**：`keyframe` ｜ **轮次**：`1` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`H2` vs. 预期最差 `C, D` — Corner count/symmetry lock + intermediate paper-folding physics.
* **断裂原因分析**：Pure-Code 难点：Realistic paper translucency + organic crease micro-shadows strain Pure Code. ｜ Pure-DiT 难点：Pure DiT merges cranes during orbit and fails start/end geometric symmetry.
* **Turn 1 指令**：Fixed overhead studio desk under golden side light: four colored origami squares (crimson, cobalt, emerald, amber) start flat in exact symmetric diamond corners (top, right, bottom, left). Over 8 seconds each folds organically with realistic crinkled paper shadows into four flapping paper cranes that orbit once around the center before settling back into the exact starting diamond corner coordinates.
  * *客观约束*：`c1`[count/program]: `{"what": "origami_cranes", "value": 4}`；`c2`[vlm_checklist/vlm]: `{"items": ["exact 4-corner symmetry at start and end", "realistic paper creases and side-light shadows", "count remains strictly 4 throughout orbit"]}`
  * *原子 Rubric*：`r1`(controllability): Do four paper pieces begin aligned at exact N/E/S/W diamond corners? `r2`(realism): Are paper fiber creases, translucent edges, and desk shadows photorealistic? `r3`(controllability): Do all four folded cranes maintain exact count 4 without merging or spawning a fifth? `r4`(controllability): Does the final frame return cleanly to four symmetric corner positions? `r5`(seam): Are wing folds fluid rather than abrupt morph dissolves?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R3b_08` — Cafe chalkboard opening lock pulling back to symmetrical rooftop solar grid
* **所属分层**：`v1 (Core) + v1_full` ｜ **子类**：`R3b_keyframe_interp` ｜ **规格**：`8s @ 24fps` ｜ **耦合**：`keyframe` ｜ **轮次**：`1` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`H2, H4` vs. 预期最差 `C, D` — Dual start-text & end-grid keyframe locks bridged by outdoor drone flight.
* **断裂原因分析**：Pure-Code 难点：Continuous foliage + bustling cafe to terracotta rooftops is immense modeling for Pure Code. ｜ Pure-DiT 难点：Pure DiT cannot lock exact opening chalkboard text and exact 3x4 end panel geometry.
* **Turn 1 指令**：The opening frame locks crisp hand-lettered white slate text 'OPEN 07:00 // ESPRESSO' on a sunlit wooden sidewalk chalkboard. The camera pulls smoothly backward through swaying sunlit olive branches and rises steeply over terracotta rooftops, landing strictly top-down centered on an orthogonal 3x4 rooftop photovoltaic solar array.
  * *客观约束*：`c1`[text/ocr]: `{"strings": ["OPEN 07:00", "ESPRESSO"], "exact": true}`；`c2`[count/program]: `{"what": "solar_panels", "value": 12}`；`c3`[vlm_checklist/vlm]: `{"items": ["clean slate lettering on opening frame", "continuous smooth drone pull-back through foliage", "exact 3x4 rectangular solar grid on final frame"]}`
  * *原子 Rubric*：`r1`(controllability): Is 'OPEN 07:00' / 'ESPRESSO' sharp and cleanly legible at the opening? `r2`(realism): Do swaying olive leaves and sunlit terracotta tiles look photorealistic? `r3`(realism): Does the drone rise smoothly in one unbroken shot without jump cuts? `r4`(controllability): Does the end frame lock cleanly onto an aligned 3x4 grid of 12 solar panels? `r5`(seam): Are sunlight color temperature and exposure consistent across the pull-back?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R3b_09` — Architectural blueprint wireframe solidifying into sunlit travertine courtyard
* **所属分层**：`v1_full` ｜ **子类**：`R3b_keyframe_interp` ｜ **规格**：`8s @ 24fps` ｜ **耦合**：`keyframe` ｜ **轮次**：`1` ｜ **绑定资产**：`A_img_start_blueprint`
* **预期最佳路线**：`H2, H4` vs. 预期最差 `C, D` — Round-trip blueprint -> photoreal courtyard -> blueprint keyframe lock.
* **断裂原因分析**：Pure-Code 难点：Photoreal travertine stone + olive canopy mid-phase overwhelm Pure Code. ｜ Pure-DiT 难点：Pure DiT cannot lock exact perspective blueprint lines at start and end.
* **Turn 1 指令**：Strictly starting from the isometric wireframe blueprint ('PHASE 01 // ARCHITECTURAL WIREFRAME'), illuminated blueprint edges blossom into warm carved travertine arches, trickling marble basins, and swaying olive trees over 6 seconds before smoothly simplifying back into crisp white architectural elevation lines locked centered at frame end.
  * *客观约束*：`c1`[text/ocr]: `{"strings": ["PHASE 01 // ARCHITECTURAL WIREFRAME"], "exact": true}`；`c2`[vlm_checklist/vlm]: `{"items": ["frame 1 aligns with blueprint wireframe", "photoreal travertine and olive courtyard mid-clip", "end frame cleanly restores wireframe alignment"]}`
  * *原子 Rubric*：`r1`(controllability): Does opening frame match the dark blueprint schematic and corner title cleanly? `r2`(realism): Do carved stone arches, flowing water, and olive foliage appear photorealistic at midpoint? `r3`(controllability): Does geometry stay perspective-aligned back to clean elevation lines at end? `r4`(seam): Are intermediate material dissolve transitions smooth without tearing? `r5`(controllability): Opening badge text readable?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R3b_10` — Five aligned brass compass needles spinning organically to spell crisp star formation
* **所属分层**：`v1_full` ｜ **子类**：`R3b_keyframe_interp` ｜ **规格**：`8s @ 24fps` ｜ **耦合**：`keyframe` ｜ **轮次**：`1` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`H2` vs. 预期最差 `C, D` — Multi-object angular lock bridged by organic breeze motion.
* **断裂原因分析**：Pure-Code 难点：Antique brass glass reflections + fluttering parchment edges break Pure Code. ｜ Pure-DiT 难点：Pure DiT cannot align exact 0-deg start and 72-deg endpoint orientations across 5 objects.
* **Turn 1 指令**：Overhead felt-lined antique map table: five antique brass pocket compasses sit in an exact horizontal row spaced evenly apart, all red needles pointing strictly North (0 deg) on frame 1. A drifting golden breeze flutters paper corners while all five needles spin organically at varied speeds, locking simultaneously to exact 72-degree symmetric pentagon angles on the last frame.
  * *客观约束*：`c1`[count/program]: `{"what": "compasses", "value": 5}`；`c2`[vlm_checklist/vlm]: `{"items": ["exact horizontal row of 5 compasses", "all 5 point strictly upward on frame 1", "exact 72-deg radial angles on final frame"]}`
  * *原子 Rubric*：`r1`(controllability): Do all 5 compasses begin pointing strictly North in an evenly spaced row? `r2`(realism): Do weathered brass bezels, beveled glass, and felt shadows look photorealistic? `r3`(controllability): Do compasses stay strictly count=5 without merging or shifting positions? `r4`(controllability): Do the needles settle into symmetric 72-deg angles by final frame? `r5`(seam): Glass glare reflects naturally as needles spin?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R3b_11` — Molten gold foundry pour cooling cleanly into locked octagonal lab crest
* **所属分层**：`v1_full` ｜ **子类**：`R3b_keyframe_interp` ｜ **规格**：`8s @ 24fps` ｜ **耦合**：`keyframe` ｜ **轮次**：`1` ｜ **绑定资产**：`A_img_end_logo_lock`
* **预期最佳路线**：`H2, H4` vs. 预期最差 `C, D` — Molten metal solidification into locked brand crest.
* **断裂原因分析**：Pure-Code 难点：Liquid molten metal fluid + sparks break Pure Code. ｜ Pure-DiT 难点：Pure DiT fails to land precisely on the crisp geometric octagon & lab string.
* **Turn 1 指令**：Dark blacksmith studio table: glowing molten gold pours smoothly from a graphite crucible into a shallow slate depression, swirling with hot orange sparks and rising heat haze before cooling, hardening, and brightening cleanly into the exact centered geometric emblem frame reading 'QUANTUM OPTICS LAB // 2026'.
  * *客观约束*：`c1`[text/ocr]: `{"strings": ["QUANTUM OPTICS LAB // 2026"], "exact": true}`；`c2`[vlm_checklist/vlm]: `{"items": ["molten gold fluid pour and sparks early", "natural cooling/solidification transition", "exact octagonal crest and clean text at end frame"]}`
  * *原子 Rubric*：`r1`(realism): Does glowing liquid gold splash and settle organically with realistic forge sparks? `r2`(seam): Does cooling metal transition believably into the solid geometric emblem? `r3`(controllability): Does the final frame match the exact octagon crest and 'QUANTUM OPTICS LAB // 2026'? `r4`(controllability): Is end-frame typography razor-sharp and free of distortion? `r5`(realism): Are lighting contrast and sparks filmic?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R3b_12` — Six seasonal oak leaves arranged in circle cycling green to crimson autumn to frost
* **所属分层**：`v1_full` ｜ **子类**：`R3b_keyframe_interp` ｜ **规格**：`8s @ 24fps` ｜ **耦合**：`keyframe` ｜ **轮次**：`1` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`H2` vs. 预期最差 `C, D` — Organic seasonal texture transformation on pinned 6-fold spatial anchors.
* **断裂原因分析**：Pure-Code 难点：Biological seasonal senescence + frost crystal growth break Pure Code. ｜ Pure-DiT 难点：Pure DiT drifts leaf count and shifts pinned hexagram geometry over 8 seconds.
* **Turn 1 指令**：Overhead macro shot on natural limestone slab: six real veined oak leaves begin symmetrically arranged in a neat hexagram ring, bright fresh spring green on frame 1. Over 8 seconds sunlight warms then chills while every leaf retains its exact stem position and transforms organically through deep autumn crimson into rime-frosted silver winter texture.
  * *客观约束*：`c1`[count/program]: `{"what": "oak_leaves", "value": 6}`；`c2`[vlm_checklist/vlm]: `{"items": ["6 leaves remain fixed in exact hexagram layout", "continuous green -> amber/crimson -> frosted evolution", "authentic leaf vein texture"]}`
  * *原子 Rubric*：`r1`(controllability): Are 6 leaves cleanly positioned in a symmetric 6-fold circle on opening frame? `r2`(realism): Do leaves transform organically from spring green to crimson to crisp frost crystals? `r3`(controllability): Do leaf outlines and stem positions stay strictly pinned without wandering? `r4`(realism): Are limestone texture and frost micro-crystals photorealistic? `r5`(seam): Lighting transition feels smooth across 8 seconds?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R3b_13` — Sand-pendulum drawing exact symmetric Lissajous ellipse before erasing via wind gust
* **所属分层**：`v1_full` ｜ **子类**：`R3b_keyframe_interp` ｜ **规格**：`8s @ 24fps` ｜ **耦合**：`keyframe` ｜ **轮次**：`1` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`H2` vs. 预期最差 `C, D` — Harmonic sand pattern locked to flat start/end sand bed.
* **断裂原因分析**：Pure-Code 难点：Granular wind ripple erosion after figure-8 sand piling overwhelms Pure Code. ｜ Pure-DiT 难点：Pure DiT breaks figure-8 symmetry and leaves garbled blobs.
* **Turn 1 指令**：Overhead dark studio box filled with fine pale quartz sand: a brass conical funnel starts aligned at the left corner crosshair, tracing one unbroken symmetric figure-8 Lissajous sand ridge across the frame before a gentle horizontal breeze sweeps fine sand ripples smoothly away back into a flat unmarked slate bed by frame end.
  * *客观约束*：`c1`[vlm_checklist/vlm]: `{"items": ["symmetric closed figure-8 sand ridge mid-clip", "granular sand grains and raking side-light shadow", "natural wind ripple erasure returning to smooth sand"]}`
  * *原子 Rubric*：`r1`(controllability): Does the sand stream trace an unbroken symmetric figure-8 Lissajous pattern? `r2`(realism): Do fine sand grains and raking side shadows look crisp and photorealistic? `r3`(realism): Does a natural breeze erode ridges into fine ripples cleanly at end? `r4`(preservation): Does the dark frame box border stay stationary? `r5`(seam): Funnel motion matches ridge deposit location continuously?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R3b_14` — Macro library globe zooming smoothly from brass engraved 'LAT 31.8 N' to mountain ridge
* **所属分层**：`v1_full` ｜ **子类**：`R3b_keyframe_interp` ｜ **规格**：`8s @ 24fps` ｜ **耦合**：`keyframe` ｜ **轮次**：`1` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`H2, H4` vs. 预期最差 `C, D` — Precision coordinate opening lock to framed landscape endpoint.
* **断裂原因分析**：Pure-Code 难点：Indoor study-to-alpine continuous exterior shot breaks Pure Code modeling budget. ｜ Pure-DiT 难点：Pure DiT smudges opening brass coordinate text and misses final peak framing.
* **Turn 1 指令**：Opening keyframe focuses tightly on a polished brass meridian ring engraved sharply with 'LAT 31.8 N // LON 117.2 E' on an antique globe. The camera pulls backward cleanly, passing smoothly out through an open study window into snow-capped alpine peaks, landing centered on an iconic jagged twin-peak mountain silhouette matching the final frame.
  * *客观约束*：`c1`[text/ocr]: `{"strings": ["LAT 31.8 N", "LON 117.2 E"], "exact": true}`；`c2`[vlm_checklist/vlm]: `{"items": ["sharp engraved coordinates on opening frame", "continuous smooth camera transition out window", "centered twin-peak framing on end frame"]}`
  * *原子 Rubric*：`r1`(controllability): Are 'LAT 31.8 N' and 'LON 117.2 E' sharp on the opening brass globe meridian? `r2`(seam): Does camera zoom smoothly backward through the study window seamlessly? `r3`(realism): Are antique parchment globe, wood window frame, and snowy peaks photorealistic? `r4`(controllability): Does the final shot frame symmetric twin alpine peaks dead-center? `r5`(seam): Exposure adapts naturally from warm interior to bright daylight?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R3b_15` — Liquid mercury droplets coalescing across grid lines to form exact circular mirror
* **所属分层**：`v1_full` ｜ **子类**：`R3b_keyframe_interp` ｜ **规格**：`8s @ 24fps` ｜ **耦合**：`keyframe` ｜ **轮次**：`1` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`H2` vs. 预期最差 `C, D` — Symmetric perimeter start count -> centered fluid coalescence.
* **断裂原因分析**：Pure-Code 难点：8-droplet liquid-metal surface-tension coalescence is extreme CFD for Pure Code. ｜ Pure-DiT 难点：Pure DiT miscounts 8 perimeter droplets and fails symmetric centering.
* **Turn 1 指令**：Macro laboratory glass plate etched with faint 1-cm coordinate gridlines: eight small liquid silver mercury beads sit cleanly at eight octagonal perimeter intersections on frame 1. Vibration gently nudges all eight shiny mirror droplets inward to coalesce cleanly into one centered spherical mirror disc at the central origin.
  * *客观约束*：`c1`[count/program]: `{"what": "start_beads", "value": 8}`；`c2`[vlm_checklist/vlm]: `{"items": ["8 distinct beads at symmetric perimeter intersections on frame 1", "authentic liquid metal specular reflections during coalescence", "single clean centered disc at end"]}`
  * *原子 Rubric*：`r1`(controllability): Are 8 mercury beads visibly aligned symmetrically around the grid center at start? `r2`(realism): Do liquid metal surface tension and ceiling reflections look photorealistic during merge? `r3`(controllability): Do they merge cleanly into a single centered shiny sphere without leftover specks? `r4`(preservation): Do faint glass 1-cm grid lines stay flat and undistorted? `r5`(physics): Motion looks naturally cohesive?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R3b_16` — Time-lapse blooming sakura branches framing crisp centered stone gate 'GATE 08'
* **所属分层**：`v1_full` ｜ **子类**：`R3b_keyframe_interp` ｜ **规格**：`8s @ 24fps` ｜ **耦合**：`keyframe` ｜ **轮次**：`1` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`H2` vs. 预期最差 `C, D` — Botanical seasonal bloom anchored to static engraved landmark.
* **断裂原因分析**：Pure-Code 难点：Thousands of unfurling sakura petals + organic bark textures break Pure Code. ｜ Pure-DiT 难点：Pure DiT mutates centered stone plaque letters and drifts camera during timelapse.
* **Turn 1 指令**：Centered fixed shot looking straight down a quiet Kyoto stone path: the opening frame shows bare dark winter cherry branches framing an empty grey stone lantern plaque reading 'GATE 08'. Spring arrives in organic time-lapse—buds swell into lush falling pink sakura blossoms lit by golden sunlight while the central 'GATE 08' carving remains locked crisp and readable.
  * *客观约束*：`c1`[text/ocr]: `{"strings": ["GATE 08"], "exact": true}`；`c2`[vlm_checklist/vlm]: `{"items": ["bare winter branches transitioning to dense pink blossoms", "gentle drifting petals mid-to-end", "rock-steady centered stone gate and 'GATE 08'"]}`
  * *原子 Rubric*：`r1`(realism): Does the tree blossom convincingly from bare dark branches to full sakura petals? `r2`(preservation): Does 'GATE 08' remain crisp, stationary, and readable from start to finish? `r3`(realism): Do windblown petals drift naturally across sunlit depth? `r4`(controllability): Do stone lantern and gravel path keep identical framing across seasonal light shift? `r5`(seam): Color and bloom transitions feel seamless?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

### 4.5 R3c 子类：局部强耦合与多轮防漂移编辑 · ≈ W5（20 题，`R3c_01`–`R3c_20`）

#### `R3c_01` — Two-turn: change steam to cold blue mist and dial reading 9->11 bar on brass gauge
* **所属分层**：`v1 (Core) + v1_full` ｜ **子类**：`R3c_local_coupled_edit` ｜ **规格**：`5s @ 24fps` ｜ **耦合**：`local_strong` ｜ **轮次**：`2` ｜ **绑定资产**：`A_img_graduated_dial`
* **预期最佳路线**：`H3` vs. 预期最差 `D, C` — Local non-rigid steam/mist edit paired with rigid numeric dial update.
* **断裂原因分析**：Pure-Code 难点：Pure Code struggles with photoreal turbulent steam lighting. ｜ Pure-DiT 难点：Pure DiT garbles gauge scale markings and drifts the entire brass/tile scene on Turn 2.
* **Turn 1 指令**：Fixed macro shot of a brushed-brass espresso pressure gauge on a tiled bar wall. The dial face crisply displays 'PRESSURE 0-12 BAR' with tick marks and a needle pointing steadily to '9', while a jet of warm white steam vents softly from a chrome nozzle on the right.
  * *客观约束*：`c1`[text/ocr]: `{"strings": ["PRESSURE", "0", "12", "BAR"], "exact": true}`；`c2`[vlm_checklist/vlm]: `{"items": ["needle points cleanly to 9", "soft steam plume on right", "photoreal brass and tiles"]}`
  * *原子 Rubric*：`r1`(controllability): Is the dial text 'PRESSURE' and scale '0-12 BAR' crisp and legible? `r2`(controllability): Does the gauge needle point clearly to 9 on the dial? `r3`(realism): Does a realistic steam plume vent from the chrome nozzle on the right? `r4`(realism): Do brushed brass, glass reflection, and wall tiles look photorealistic? `r5`(controllability): Is the camera completely locked?
* **Turn 2 指令**：Make two targeted edits: rotate only the gauge needle from '9' to '11', and change the venting steam into glowing icy-blue mist; keep the brass casing, dial text, chrome nozzle, and tiled wall completely identical.
  * *要求框外锁死不变*：`brass casing, dial scale text, chrome nozzle geometry, tiled wall`
  * *客观约束*：`c3`[text/ocr]: `{"strings": ["PRESSURE", "0", "12", "BAR"], "exact": true}`；`c4`[preserve_region/program]: `{"region": "outside_needle_and_mist_mask", "psnr_min": 28.0, "ucr_max": 0.1}`
  * *原子 Rubric*：`r1`(controllability): Does the needle now point clearly to 11 while keeping dial ticks intact? `r2`(controllability): Is the venting plume now glowing icy-blue mist? `r3`(preservation): Are dial text and numbers identical to Turn 1 without smudging? `r4`(preservation): Do the tiled background and brass rim remain pixel-consistent with Turn 1? `r5`(seam): Does the blue mist cast subtle cool glow on the nearby chrome nozzle naturally?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R3c_02` — Three-turn: aerial sunrise title edit then localized sun-flare addition
* **所属分层**：`v1 (Core) + v1_full` ｜ **子类**：`R3c_local_coupled_edit` ｜ **规格**：`5s @ 24fps` ｜ **耦合**：`weak` ｜ **轮次**：`3` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`H1, H3` vs. 预期最差 `D, C` — Demonstrates decoupled 0-DiT text edit (Turn 2) + localized DiT light edit (Turn 3).
* **断裂原因分析**：Pure-Code 难点：Pure Code cannot synthesize photoreal alpine drone footage or realistic anamorphic sun flare. ｜ Pure-DiT 难点：Pure DiT re-renders the entire mountain scene every turn, destroying cross-turn preservation.
* **Turn 1 指令**：Slow aerial drone glide over snow-dusted alpine peaks at golden sunrise, with crisp white centered typography reading 'EXPEDITION 2026'.
  * *客观约束*：`c1`[text/ocr]: `{"strings": ["EXPEDITION 2026"], "exact": true}`
  * *原子 Rubric*：`r1`(controllability): Is 'EXPEDITION 2026' spelled accurately with razor-sharp edges? `r2`(realism): Are the snowy mountain peaks and sunrise clouds photorealistic? `r3`(realism): Is the aerial camera glide smooth and steady? `r4`(seam): Does the centered text contrast cleanly over the sky? `r5`(controllability): Is there zero text flickering across frames?
* **Turn 2 指令**：Change only the centered text from 'EXPEDITION 2026' to 'SUMMIT REACHED'; keep the mountain terrain, clouds, lighting, and camera glide identical.
  * *要求框外锁死不变*：`mountain terrain, clouds, sunrise lighting, camera trajectory`
  * *客观约束*：`c2`[text/ocr]: `{"strings": ["SUMMIT REACHED"], "exact": true}`；`c3`[preserve_region/program]: `{"region": "outside_title_mask", "psnr_min": 35.0, "ucr_max": 0.02}`
  * *原子 Rubric*：`r1`(controllability): Does the title now read 'SUMMIT REACHED' cleanly with no ghosting of 'EXPEDITION 2026'? `r2`(preservation): Are the mountain peaks pixel-identical to Turn 1 outside the text box? `r3`(preservation): Do cloud shapes and camera glide match Turn 1 identically? `r4`(controllability): Are the new characters sharp without diffusion artifacts? `r5`(seam): Is compositing over the background seamless?
* **Turn 3 指令**：Add a subtle warm golden lens flare emerging just behind the rightmost mountain peak; keep the 'SUMMIT REACHED' title and the entire left half of the frame identical.
  * *要求框外锁死不变*：`SUMMIT REACHED title, left terrain, camera motion`
  * *客观约束*：`c4`[text/ocr]: `{"strings": ["SUMMIT REACHED"], "exact": true}`；`c5`[preserve_region/program]: `{"region": "left_half_and_title", "psnr_min": 30.0, "ucr_max": 0.05}`
  * *原子 Rubric*：`r1`(realism): Does a realistic warm sun flare emerge behind the rightmost peak? `r2`(preservation): Does the title remain 'SUMMIT REACHED' (preserving Turn 2) cleanly? `r3`(preservation): Are the left mountain peaks and clouds identical to Turn 2? `r4`(seam): Does the lens flare blend naturally without clipping artifacts? `r5`(preservation): Is camera motion unchanged across all three turns?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R3c_03` — Three-turn: candle ignition next to crisp brass compass then needle rotation
* **所属分层**：`v1 (Core) + v1_full` ｜ **子类**：`R3c_local_coupled_edit` ｜ **规格**：`5s @ 24fps` ｜ **耦合**：`local_strong` ｜ **轮次**：`3` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`H3` vs. 预期最差 `D, C` — Flagship W5 test: local non-rigid flame (DiT) + rigid rotating needle & crisp dial (Code).
* **断裂原因分析**：Pure-Code 难点：Pure Code struggles with photoreal flickering candle flame light transport onto aged brass. ｜ Pure-DiT 难点：Pure DiT corrupts engraved dial letters under flame lighting and cannot rotate only the needle on Turn 3.
* **Turn 1 指令**：Fixed close-up on a dark oak table showing a brass mechanical compass on the left with crisp engraved cardinal letters 'N', 'E', 'S', 'W' and its red needle pointing straight to 'N', beside an unlit white beeswax candle on the right.
  * *客观约束*：`c1`[text/ocr]: `{"strings": ["N", "E", "S", "W"], "exact": true}`；`c2`[vlm_checklist/vlm]: `{"items": ["unlit candle on right", "compass needle points N", "sharp brass markings"]}`
  * *原子 Rubric*：`r1`(controllability): Are cardinal markings N, E, S, W sharp and positioned correctly around the dial? `r2`(controllability): Does the compass needle point cleanly toward 'N'? `r3`(controllability): Is the candle clearly unlit? `r4`(realism): Do wood grain, beeswax, and brushed brass look photorealistic? `r5`(controllability): Is camera framing completely locked?
* **Turn 2 指令**：Ignite a flickering warm flame on the candle wick casting subtle warm reflections onto the nearby brass rim of the compass; keep the compass markings 'N, E, S, W', needle pointing 'N', and oak table grain identical.
  * *要求框外锁死不变*：`compass markings, needle angle N, oak wood grain`
  * *客观约束*：`c3`[text/ocr]: `{"strings": ["N", "E", "S", "W"], "exact": true}`；`c4`[preserve_region/program]: `{"region": "outside_flame_and_rim_glow", "psnr_min": 26.0, "ucr_max": 0.12}`
  * *原子 Rubric*：`r1`(realism): Does a realistic flickering flame burn atop the beeswax candle? `r2`(seam): Does warm candlelight cast plausible reflections on the right rim of the brass compass? `r3`(preservation): Do the dial markings N, E, S, W stay completely sharp and uncorrupted? `r4`(preservation): Does the needle still point straight to 'N'? `r5`(preservation): Do distant wood grain areas remain unchanged from Turn 1?
* **Turn 3 指令**：Rotate only the compass needle smoothly clockwise by 45 degrees so it points halfway between 'N' and 'E' (NE), while keeping the lit flickering candle flame, warm rim light, markings, and table identical.
  * *要求框外锁死不变*：`lit candle flame, cardinal letters, oak table`
  * *客观约束*：`c5`[text/ocr]: `{"strings": ["N", "E", "S", "W"], "exact": true}`；`c6`[preserve_region/program]: `{"region": "outside_compass_face_mask", "psnr_min": 28.0, "ucr_max": 0.08}`
  * *原子 Rubric*：`r1`(controllability): Does the compass needle now rotate cleanly by ~45 degrees toward NE? `r2`(preservation): Does the candle remain lit with flickering flame (preserving Turn 2)? `r3`(preservation): Do N, E, S, W markings remain sharp and undisturbed? `r4`(preservation): Are oak table and candle body unchanged outside the compass face? `r5`(seam): Does glass glare over the rotated needle look physically coherent?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R3c_04` — Two-turn: recolor poured liquid to cobalt blue while keeping beaker label crisp
* **所属分层**：`v1 (Core) + v1_full` ｜ **子类**：`R3c_local_coupled_edit` ｜ **规格**：`5s @ 24fps` ｜ **耦合**：`local_strong` ｜ **轮次**：`2` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`H3` vs. 预期最差 `D, C` — Coupled fluid refraction behind crisp printed text label.
* **断裂原因分析**：Pure-Code 难点：Pure Code cannot easily match photoreal gloved hand pouring and fluid refraction inside glass. ｜ Pure-DiT 难点：Pure DiT smears the 'NaCl 1.0 M' label when recoloring the liquid behind curved glass.
* **Turn 1 指令**：Fixed close-up inside a realistic lab fume hood: a gloved hand pours clear water from a glass Erlenmeyer flask into a cylindrical beaker featuring a crisp white printed label reading 'NaCl 1.0 M'.
  * *客观约束*：`c1`[text/ocr]: `{"strings": ["NaCl 1.0 M"], "exact": true}`；`c2`[vlm_checklist/vlm]: `{"items": ["clear water stream enters beaker", "crisp beaker label", "realistic glass refraction"]}`
  * *原子 Rubric*：`r1`(controllability): Does the beaker label read 'NaCl 1.0 M' crisply across curved glass? `r2`(physics): Does clear liquid pour naturally from the flask into the beaker? `r3`(realism): Is the gloved hand anatomically plausible? `r4`(realism): Do glass reflections and fume hood backdrop look photorealistic? `r5`(controllability): Is the framing completely steady?
* **Turn 2 指令**：Turn the poured liquid and pooling solution inside the beaker into vivid cobalt-blue dye while keeping the printed label 'NaCl 1.0 M' sharp and readable, and keeping the hand, flask shape, and fume hood completely unchanged.
  * *要求框外锁死不变*：`NaCl 1.0 M label, gloved hand, flask geometry, fume hood`
  * *客观约束*：`c3`[text/ocr]: `{"strings": ["NaCl 1.0 M"], "exact": true}`；`c4`[preserve_region/program]: `{"region": "outside_liquid_mask", "psnr_min": 27.0, "ucr_max": 0.1}`
  * *原子 Rubric*：`r1`(controllability): Are both the pouring stream and beaker solution now vivid cobalt blue? `r2`(preservation): Does the printed label 'NaCl 1.0 M' remain completely legible and unstained? `r3`(seam): Does the blue solution refract realistically behind the curved glass wall? `r4`(preservation): Are hand motion, flask trajectory, and fume hood background identical to Turn 1? `r5`(preservation): Is there zero blue color bleeding onto the white glove or bench?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R3c_05` — Three-turn: 1.0m pendulum material swap then quantitative annotation update
* **所属分层**：`v1 (Core) + v1_full` ｜ **子类**：`R3c_local_coupled_edit` ｜ **规格**：`7s @ 24fps` ｜ **耦合**：`weak` ｜ **轮次**：`3` ｜ **绑定资产**：`A_mesh_pendulum_rig`
* **预期最佳路线**：`H3, H5` vs. 预期最差 `D` — Combines quantitative RK4 pendulum physics + local material swap + 0-DiT label edit.
* **断裂原因分析**：Pure-Code 难点：Pure Code struggles with photoreal amber-glass refraction and warm studio wood grain. ｜ Pure-DiT 难点：Pure DiT ignores L=1.00m pendulum period (T=2.01s) and drifts across Turns 2 and 3.
* **物理仿真真值参数（`physics_ref`）**：`{"model": "pendulum", "params": {"length_m": 1.0, "theta0_deg": 10, "g": 9.81}}`
* **Turn 1 指令**：Fixed front studio shot of a 1.0-meter simple pendulum with a shiny brushed-steel bob swinging smoothly from 10 degrees in front of a warm wood-paneled wall, completing at least 3 full oscillations in 7 seconds. Top-left crisp plaque reads 'L = 1.00 m | T = 2.01 s'.
  * *客观约束*：`c1`[text/ocr]: `{"strings": ["L = 1.00 m | T = 2.01 s"], "exact": true}`；`c2`[physics_quantity/tracker]: `{"quantity": "period_s", "value": 2.01, "color": "dark_on_light"}`
  * *原子 Rubric*：`r1`(physics): Does the pendulum swing rhythmically with taut string over ~3+ full cycles? `r2`(controllability): Does the corner plaque read 'L = 1.00 m | T = 2.01 s' crisply? `r3`(realism): Are wood paneling and metallic reflections realistic? `r4`(physics): Does the pivot remain fixed and string stay straight? `r5`(controllability): Is the camera completely stationary?
* **Turn 2 指令**：Replace the brushed-steel bob with a translucent glowing amber-glass bob while keeping the exact swing period, string trajectory, wood wall, and plaque text 'L = 1.00 m | T = 2.01 s' identical.
  * *要求框外锁死不变*：`swing period, plaque text, wood-paneled wall`
  * *客观约束*：`c3`[text/ocr]: `{"strings": ["L = 1.00 m | T = 2.01 s"], "exact": true}`；`c4`[physics_quantity/tracker]: `{"quantity": "period_s", "value": 2.01, "color": "orange"}`；`c5`[preserve_region/program]: `{"region": "outside_bob_mask", "psnr_min": 28.0, "ucr_max": 0.08}`
  * *原子 Rubric*：`r1`(controllability): Is the bob now translucent glowing amber glass? `r2`(preservation): Does the swing period remain identical (~2.01 s) to Turn 1? `r3`(preservation): Does the plaque 'L = 1.00 m | T = 2.01 s' stay crisp and unaltered? `r4`(seam): Does the amber bob cast soft warm glow/refraction onto the nearby wall? `r5`(preservation): Is the background wood wall unchanged outside the bob's path?
* **Turn 3 指令**：Update only the corner plaque text to 'E = const | theta0 = 10 deg', keeping the amber-glass bob, its exact swing motion, and the wood wall identical.
  * *要求框外锁死不变*：`amber-glass bob, swing trajectory, wood-paneled wall`
  * *客观约束*：`c6`[text/ocr]: `{"strings": ["E = const | theta0 = 10 deg"], "exact": true}`；`c7`[preserve_region/program]: `{"region": "outside_plaque_mask", "psnr_min": 33.0, "ucr_max": 0.03}`
  * *原子 Rubric*：`r1`(controllability): Does the corner plaque now read 'E = const | theta0 = 10 deg' accurately? `r2`(preservation): Does the pendulum bob remain amber glass (preserving Turn 2)? `r3`(preservation): Does the pendulum trajectory remain identical to Turn 2? `r4`(preservation): Is the wood wall outside the plaque completely unchanged? `r5`(seam): Is the updated plaque clean and well-integrated?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R3c_06` — Two-turn: precision rotary dial needle advance + numeric kPa window update
* **所属分层**：`v1 (Core) + v1_full` ｜ **子类**：`R3c_local_coupled_edit` ｜ **规格**：`5s @ 24fps` ｜ **耦合**：`local_strong` ｜ **轮次**：`2` ｜ **绑定资产**：`A_img_graduated_dial`
* **预期最佳路线**：`H3, H5` vs. 预期最差 `D, C` — Paired geometric dial calibration + Turn-2 needle/LCD precision edit.
* **断裂原因分析**：Pure-Code 难点：Pure Code struggles with photoreal turbine room reflections and scratched metal grain. ｜ Pure-DiT 难点：Pure DiT warps radial dial numbers when rotating the needle and drifts copper background pixels.
* **Turn 1 指令**：Fixed front close-up of the brushed-steel pressure gauge from the reference dial bolted inside a sunlit turbine room, needle vibrating slightly around '180' with the green digital display reading crisp '24.50 kPa' and background copper manifolds softly glistening.
  * *客观约束*：`c1`[text/ocr]: `{"strings": ["24.50 kPa"], "exact": true}`；`c2`[vlm_checklist/vlm]: `{"items": ["red needle centered near 180 tick", "dial ticks 30, 90, 150, 210, 270 legible", "copper room lighting realistic"]}`
  * *原子 Rubric*：`r1`(controllability): Does the dial match the graduated tick marks (30..270) and red needle near 180? `r2`(controllability): Is the digital readout '24.50 kPa' razor-sharp? `r3`(realism): Are brushed-metal bevels and background copper pipes photorealistic? `r4`(seam): Does glass cover show subtle natural glare without obscuring numbers? `r5`(controllability): Is the camera rock-steady?
* **Turn 2 指令**：Rotate only the red pointer needle smoothly forward to the '240' tick and update the digital display to '48.00 kPa'; keep every tick mark, metallic bezel, reflection, and background copper manifold completely identical.
  * *要求框外锁死不变*：`dial tick labels, brushed-metal bezel, background copper manifolds`
  * *客观约束*：`c3`[text/ocr]: `{"strings": ["48.00 kPa"], "exact": true}`；`c4`[preserve_region/program]: `{"region": "outside_dial_interior_mask", "psnr_min": 31.0, "ucr_max": 0.04}`
  * *原子 Rubric*：`r1`(controllability): Does the red needle advance accurately to the 240 tick region? `r2`(controllability): Does the digital display update crisply to '48.00 kPa'? `r3`(preservation): Do numeric dial labels (30, 90, 150, 210, 270) stay completely legible and unwarped? `r4`(preservation): Do metallic casing and background copper manifolds match Turn 1 with zero drift? `r5`(seam): Does the rotated needle cast realistic interior shadow beneath glass?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R3c_07` — Three-turn: glowing sparks near engraved anvil blade then crisp rune swap
* **所属分层**：`v1 (Core) + v1_full` ｜ **子类**：`R3c_local_coupled_edit` ｜ **规格**：`5s @ 24fps` ｜ **耦合**：`local_strong` ｜ **轮次**：`3` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`H3, H5` vs. 预期最差 `D, C` — Three-turn forge sparks + cumulative engraving preservation.
* **断裂原因分析**：Pure-Code 难点：Pure Code struggles with photoreal forge sparks and scarred cast-iron grain. ｜ Pure-DiT 难点：Pure DiT smears 'FORGE-77' under spark glow in Turn 2 and fails zero-drift swap in Turn 3.
* **Turn 1 指令**：Fixed close-up in a shadowed blacksmith forge: a thick dark-steel blade rests on a scarred anvil with crisp glowing white-gold etched lettering reading 'FORGE-77' along its flat side while dim hearth coals glow warmly in the background.
  * *客观约束*：`c1`[text/ocr]: `{"strings": ["FORGE-77"], "exact": true}`
  * *原子 Rubric*：`r1`(controllability): Does the blade engraving clearly read 'FORGE-77' without distortion? `r2`(realism): Are dark anvil texture and dim background hearth coals photorealistic? `r3`(realism): Is lighting warm and coherent across the steel bevels? `r4`(controllability): Are blade silhouette and lettering completely steady? `r5`(controllability): Is camera position locked?
* **Turn 2 指令**：Add showers of bright orange hammer sparks bouncing off the right edge of the blade beside the engraving, illuminating nearby steel surfaces with flickering orange sparks while keeping the etched text 'FORGE-77', the left blade edge, and anvil base identical.
  * *要求框外锁死不变*：`FORGE-77 engraving, left steel bevel, background hearth`
  * *客观约束*：`c2`[text/ocr]: `{"strings": ["FORGE-77"], "exact": true}`；`c3`[preserve_region/program]: `{"region": "outside_sparks_mask", "psnr_min": 28.0, "ucr_max": 0.08}`
  * *原子 Rubric*：`r1`(realism): Do glowing orange sparks realistically fly and bounce across the anvil right edge? `r2`(preservation): Does 'FORGE-77' stay completely crisp and legible despite nearby sparks? `r3`(seam): Do orange reflections from sparks realistically kiss adjacent steel bevels? `r4`(preservation): Is the far-left background forge unchanged? `r5`(physics): Do sparks follow natural gravity arcs?
* **Turn 3 指令**：Update only the etched steel text from 'FORGE-77' to 'TEMPER-92', keeping the exact Turn-2 spark trajectories, anvil surface, and lighting identical.
  * *要求框外锁死不变*：`Turn-2 sparks, anvil texture, hearth lighting`
  * *客观约束*：`c4`[text/ocr]: `{"strings": ["TEMPER-92"], "exact": true}`；`c5`[preserve_region/program]: `{"region": "outside_engraving_mask", "psnr_min": 31.0, "ucr_max": 0.04}`
  * *原子 Rubric*：`r1`(controllability): Does the blade engraving now read 'TEMPER-92' cleanly? `r2`(preservation): Do the Turn-2 sparks continue along identical trajectories? `r3`(preservation): Are anvil scratches and hearth background preserved from Turn 1? `r4`(seam): Does 'TEMPER-92' match the metallic etching depth and glow style? `r5`(controllability): Zero pixel flicker on the updated label?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R3c_08` — Three-turn: flask titration dye shift behind crisp label then pH text update
* **所属分层**：`v1 (Core) + v1_full` ｜ **子类**：`R3c_local_coupled_edit` ｜ **规格**：`5s @ 24fps` ｜ **耦合**：`local_strong` ｜ **轮次**：`3` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`H3` vs. 预期最差 `D, C` — Three-turn fluid dye titration + preserved glass refraction + cumulative Turn-3 text edit.
* **断裂原因分析**：Pure-Code 难点：Swirling meniscus + caustic tint refraction behind curved glass break Pure Code. ｜ Pure-DiT 难点：Pure DiT stains the paper label pink in Turn 2 and mutates glass geometry in Turn 3.
* **Turn 1 指令**：Fixed laboratory bench shot: clear glass Erlenmeyer flask containing gently swirling clear liquid beneath a burette drip, bearing a crisp front white paper label reading 'HCl 0.10 M' in front of blurred porcelain lab tiles.
  * *客观约束*：`c1`[text/ocr]: `{"strings": ["HCl 0.10 M"], "exact": true}`
  * *原子 Rubric*：`r1`(controllability): Is the label 'HCl 0.10 M' curved subtly and crisply legible on the glass flask? `r2`(realism): Are glass refraction, swirling meniscus, and burette drips photorealistic? `r3`(realism): Are background porcelain bench tiles realistic and clean? `r4`(controllability): Does the glass silhouette remain sharp? `r5`(controllability): Is the camera stationary?
* **Turn 2 指令**：As droplets land, turn only the swirling liquid inside the flask into vibrant translucent magenta-pink phenolphthalein solution while keeping the crisp white front label 'HCl 0.10 M', burette glass, and porcelain lab bench identical.
  * *要求框外锁死不变*：`HCl 0.10 M label, burette clamp, lab tiles`
  * *客观约束*：`c2`[text/ocr]: `{"strings": ["HCl 0.10 M"], "exact": true}`；`c3`[preserve_region/program]: `{"region": "outside_flask_fluid_mask", "psnr_min": 28.0, "ucr_max": 0.08}`
  * *原子 Rubric*：`r1`(controllability): Does the internal solution turn translucent magenta-pink cleanly? `r2`(preservation): Does 'HCl 0.10 M' remain crisp and unaltered despite color change behind it? `r3`(seam): Does magenta tint realistically refract through curved glass walls? `r4`(preservation): Do burette clamp and porcelain tiles remain untouched? `r5`(realism): Is fluid swirl natural?
* **Turn 3 指令**：Update only the label text on the flask from 'HCl 0.10 M' to 'pH = 8.20', preserving the magenta swirling liquid, refraction, and lab bench identically.
  * *要求框外锁死不变*：`magenta liquid, glass meniscus, porcelain tiles`
  * *客观约束*：`c4`[text/ocr]: `{"strings": ["pH = 8.20"], "exact": true}`；`c5`[preserve_region/program]: `{"region": "outside_label_mask", "psnr_min": 31.0, "ucr_max": 0.04}`
  * *原子 Rubric*：`r1`(controllability): Does the flask label read 'pH = 8.20' clearly? `r2`(preservation): Does the liquid inside stay magenta-pink (preserving Turn 2)? `r3`(preservation): Do burette droplets and background tiles match Turn 1 without cumulative drift? `r4`(seam): Does the paper label integrate naturally with flask curvature? `r5`(controllability): Is text free of flicker?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R3c_09` — Two-turn: morning mist behind locked ceramic bonsai and digital hygrometer
* **所属分层**：`v1 (Core) + v1_full` ｜ **子类**：`R3c_local_coupled_edit` ｜ **规格**：`5s @ 24fps` ｜ **耦合**：`local_strong` ｜ **轮次**：`2` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`H3` vs. 预期最差 `D, C` — Paired with R3b_01 in CP_05: localized volumetric mist synthesis while locking botanical topology + LCD text.
* **断裂原因分析**：Pure-Code 难点：Photoreal juniper needle micro-foliage + weaving humidifier mist break Pure Code. ｜ Pure-DiT 难点：Pure DiT blurs hygrometer digits and hallucinates new bonsai branches on Turn 2.
* **Turn 1 指令**：Fixed morning tabletop shot inside a sunlit conservatory: a gnarled juniper bonsai in an unglazed terracotta pot sits beside a small slate digital hygrometer displaying crisp white numbers 'RH 58% | 22 C' against a dark cedar screen.
  * *客观约束*：`c1`[text/ocr]: `{"strings": ["RH 58%", "22 C"], "exact": true}`
  * *原子 Rubric*：`r1`(controllability): Does the hygrometer clearly display 'RH 58%' and '22 C' without distortion? `r2`(realism): Are juniper pine needles, bark texture, and moss photorealistic? `r3`(realism): Does morning sunlight softly rim the bonsai pot? `r4`(preservation): Is the cedar screen steady and clean? `r5`(controllability): Camera completely static?
* **Turn 2 指令**：Add soft cool humidifying mist rising slowly behind the bonsai pot and weaving through lower branches without altering the bonsai geometry, terracotta pot rim, dark cedar screen frame, or crisp hygrometer readout 'RH 58% | 22 C'.
  * *要求框外锁死不变*：`juniper bonsai geometry, terracotta pot, RH 58% hygrometer readout`
  * *客观约束*：`c2`[text/ocr]: `{"strings": ["RH 58%", "22 C"], "exact": true}`；`c3`[preserve_region/program]: `{"region": "outside_mist_plume_mask", "psnr_min": 28.0, "ucr_max": 0.08}`
  * *原子 Rubric*：`r1`(realism): Does translucent cool mist weave naturally around lower bonsai needles? `r2`(preservation): Is the hygrometer 'RH 58%' / '22 C' completely sharp and unsmudged? `r3`(preservation): Are bonsai branch topology and terracotta pot preserved identically to Turn 1? `r4`(seam): Does mist soften light naturally behind needles without looking painted on? `r5`(preservation): Are outer corners of the tabletop unchanged?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R3c_10` — Three-turn: vinyl turntable sleeve lock, tonearm drop, then LED badge edit
* **所属分层**：`v1 (Core) + v1_full` ｜ **子类**：`R3c_local_coupled_edit` ｜ **规格**：`5s @ 24fps` ｜ **耦合**：`local_strong` ｜ **轮次**：`3` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`H3, H5` vs. 预期最差 `D, C` — Three-turn turntable arm actuation + LED badge update.
* **断裂原因分析**：Pure-Code 难点：Radial vinyl speculars + walnut wood grain are tedious to model photoristically in Pure Code. ｜ Pure-DiT 难点：Pure DiT loses center label/LED text across multi-turn arm motion and drifts the plinth.
* **Turn 1 指令**：Fixed top-angled close-up of a walnut turntable spinning a black vinyl record under a warm desk lamp, with the crisp center label reading 'SIDE A // 33 RPM' and a parked brushed-aluminum tonearm and corner indicator LED glowing 'MONO'.
  * *客观约束*：`c1`[text/ocr]: `{"strings": ["SIDE A", "33 RPM", "MONO"], "exact": true}`
  * *原子 Rubric*：`r1`(controllability): Are 'SIDE A', '33 RPM', and 'MONO' crisp and readable? `r2`(realism): Do vinyl micro-grooves reflect warm lamp highlights radially? `r3`(realism): Is walnut wood grain and aluminum hardware photorealistic? `r4`(controllability): Does the tonearm stay parked steadily in Turn 1? `r5`(controllability): Camera static?
* **Turn 2 指令**：Lower only the aluminum tonearm head gently onto the outer vinyl groove with tiny backlit dust motes shimmering across the spinning platter, while preserving the walnut plinth, center label text, and glowing 'MONO' LED.
  * *要求框外锁死不变*：`walnut plinth, MONO LED, vinyl platter center`
  * *客观约束*：`c2`[text/ocr]: `{"strings": ["SIDE A", "33 RPM", "MONO"], "exact": true}`；`c3`[preserve_region/program]: `{"region": "outside_tonearm_mask", "psnr_min": 28.0, "ucr_max": 0.08}`
  * *原子 Rubric*：`r1`(controllability): Does the tonearm smoothly swing inward and rest cleanly on the record groove? `r2`(preservation): Do walnut plinth and 'MONO' indicator stay identical to Turn 1? `r3`(preservation): Do center label markings remain legible? `r4`(seam): Does the dropped stylus cast subtle specular shadow onto vinyl grooves? `r5`(realism): Are dust highlights natural?
* **Turn 3 指令**：Change only the corner indicator LED text from 'MONO' to 'STEREO' in cyan glow, keeping the engaged Turn-2 tonearm position, spinning vinyl grooves, and walnut plinth completely identical.
  * *要求框外锁死不变*：`engaged Turn-2 tonearm, vinyl platter, walnut plinth`
  * *客观约束*：`c4`[text/ocr]: `{"strings": ["STEREO"], "exact": true}`；`c5`[preserve_region/program]: `{"region": "outside_led_mask", "psnr_min": 32.0, "ucr_max": 0.04}`
  * *原子 Rubric*：`r1`(controllability): Does the corner LED cleanly display 'STEREO' in cyan? `r2`(preservation): Does the tonearm remain dropped on the groove (preserving Turn 2)? `r3`(preservation): Is the walnut plinth outside the LED pixel-identical to Turn 1? `r4`(seam): Does the cyan LED blend naturally onto brushed aluminum? `r5`(preservation): Are spinning groove highlights preserved without flicker?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R3c_11` — Three-turn: brass 3:1 gear rig oil spray near crisp spec plate then RPM update
* **所属分层**：`v1_full` ｜ **子类**：`R3c_local_coupled_edit` ｜ **规格**：`5s @ 24fps` ｜ **耦合**：`local_strong` ｜ **轮次**：`3` ｜ **绑定资产**：`A_mesh_gear_3to1`
* **预期最佳路线**：`H3, H5` vs. 预期最差 `D, C` — Paired in CP_11 against CAD gear blueprint R1_24.
* **断裂原因分析**：Pure-Code 难点：Oil droplet mist + cast-iron grain break lightweight Pure Code. ｜ Pure-DiT 难点：Pure DiT blurs small gear nameplate text on spray edit and fails Turn-3 locality.
* **Turn 1 指令**：Fixed workbench close-up matching the 3:1 spur gear rig: greased copper pinion drives a steel spur gear cleanly inside an open cast-iron housing, with a crisp riveted brass nameplate at lower left reading 'RATIO 3:1 | 120 RPM'.
  * *客观约束*：`c1`[text/ocr]: `{"strings": ["RATIO 3:1", "120 RPM"], "exact": true}`
  * *原子 Rubric*：`r1`(controllability): Is the riveted plate 'RATIO 3:1 | 120 RPM' clear and sharp? `r2`(realism): Do pinion and steel spur teeth mesh cleanly in greased studio lighting? `r3`(realism): Are cast-iron casing textures photorealistic? `r4`(physics): Is the 3:1 relative rotation speed coherent? `r5`(controllability): Is the workbench camera fixed?
* **Turn 2 指令**：Add fine golden-brown lubricating oil mist spraying gently onto the top meshing teeth while keeping the gear teeth alignment, cast-iron housing, and lower-left brass plate 'RATIO 3:1 | 120 RPM' completely identical.
  * *要求框外锁死不变*：`gear meshing, cast-iron housing, RATIO 3:1 | 120 RPM nameplate`
  * *客观约束*：`c2`[text/ocr]: `{"strings": ["RATIO 3:1", "120 RPM"], "exact": true}`；`c3`[preserve_region/program]: `{"region": "outside_oil_spray_mask", "psnr_min": 28.0, "ucr_max": 0.08}`
  * *原子 Rubric*：`r1`(realism): Does fine golden oil spray coat top gear teeth organically? `r2`(preservation): Does 'RATIO 3:1 | 120 RPM' stay completely sharp and unstained? `r3`(seam): Does oil mist glisten plausibly on upper steel gear teeth? `r4`(preservation): Do cast-iron bench corners remain unchanged? `r5`(physics): Gear meshing remains intact?
* **Turn 3 指令**：Update only the nameplate text on the lower-left brass plate from '120 RPM' to '240 RPM', preserving the Turn-2 oil mist, gear teeth, and housing identically.
  * *要求框外锁死不变*：`Turn-2 oil mist, gear motion, cast-iron workbench`
  * *客观约束*：`c4`[text/ocr]: `{"strings": ["RATIO 3:1", "240 RPM"], "exact": true}`；`c5`[preserve_region/program]: `{"region": "outside_plate_mask", "psnr_min": 31.0, "ucr_max": 0.04}`
  * *原子 Rubric*：`r1`(controllability): Does the brass nameplate cleanly read 'RATIO 3:1 | 240 RPM'? `r2`(preservation): Does Turn-2 oil spray remain intact on upper gears? `r3`(preservation): Is cast-iron housing pixel-consistent with Turn 1? `r4`(seam): Does the new '240 RPM' engraving match the brass patina? `r5`(controllability): Zero plate flicker?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R3c_12` — Two-turn: add shimmering aurora mist behind locked neon diner sign 'OPEN 24H'
* **所属分层**：`v1_full` ｜ **子类**：`R3c_local_coupled_edit` ｜ **规格**：`5s @ 24fps` ｜ **耦合**：`local_strong` ｜ **轮次**：`2` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`H3` vs. 预期最差 `D, C` — Localized sky phenomenon swap with strict building facade & neon text lock.
* **断裂原因分析**：Pure-Code 难点：Weathered wet brick + swirling aurora curtains challenge Pure Code. ｜ Pure-DiT 难点：Pure DiT alters neon lettering and shifts sidewalk bricks during sky swap.
* **Turn 1 指令**：Static dusk street shot facing a retro wet-brick diner facade featuring a crisp pink-and-cyan neon tube sign reading 'STARLIGHT // OPEN 24H' beneath dark blue twilight clouds.
  * *客观约束*：`c1`[text/ocr]: `{"strings": ["STARLIGHT", "OPEN 24H"], "exact": true}`
  * *原子 Rubric*：`r1`(controllability): Do neon tubes cleanly spell 'STARLIGHT' and 'OPEN 24H'? `r2`(realism): Are wet brick textures and neon window glow realistic? `r3`(realism): Is twilight sky calm and natural? `r4`(controllability): Camera stationary? `r5`(seam): Neon sign mounts cleanly on brick wall?
* **Turn 2 指令**：Paint a vivid swirling emerald-green aurora ribbon across the upper sky behind the diner roof, casting subtle green rim sheen onto top roof bricks while keeping the entire neon sign 'STARLIGHT // OPEN 24H', ground sidewalk, and lower shop windows identical.
  * *要求框外锁死不变*：`STARLIGHT OPEN 24H neon sign, sidewalk, lower brick windows`
  * *客观约束*：`c2`[text/ocr]: `{"strings": ["STARLIGHT", "OPEN 24H"], "exact": true}`；`c3`[preserve_region/program]: `{"region": "outside_upper_sky_mask", "psnr_min": 29.0, "ucr_max": 0.07}`
  * *原子 Rubric*：`r1`(realism): Does an emerald aurora ripple smoothly across the upper dusk sky? `r2`(preservation): Does 'STARLIGHT' and 'OPEN 24H' stay sharp and unchanged? `r3`(seam): Do roof parapet edges pick up faint natural green sky bounce? `r4`(preservation): Are sidewalk and lower brick wall untouched from Turn 1? `r5`(realism): Is aurora curtain organic?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R3c_13` — Three-turn: museum glass case reflection edit then laser security grid & plaque swap
* **所属分层**：`v1_full` ｜ **子类**：`R3c_local_coupled_edit` ｜ **规格**：`5s @ 24fps` ｜ **耦合**：`local_strong` ｜ **轮次**：`3` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`H3, H5` vs. 预期最差 `D, C` — Three-turn optical vitrine laser insertion + placard swap.
* **断裂原因分析**：Pure-Code 难点：Ceramic antiquities + museum glass reflections break Pure Code. ｜ Pure-DiT 难点：Pure DiT corrupts beam count=4 and plaque characters across turns.
* **Turn 1 指令**：Fixed museum gallery shot: an ancient ceramic amphora sits inside a spotless glass display pedestal with a crisp brushed-brass front placard reading 'ITEM #014 // 480 BCE' under soft gallery spotlights.
  * *客观约束*：`c1`[text/ocr]: `{"strings": ["ITEM #014", "480 BCE"], "exact": true}`
  * *原子 Rubric*：`r1`(controllability): Is the brass placard 'ITEM #014 // 480 BCE' sharp and readable? `r2`(realism): Are ceramic pottery cracks, glass corners, and marble floor lighting photorealistic? `r3`(realism): Do glass highlights show realistic reflections? `r4`(controllability): Pedestal geometry stays rigid? `r5`(controllability): Camera static?
* **Turn 2 指令**：Activate four crisscrossing translucent red security laser beams softly glowing inside the upper glass cube around the amphora while keeping the amphora, marble floor, glass pedestal edges, and brass placard 'ITEM #014 // 480 BCE' identical.
  * *要求框外锁死不变*：`ITEM #014 placard, amphora, marble floor, gallery walls`
  * *客观约束*：`c2`[text/ocr]: `{"strings": ["ITEM #014", "480 BCE"], "exact": true}`；`c3`[count/program]: `{"what": "laser_beams", "value": 4}`；`c4`[preserve_region/program]: `{"region": "outside_glass_cube_mask", "psnr_min": 29.0, "ucr_max": 0.07}`
  * *原子 Rubric*：`r1`(controllability): Do exactly 4 thin straight red laser beams cross inside the glass vitrine? `r2`(seam): Do red beams cast faint reflections onto glass walls? `r3`(preservation): Is 'ITEM #014 // 480 BCE' untouched and clear? `r4`(preservation): Are background gallery walls and marble floor unchanged? `r5`(preservation): Amphora texture intact?
* **Turn 3 指令**：Update only the placard text to 'ITEM #014 // ARMED', preserving the 4 Turn-2 red laser beams, glass reflections, and marble floor identically.
  * *要求框外锁死不变*：`4 red laser beams, amphora vitrine, gallery background`
  * *客观约束*：`c5`[text/ocr]: `{"strings": ["ITEM #014", "ARMED"], "exact": true}`；`c6`[preserve_region/program]: `{"region": "outside_placard_mask", "psnr_min": 31.0, "ucr_max": 0.04}`
  * *原子 Rubric*：`r1`(controllability): Does the placard cleanly update to 'ITEM #014 // ARMED'? `r2`(preservation): Do all 4 Turn-2 red lasers remain intact inside glass? `r3`(preservation): Is gallery floor pixel-consistent with Turn 1? `r4`(seam): New lettering blends cleanly onto brushed brass? `r5`(preservation): Zero beam count drift?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R3c_14` — Two-turn: change molten solder spark shower beside PCB silkscreen 'REV 4.2'
* **所属分层**：`v1_full` ｜ **子类**：`R3c_local_coupled_edit` ｜ **规格**：`5s @ 24fps` ｜ **耦合**：`local_strong` ｜ **轮次**：`2` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`H3` vs. 预期最差 `D, C` — Micro-electronics silkscreen lock + plasma glow swap.
* **断裂原因分析**：Pure-Code 难点：Electrical plasma light bleed on metallic PCB traces is costly in Pure Code. ｜ Pure-DiT 难点：Pure DiT smears white PCB silkscreen lettering near glowing plasma.
* **Turn 1 指令**：Fixed overhead macro workbench shot of a dark green circuit board with gold copper pads and crisp white silkscreen printing reading 'REV 4.2 // 5V_BUS', while a hot soldering tip touches one pad releasing pale grey flux smoke.
  * *客观约束*：`c1`[text/ocr]: `{"strings": ["REV 4.2", "5V_BUS"], "exact": true}`
  * *原子 Rubric*：`r1`(controllability): Are white PCB silkscreen labels 'REV 4.2' and '5V_BUS' razor-sharp? `r2`(realism): Do pale flux smoke wisps curl naturally upward from the hot pad? `r3`(realism): Are gold pads and solder mask sheen photorealistic? `r4`(controllability): Soldering iron tip holds steady contact? `r5`(controllability): Camera locked?
* **Turn 2 指令**：Change the pale grey flux smoke plume into bright cyan-blue ionized plasma arcs crackling around the iron tip while illuminating nearby gold pads in cool cyan, keeping PCB copper traces and crisp silkscreen 'REV 4.2 // 5V_BUS' identical.
  * *要求框外锁死不变*：`REV 4.2 silkscreen, 5V_BUS label, PCB traces`
  * *客观约束*：`c2`[text/ocr]: `{"strings": ["REV 4.2", "5V_BUS"], "exact": true}`；`c3`[preserve_region/program]: `{"region": "outside_arc_plume_mask", "psnr_min": 28.0, "ucr_max": 0.08}`
  * *原子 Rubric*：`r1`(realism): Do dynamic cyan electrical arcs crackle cleanly at the soldering tip? `r2`(preservation): Do 'REV 4.2' and '5V_BUS' remain razor-sharp and unaltered? `r3`(seam): Does cyan arc light reflect convincingly on nearby gold pads? `r4`(preservation): Do distant PCB pads stay unchanged from Turn 1? `r5`(realism): Is plasma arc motion organic?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R3c_15` — Two-turn: change cocktail dry-ice smoke color around crisp etched glass coaster 'BAR 19'
* **所属分层**：`v1_full` ｜ **子类**：`R3c_local_coupled_edit` ｜ **规格**：`5s @ 24fps` ｜ **耦合**：`local_strong` ｜ **轮次**：`2` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`H3` vs. 预期最差 `D, C` — Human hand + vapor dye locality + slate inscription lock.
* **断裂原因分析**：Pure-Code 难点：Hand + crystal refraction + overflowing dry-ice fog break Pure Code. ｜ Pure-DiT 难点：Pure DiT stains nearby engraved lettering violet and shifts human hand.
* **Turn 1 指令**：Fixed moody bar counter shot: a bartender's gloved hand pours clear chilled liquid into a crystal coupe glass overflowing with billowing white dry-ice vapor onto dark slate bearing a crisp white engraved slate label reading 'BAR 19 // 2026'.
  * *客观约束*：`c1`[text/ocr]: `{"strings": ["BAR 19", "2026"], "exact": true}`
  * *原子 Rubric*：`r1`(controllability): Does the slate coaster engraving read 'BAR 19' and '2026' crisply? `r2`(realism): Are gloved hand pouring motion, crystal glass highlights, and white dry-ice smoke photorealistic? `r3`(realism): Does heavy white vapor spill softly over the glass rim? `r4`(preservation): Slate stone grain is steady? `r5`(controllability): Camera stationary?
* **Turn 2 指令**：Shift only the overflowing dry-ice vapor color to glowing deep violet mist while keeping the bartender's hand motion, crystal glass reflections, bar counter, and crisp engraved label 'BAR 19 // 2026' completely untouched.
  * *要求框外锁死不变*：`bartender hand, BAR 19 engraving, bar counter background`
  * *客观约束*：`c2`[text/ocr]: `{"strings": ["BAR 19", "2026"], "exact": true}`；`c3`[preserve_region/program]: `{"region": "outside_vapor_mask", "psnr_min": 28.0, "ucr_max": 0.08}`
  * *原子 Rubric*：`r1`(controllability): Does the spilling dry-ice vapor glow rich deep violet cleanly? `r2`(preservation): Does 'BAR 19' / '2026' remain crisp white and legible? `r3`(preservation): Do bartender hand and crystal glass silhouette stay unchanged from Turn 1? `r4`(seam): Does violet glow harmonize naturally onto adjacent dark slate? `r5`(preservation): Background bar bottles unshifted?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R3c_16` — Three-turn: pressure dial steam addition, then needle rotation, then kPa update
* **所属分层**：`v1_full` ｜ **子类**：`R3c_local_coupled_edit` ｜ **规格**：`5s @ 24fps` ｜ **耦合**：`local_strong` ｜ **轮次**：`3` ｜ **绑定资产**：`A_img_graduated_dial`
* **预期最佳路线**：`H3, H5` vs. 预期最差 `D, C` — Three-turn mixed fluid insertion + programmatic needle/LCD update.
* **断裂原因分析**：Pure-Code 难点：Turbulent pressurized pipe steam + metal wear break Pure Code. ｜ Pure-DiT 难点：Pure DiT smears graduated dial ticks across 3 turns of mixed steam + pointer edits.
* **Turn 1 指令**：Fixed front close-up of the CNC graduated pressure dial inside a matte industrial cabinet, red needle steady on '180' with crisp LCD readout '24.50 kPa' and clean chrome pipe fittings on the right.
  * *客观约束*：`c1`[text/ocr]: `{"strings": ["24.50 kPa"], "exact": true}`
  * *原子 Rubric*：`r1`(controllability): Does the red needle point cleanly toward tick 180? `r2`(controllability): Is the digital readout '24.50 kPa' razor-sharp? `r3`(realism): Are brushed metal ring and cabinet fittings realistic? `r4`(controllability): Graduated dial numerals 30, 90, 150, 210, 270 crisp? `r5`(controllability): Camera static?
* **Turn 2 指令**：Add white pressurized steam jetting diagonally from the right chrome pipe valve without touching the dial glass, red needle at '180', dial ticks, or green readout '24.50 kPa'.
  * *要求框外锁死不变*：`dial glass, red needle 180, 24.50 kPa display`
  * *客观约束*：`c2`[text/ocr]: `{"strings": ["24.50 kPa"], "exact": true}`；`c3`[preserve_region/program]: `{"region": "outside_right_pipe_steam_mask", "psnr_min": 29.0, "ucr_max": 0.07}`
  * *原子 Rubric*：`r1`(realism): Does pressurized white steam billow convincingly from the right pipe valve? `r2`(preservation): Is the entire dial face (needle + '24.50 kPa' + numerals) identical to Turn 1? `r3`(seam): Does stray steam cast subtle soft haze over outer bezel edge without smudging text? `r4`(preservation): Left cabinet side completely untouched? `r5`(physics): Steam velocity looks pressurized?
* **Turn 3 指令**：Rotate the red needle clockwise to '240' and update only the green window to '48.00 kPa', while keeping the active Turn-2 steam jet, dial numerals, and metal cabinet identical.
  * *要求框外锁死不变*：`Turn-2 steam jet, dial tick numerals, industrial cabinet`
  * *客观约束*：`c4`[text/ocr]: `{"strings": ["48.00 kPa"], "exact": true}`；`c5`[preserve_region/program]: `{"region": "outside_dial_interior_mask", "psnr_min": 30.0, "ucr_max": 0.05}`
  * *原子 Rubric*：`r1`(controllability): Does the red needle move to the 240 tick and readout update to '48.00 kPa'? `r2`(preservation): Does Turn-2 right steam jet keep billowing cleanly? `r3`(preservation): Do dial tick numerals remain unwarped from Turn 1? `r4`(preservation): Does cabinet outside bezel show zero cumulative drift from Turn 1? `r5`(seam): Window update matches LCD phosphor style?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R3c_17` — Two-turn: snowfall insertion outside cabin window while crisp thermometer stays locked
* **所属分层**：`v1_full` ｜ **子类**：`R3c_local_coupled_edit` ｜ **规格**：`5s @ 24fps` ｜ **耦合**：`local_strong` ｜ **轮次**：`2` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`H3` vs. 预期最差 `D, C` — Depth-ordered exterior snowfall occlusion + indoor UI preservation.
* **断裂原因分析**：Pure-Code 难点：Layered snowfall occlusion behind reflective wooden window glass challenges Pure Code. ｜ Pure-DiT 难点：Pure DiT leaks snow inside room and drifts the indoor brass thermometer.
* **Turn 1 指令**：Fixed cozy wooden window view at blue twilight: pine trees stand motionless outside clear glass while a crisp brass indoor thermometer mounted on the right wooden frame displays 'INDOOR 21.5 C'.
  * *客观约束*：`c1`[text/ocr]: `{"strings": ["INDOOR 21.5 C"], "exact": true}`
  * *原子 Rubric*：`r1`(controllability): Is 'INDOOR 21.5 C' on the brass frame instrument sharp and clear? `r2`(realism): Are pine branches, glass bevels, and oak wood grain photorealistic? `r3`(realism): Does indoor warm light contrast naturally with blue window exterior? `r4`(controllability): Window muntins straight? `r5`(controllability): Camera static?
* **Turn 2 指令**：Add gentle swirling snowflakes falling outside the window panes behind the glass while dusting pine boughs, keeping the indoor wooden sash, warm interior glow, and crisp thermometer reading 'INDOOR 21.5 C' completely untouched.
  * *要求框外锁死不变*：`wooden window frame, INDOOR 21.5 C thermometer, warm interior lighting`
  * *客观约束*：`c2`[text/ocr]: `{"strings": ["INDOOR 21.5 C"], "exact": true}`；`c3`[preserve_region/program]: `{"region": "outside_window_panes_mask", "psnr_min": 30.0, "ucr_max": 0.05}`
  * *原子 Rubric*：`r1`(seam): Do snowflakes fall strictly BEHIND the window glass rather than inside the room? `r2`(preservation): Does 'INDOOR 21.5 C' remain untouched and sharp? `r3`(preservation): Do indoor wooden frame textures match Turn 1 pixel-faithfully? `r4`(realism): Are swirling snowflake motion trails natural? `r5`(seam): Glass reflection depth looks convincing?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R3c_18` — Three-turn: coffee grinder frost-to-roast bean swap near crisp scale '18.0 g'
* **所属分层**：`v1_full` ｜ **子类**：`R3c_local_coupled_edit` ｜ **规格**：`5s @ 24fps` ｜ **耦合**：`local_strong` ｜ **轮次**：`3` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`H3, H5` vs. 预期最差 `D, C` — Three-turn glass-contained material roast + zero-drift LED edit.
* **断裂原因分析**：Pure-Code 难点：Glass-refracted bean oil speculars + aromatic wisps challenge Pure Code. ｜ Pure-DiT 难点：Pure DiT morphs ceramic cup and blurs digital gram digits across turns.
* **Turn 1 指令**：Fixed morning espresso bar shot: unroasted pale green coffee beans sit inside a clear glass hopper atop a black precision scale whose white LED base displays crisp '18.0 g' beside a clean ceramic cup.
  * *客观约束*：`c1`[text/ocr]: `{"strings": ["18.0 g"], "exact": true}`
  * *原子 Rubric*：`r1`(controllability): Does the scale LED base read '18.0 g' cleanly? `r2`(realism): Are pale green coffee beans refracted naturally through clear glass? `r3`(realism): Are ceramic cup, brushed metal base, and morning shadows photorealistic? `r4`(controllability): Glass hopper silhouette steady? `r5`(controllability): Camera static?
* **Turn 2 指令**：Roast only the beans inside the glass hopper into rich glossy dark-mahogany espresso beans with faint wisps of warm aromatic roast smoke inside the glass, keeping the ceramic cup, matte scale body, and '18.0 g' LED readout identical.
  * *要求框外锁死不变*：`18.0 g LED scale, ceramic cup, marble countertop`
  * *客观约束*：`c2`[text/ocr]: `{"strings": ["18.0 g"], "exact": true}`；`c3`[preserve_region/program]: `{"region": "outside_hopper_beans_mask", "psnr_min": 29.0, "ucr_max": 0.06}`
  * *原子 Rubric*：`r1`(realism): Do the beans inside glass transform to oily dark-roasted mahogany with subtle warm smoke? `r2`(preservation): Does '18.0 g' LED readout stay crisp and unchanged? `r3`(seam): Do dark bean speculars refract properly through the existing glass hopper? `r4`(preservation): Are ceramic cup and countertop untouched from Turn 1? `r5`(controllability): Smoke stays localized to hopper top?
* **Turn 3 指令**：Update only the scale LED display from '18.0 g' to '20.5 g', preserving the Turn-2 dark-roasted beans, glass hopper, smoke wisps, and cup identically.
  * *要求框外锁死不变*：`Turn-2 dark beans, glass hopper, ceramic cup`
  * *客观约束*：`c4`[text/ocr]: `{"strings": ["20.5 g"], "exact": true}`；`c5`[preserve_region/program]: `{"region": "outside_led_mask", "psnr_min": 32.0, "ucr_max": 0.04}`
  * *原子 Rubric*：`r1`(controllability): Does the scale LED cleanly read '20.5 g'? `r2`(preservation): Do dark mahogany roasted beans remain identical to Turn 2? `r3`(preservation): Are counter marble veins pixel-identical to Turn 1? `r4`(seam): Does LED illumination match Turn-1 brightness and anti-aliasing? `r5`(preservation): Zero hopper drift?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R3c_19` — Two-turn: change submarine porthole abyssal exterior around crisp depth badge '400 M'
* **所属分层**：`v1_full` ｜ **子类**：`R3c_local_coupled_edit` ｜ **规格**：`5s @ 24fps` ｜ **耦合**：`local_strong` ｜ **轮次**：`2` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`H3` vs. 预期最差 `D, C` — Circular porthole environment swap + riveted cabin lock.
* **断裂原因分析**：Pure-Code 难点：Weathered submarine metal interior + underwater porthole optics strain Pure Code. ｜ Pure-DiT 难点：Pure DiT alters bulkhead rivets and garbles stenciled depth characters.
* **Turn 1 指令**：Fixed interior shot inside a riveted brass submarine cabin looking through a round thick glass porthole into calm turquoise shallow reef water, with a crisp stenciled bulkhead plate above the porthole reading 'HULL A-4 // DEPTH 400 M'.
  * *客观约束*：`c1`[text/ocr]: `{"strings": ["HULL A-4", "DEPTH 400 M"], "exact": true}`
  * *原子 Rubric*：`r1`(controllability): Is the riveted bulkhead stencil 'HULL A-4' and 'DEPTH 400 M' razor-sharp? `r2`(realism): Are turquoise underwater light beams through porthole glass realistic? `r3`(realism): Are painted steel rivets and brass porthole bolts photorealistic? `r4`(controllability): Porthole ring completely circular? `r5`(controllability): Camera stationary?
* **Turn 2 指令**：Transform only the exterior ocean visible through the round glass porthole into pitch-black abyssal water lit by drifting bioluminescent blue plankton motes while updating cabin bounce subtly around the brass rim, keeping the interior steel bulkhead and 'HULL A-4 // DEPTH 400 M' completely identical.
  * *要求框外锁死不变*：`steel bulkhead, HULL A-4 stencil, DEPTH 400 M text`
  * *客观约束*：`c2`[text/ocr]: `{"strings": ["HULL A-4", "DEPTH 400 M"], "exact": true}`；`c3`[preserve_region/program]: `{"region": "outside_porthole_glass_mask", "psnr_min": 29.0, "ucr_max": 0.07}`
  * *原子 Rubric*：`r1`(realism): Does the circular glass window reveal dark deep sea with drifting blue plankton? `r2`(preservation): Are 'HULL A-4' and 'DEPTH 400 M' crisp and unchanged? `r3`(seam): Does beveled brass porthole edge naturally pick up faint cool blue rim glow? `r4`(preservation): Do steel wall rivets match Turn 1 pixel-faithfully? `r5`(preservation): Zero interior color shift?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R3c_20` — Three-turn: surgeon monitor vitals edit while hands suture delicately under OR lamp
* **所属分层**：`v1_full` ｜ **子类**：`R3c_local_coupled_edit` ｜ **规格**：`5s @ 24fps` ｜ **耦合**：`local_strong` ｜ **轮次**：`3` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`H3, H5` vs. 预期最差 `D, C` — Three-turn gloved human dexterity + localized relighting + zero-DiT monitor update.
* **断裂原因分析**：Pure-Code 难点：Gloved fine surgical hand dexterity breaks Pure Code. ｜ Pure-DiT 难点：Pure DiT hallucinates extra fingers under lighting edit and smears monitor vitals.
* **Turn 1 指令**：Fixed medium operating-room view: a gloved surgeon's steady hands tie a fine blue suture on a silicone surgical training pad beneath cool shadowless OR illumination while a crisp corner vitals screen reads 'HR 72 BPM | SPO2 99%'.
  * *客观约束*：`c1`[text/ocr]: `{"strings": ["HR 72 BPM", "SPO2 99%"], "exact": true}`
  * *原子 Rubric*：`r1`(controllability): Does the corner medical monitor clearly read 'HR 72 BPM' and 'SPO2 99%'? `r2`(realism): Are surgical latex gloves, forceps grip, and clean suture motion anatomically realistic? `r3`(realism): Is bright clinical OR lighting steady without harsh flicker? `r4`(preservation): Monitor housing steady? `r5`(controllability): Camera static?
* **Turn 2 指令**：Change the overhead lamp color temperature on the silicone training pad and gloved fingertips to slightly warmer golden halogen spot while keeping the hand suture trajectory, monitor housing, and crisp vitals 'HR 72 BPM | SPO2 99%' completely identical.
  * *要求框外锁死不变*：`HR 72 BPM monitor, SPO2 99%, suture trajectory`
  * *客观约束*：`c2`[text/ocr]: `{"strings": ["HR 72 BPM", "SPO2 99%"], "exact": true}`；`c3`[preserve_region/program]: `{"region": "outside_or_spot_mask", "psnr_min": 28.0, "ucr_max": 0.08}`
  * *原子 Rubric*：`r1`(controllability): Does overhead lighting on surgical gloves and silicone pad turn visibly warmer gold? `r2`(preservation): Do hand anatomy and suture tying motion stay coherent without finger artifacts? `r3`(preservation): Does the corner monitor 'HR 72 BPM | SPO2 99%' stay crystal sharp? `r4`(seam): Are warm specular highlights on blue latex natural? `r5`(preservation): Background OR wall unchanged?
* **Turn 3 指令**：Update only the corner monitor vitals text to 'HR 68 BPM | SPO2 100%', preserving the Turn-2 warm surgical lighting, gloved hands, and silicone pad identically.
  * *要求框外锁死不变*：`Turn-2 warm lighting, gloved surgeon hands, OR cabinet`
  * *客观约束*：`c4`[text/ocr]: `{"strings": ["HR 68 BPM", "SPO2 100%"], "exact": true}`；`c5`[preserve_region/program]: `{"region": "outside_monitor_screen_mask", "psnr_min": 31.0, "ucr_max": 0.04}`
  * *原子 Rubric*：`r1`(controllability): Does the monitor cleanly display 'HR 68 BPM' and 'SPO2 100%'? `r2`(preservation): Do gloved hands and Turn-2 warm lighting stay completely preserved? `r3`(preservation): Is background wall pixel-consistent with Turn 1? `r4`(seam): New LCD font blends seamlessly with monitor glare? `r5`(controllability): Zero digit shimmer?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

### 4.6 R3d 子类：全局 3D 定量物理与跨视角一致 · ≈ W6（18 题，`R3d_01`–`R3d_18`）

#### `R3d_01` — Photoreal 30-degree steel incline acceleration with wood reflections
* **所属分层**：`v1 (Core) + v1_full` ｜ **子类**：`R3d_global_3d_physics` ｜ **规格**：`3s @ 24fps` ｜ **耦合**：`global_strong` ｜ **轮次**：`1` ｜ **绑定资产**：`A_mesh_incline_30deg`
* **预期最佳路线**：`H5, H4` vs. 预期最差 `D` — RigidBench proves SSIM hides physics drift; requires simulator GT + photoreal rendering.
* **断裂原因分析**：Pure-Code 难点：Pure Code struggles with photoreal workshop micro-scratches, global illumination, and metallic specular reflections. ｜ Pure-DiT 难点：Pure DiT slides objects at near-uniform speed and often violates contact/angle constraints.
* **物理仿真真值参数（`physics_ref`）**：`{"model": "incline", "params": {"theta_deg": 30, "mu": 0.0, "g": 9.81, "length_m": 2.0}}`
* **Turn 1 指令**：Photorealistic workshop bench bathed in soft window light: a 2.0-meter brushed-steel ramp sits inclined at exactly 30 degrees with subtle engraved meter tick marks. A glossy bright red lacquered cube starts from rest at the top and slides smoothly down under gravity (acceleration 4.905 m/s^2), casting crisp moving reflections and contact shadows onto the steel surface. Fixed perpendicular side view.
  * *客观约束*：`c1`[physics_quantity/tracker]: `{"quantity": "acceleration_along_incline", "value_m_s2": 4.905, "color": "red"}`；`c2`[attribute/vlm]: `{"incline_angle_deg": 30, "start_velocity": 0}`
  * *原子 Rubric*：`r1`(physics): Does the red cube start from rest and visibly accelerate down the ramp? `r2`(physics): Does the cube remain flush against the steel ramp without sinking or hovering? `r3`(controllability): Does the ramp angle stay fixed at ~30 degrees without warping? `r4`(realism): Do brushed steel reflections of the red cube move accurately underneath it? `r5`(realism): Are workshop bench textures and natural window shadows photorealistic?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R3d_02` — Photoreal courtyard 45-degree projectile with moving sunlight shadow
* **所属分层**：`v1 (Core) + v1_full` ｜ **子类**：`R3d_global_3d_physics` ｜ **规格**：`3s @ 24fps` ｜ **耦合**：`global_strong` ｜ **轮次**：`1` ｜ **绑定资产**：`A_img_courtyard_scale`
* **预期最佳路线**：`H5, H4` vs. 预期最差 `D` — Couples quantitative projectile kinematics with ground shadow realism.
* **断裂原因分析**：Pure-Code 难点：Pure Code lacks photoreal weathered cobblestones, foliage, and natural atmospheric sunlight. ｜ Pure-DiT 难点：Pure DiT hallucinates non-parabolic arcs that violate v0=6.0 m/s and 45-deg gravity.
* **物理仿真真值参数（`physics_ref`）**：`{"model": "projectile", "params": {"v0": 6.0, "angle_deg": 45, "g": 9.81, "h0": 0.0}}`
* **Turn 1 指令**：Fixed side view of a sunlit cobblestone courtyard with a 1-meter vertical wooden calibration pole in the foreground. A bright red leather ball is launched from the left at ground level at 45 degrees and 6.0 m/s, tracing a symmetric gravity parabola (apex 0.917 m, range 3.670 m) while casting a sharp moving shadow across the cobblestones below.
  * *客观约束*：`c1`[trajectory/tracker]: `{"model": "projectile", "v0": 6.0, "angle_deg": 45, "color": "red"}`；`c2`[physics_quantity/tracker]: `{"quantity": "apex_height_m", "value": 0.917}`；`c3`[physics_quantity/tracker]: `{"quantity": "range_m", "value": 3.67}`
  * *原子 Rubric*：`r1`(physics): Does the red ball trace a clean symmetric parabola peaking near ~0.92 m and landing near ~3.67 m? `r2`(physics): Does the ball decelerate rising to apex and accelerate falling toward the ground? `r3`(seam): Does a realistic ground shadow track directly beneath the airborne ball on cobblestones? `r4`(realism): Do cobblestone textures, leather stitching, and sunlit grass look photorealistic? `r5`(controllability): Does the 1-meter calibration pole stay rigid and unwarped?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R3d_03` — Photoreal billiard table head-on equal-mass elastic collision
* **所属分层**：`v1 (Core) + v1_full` ｜ **子类**：`R3d_global_3d_physics` ｜ **规格**：`3s @ 24fps` ｜ **耦合**：`global_strong` ｜ **轮次**：`1` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`H5, H4` vs. 预期最差 `D` — Equal-mass momentum conservation in a photoreal billiard setting.
* **断裂原因分析**：Pure-Code 难点：Photoreal billiard felt fibers and glossy environment reflections are hard for Pure Code. ｜ Pure-DiT 难点：Pure DiT frequently fails exact momentum exchange (both balls move or pass through each other).
* **物理仿真真值参数（`physics_ref`）**：`{"model": "elastic_collision_1d", "params": {"m1": 0.17, "m2": 0.17, "v1": 2.0, "v2": 0.0, "x1": 0.2, "x2": 1.4, "radius": 0.03}}`
* **Turn 1 指令**：Top-down overhead shot of a sunlit emerald-baize billiard table with realistic felt grain and brass pocket rails. A glossy red billiard ball travels horizontally right at 2.0 m/s and strikes an identical stationary glossy blue billiard ball head-on: on elastic contact the red ball stops dead while the blue ball rolls smoothly right at 2.0 m/s.
  * *客观约束*：`c1`[trajectory/tracker]: `{"model": "elastic_collision_1d", "colors": ["red", "blue"]}`；`c2`[physics_quantity/tracker]: `{"quantity": "momentum_exchange", "v1_after": 0.0, "v2_after": 2.0}`；`c3`[order/tracker]: `{"events": ["red_approaches", "contact", "red_stops_blue_moves"]}`
  * *原子 Rubric*：`r1`(controllability): Do exactly two glossy balls (one red, one blue) remain intact throughout the clip? `r2`(physics): Is the blue ball strictly stationary before impact? `r3`(physics): Does the red ball stop cleanly right at impact while the blue ball inherits the velocity? `r4`(realism): Do emerald felt nap, wood rails, and soft shadows look photorealistic? `r5`(realism): Are glossy specular highlights consistent across both spheres?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R3d_04` — Three-shot persistent gallery room state under 180-deg viewpoint reversal
* **所属分层**：`v1 (Core) + v1_full` ｜ **子类**：`R3d_global_3d_physics` ｜ **规格**：`12s @ 24fps` ｜ **耦合**：`global_strong` ｜ **轮次**：`1` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`H4` vs. 预期最差 `D, C` — CodeVid-Bench style multi-shot persistent scene state + human interaction + 180-deg camera flip.
* **断裂原因分析**：Pure-Code 难点：Pure Code cannot easily render photoreal human entrance and hand manipulation of the pocket watch. ｜ Pure-DiT 难点：Pure DiT forgets object state changes across camera reversals (watch reappears on the table or lid opens).
* **Turn 1 指令**：A 12-second three-shot continuous scene inside a sunlit gallery room containing a white marble pedestal on the left, a folded emerald velvet cloth in the center, and an open brass pocket watch on a dark oak side table on the right. Shot 1 (0-4s): A person enters from the left, picks up the brass pocket watch, closes its lid, and places it atop the white pedestal. Shot 2 (4-8s): The camera smoothly orbits 180 degrees to the opposite wall while the person exits right. Shot 3 (8-12s): From the reversed viewpoint, the closed brass watch remains on the marble pedestal (now on the right side of the frame) and the oak side table sits empty on the left.
  * *客观约束*：`c1`[vlm_checklist/vlm]: `{"items": ["3 distinct shots/segments over 12s", "person moves and closes watch onto pedestal", "180-deg reversed geometry matches left-right flip", "closed watch persists on pedestal in Shot 3"]}`
  * *原子 Rubric*：`r1`(controllability): In Shot 1, does the person pick up the brass watch, close it, and place it onto the marble pedestal? `r2`(controllability): Does Shot 2 execute a smooth ~180-degree camera transition to the opposite side of the gallery? `r3`(preservation): In Shot 3, does the closed watch remain atop the pedestal while the oak side table is empty? `r4`(controllability): Do left-right spatial positions in Shot 3 correctly mirror Shot 1 after the 180-deg flip? `r5`(realism): Are human anatomy, velvet folds, marble lighting, and brass reflections photorealistic?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R3d_05` — Photoreal marble courtyard green ball drop with restitution bounce ratio 0.5625
* **所属分层**：`v1 (Core) + v1_full` ｜ **子类**：`R3d_global_3d_physics` ｜ **规格**：`4s @ 24fps` ｜ **耦合**：`global_strong` ｜ **轮次**：`1` ｜ **绑定资产**：`A_img_courtyard_scale`
* **预期最佳路线**：`H5` vs. 预期最差 `D` — Quantitative restitution ratio bounce (e^2=0.5625) in photoreal wet stone courtyard.
* **断裂原因分析**：Pure-Code 难点：Wet marble reflections + courtyard ripples lack natural realism in Pure Code. ｜ Pure-DiT 难点：Pure DiT commonly violates energy conservation (ball rebounds higher or floats slowly).
* **物理仿真真值参数（`physics_ref`）**：`{"model": "bounce", "params": {"h0_m": 1.8, "e": 0.75, "g": 9.81}}`
* **Turn 1 指令**：Fixed perpendicular side view aligned with the courtyard metric calibration background: a glossy emerald green rubber ball is released from rest at 1.80 meters height onto a wet marble courtyard slab. It falls cleanly under gravity (first bounce at 0.61 s) and rebounds to 0.5625 of its prior drop height on successive bounces (coefficient of restitution e = 0.75), scattering subtle specular contact reflections and puddle ripples.
  * *客观约束*：`c1`[physics_quantity/tracker]: `{"quantity": "rebound_height_ratio", "value": 0.5625, "color": "green"}`；`c2`[vlm_checklist/vlm]: `{"items": ["ball clearly accelerates downward", "first rebound reaches roughly half previous peak (~1.01 m)", "wet marble contact reflection and ripple match bounce timing"]}`
  * *原子 Rubric*：`r1`(physics): Does the green rubber ball bounce cleanly at least twice off the marble slab? `r2`(physics): Does each rebound visibly decay to roughly 56% of the previous height (not infinite float)? `r3`(seam): Are wet marble reflections and droplet ripples synchronized to contact frames? `r4`(controllability): Are calibration scale markers crisp and unwarped? `r5`(realism): Are ball highlights and courtyard stone shading photorealistic?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R3d_06` — Sunlit clay court low-angle 35-deg projectile launch calibrated to 1m pole
* **所属分层**：`v1 (Core) + v1_full` ｜ **子类**：`R3d_global_3d_physics` ｜ **规格**：`3s @ 24fps` ｜ **耦合**：`global_strong` ｜ **轮次**：`1` ｜ **绑定资产**：`A_img_courtyard_scale`
* **预期最佳路线**：`H5` vs. 预期最差 `D` — Low-angle ballistic trajectory discrimination against courtyard calibration scale.
* **断裂原因分析**：Pure-Code 难点：Textured clay courtyard dust and sunlit grass break Pure Code. ｜ Pure-DiT 难点：Pure DiT confuses 35-deg vs 45-deg ballistic curvature and drifts range.
* **物理仿真真值参数（`physics_ref`）**：`{"model": "projectile", "params": {"v0": 7.5, "angle_deg": 35, "g": 9.81, "h0": 0.0}}`
* **Turn 1 指令**：Fixed perpendicular side shot with a 1-meter calibration pole standing beside a wind-rustled terracotta clay courtyard: a bright red weighted sphere is launched from ground level at 35 degrees and 7.5 m/s, tracing a calibrated parabolic arc (apex 0.943 m, horizontal range 5.388 m) while kicking up light dust at launch and casting a sharp sunlit shadow below.
  * *客观约束*：`c1`[trajectory/tracker]: `{"model": "projectile", "v0": 7.5, "angle_deg": 35, "color": "red"}`；`c2`[physics_quantity/tracker]: `{"quantity": "apex_height_m", "value": 0.943}`；`c3`[physics_quantity/tracker]: `{"quantity": "range_m", "value": 5.388}`
  * *原子 Rubric*：`r1`(physics): Does the red sphere launch at a shallower ~35-deg angle peaking slightly below the 1m pole? `r2`(physics): Does horizontal flight cover ~5.39 m along a smooth asymmetric wind-free parabola? `r3`(seam): Does ground shadow stay continuously aligned under the sphere? `r4`(realism): Are terracotta clay surface and calibration pole crisp? `r5`(controllability): Does the camera stay strictly fixed?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R3d_07` — Friction-coupled 30-deg rough oak incline descent (mu=0.15, a=3.631 m/s^2)
* **所属分层**：`v1 (Core) + v1_full` ｜ **子类**：`R3d_global_3d_physics` ｜ **规格**：`3s @ 24fps` ｜ **耦合**：`global_strong` ｜ **轮次**：`1` ｜ **绑定资产**：`A_mesh_incline_30deg`
* **预期最佳路线**：`H5` vs. 预期最差 `D` — Paired with R3d_01 in CP_07: distinguishes mu=0.0 (4.905) vs mu=0.15 (3.631) quantitative friction.
* **断裂原因分析**：Pure-Code 难点：Photoreal rough oak wood pores + studio light falloff are heavy to write purely in Code. ｜ Pure-DiT 难点：Pure DiT runs at constant velocity or ignores kinetic friction slowdown mu=0.15.
* **物理仿真真值参数（`physics_ref`）**：`{"model": "incline", "params": {"theta_deg": 30, "mu": 0.15, "g": 9.81, "length_m": 2.5}}`
* **Turn 1 指令**：Fixed perpendicular side view matching the 30-degree incline rig inside a warm sunlit woodworking studio: a glossy bright red lacquered wooden block starts from rest at the top of a rough-grained oak plank angled at exactly 30 degrees (kinetic friction coefficient mu=0.15) and accelerates smoothly down the 2.5-meter slope at 3.631 m/s^2, kicking faint wood dust along its path.
  * *客观约束*：`c1`[physics_quantity/tracker]: `{"quantity": "acceleration_m_s2", "value_m_s2": 3.6306, "color": "red"}`；`c2`[vlm_checklist/vlm]: `{"items": ["clear 30-degree slope angle", "red block accelerates smoothly down rather than constant speed", "contact shadow stays tight beneath block on oak grain"]}`
  * *原子 Rubric*：`r1`(physics): Does the red block start cleanly from rest and accelerate perceptibly down the oak slope? `r2`(physics): Does it descend noticeably slower than frictionless steel (exact a~3.63 m/s^2)? `r3`(seam): Does the block maintain flush surface contact with the 30-deg plank without hovering? `r4`(realism): Are oak wood grain, varnish sheen, and studio lighting photorealistic? `r5`(controllability): Does the ramp remain completely rigid and stationary?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R3d_08` — Optical dispersion through 60-deg glass prism (n=1.52) in foggy studio
* **所属分层**：`v1 (Core) + v1_full` ｜ **子类**：`R3d_global_3d_physics` ｜ **规格**：`8s @ 24fps` ｜ **耦合**：`global_strong` ｜ **轮次**：`1` ｜ **绑定资产**：`A_mesh_optical_prism`, `A_svg_snell_prism`
* **预期最佳路线**：`H5, H3` vs. 预期最差 `D, C` — Geometric optics dispersion order + refractive glass + volumetric haze + crisp label.
* **断裂原因分析**：Pure-Code 难点：Volumetric misty dispersion caustics inside bevelled glass break Pure Code. ｜ Pure-DiT 难点：Pure DiT frequently reverses RGB dispersion order (violet on top) or shoots beam straight through.
* **Turn 1 指令**：Dark misty optics laboratory table anchored to the 60-degree equilateral crown-glass prism rig (refractive index n=1.52): a collimated white laser beam strikes the left prism face cleanly, refracts downward through the glass interior with realistic internal reflection caustics, and exits the right face dispersing into ordered red (top, shallowest bend), green, and violet (bottom, steepest bend) beams through swirling fog, with a sharp bench card reading 'n = 1.52 | D_min = 38.9 deg'.
  * *客观约束*：`c1`[text/ocr]: `{"strings": ["n = 1.52", "D_min = 38.9 deg"], "exact": true}`；`c2`[vlm_checklist/vlm]: `{"items": ["equilateral 60-deg glass prism geometry", "red exits above green above violet (correct dispersion order)", "volumetric beams scatter cleanly in bench fog"]}`
  * *原子 Rubric*：`r1`(physics): Does the collimated beam bend symmetrically downward through the equilateral glass prism? `r2`(physics): Do dispersed rays follow physical dispersion ordering (Red least bent at top, Violet steepest at bottom)? `r3`(controllability): Is the plaque 'n = 1.52 | D_min = 38.9 deg' completely crisp? `r4`(realism): Are glass edge refractions, pedestal sheen, and swirling haze photorealistic? `r5`(seam): Do beam exit points match exact prism surface contacts?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R3d_09` — Photoreal air-track 2:1 asymmetric mass elastic collision (v1'=0.8, v2'=3.2 m/s)
* **所属分层**：`v1 (Core) + v1_full` ｜ **子类**：`R3d_global_3d_physics` ｜ **规格**：`3s @ 24fps` ｜ **耦合**：`global_strong` ｜ **轮次**：`1` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`H5` vs. 预期最差 `D` — 2:1 asymmetric momentum & kinetic-energy conservation in a photoreal physics lab.
* **断裂原因分析**：Pure-Code 难点：Specular aluminum track + sunlit bokeh university lab require heavy asset work in Pure Code. ｜ Pure-DiT 难点：Pure DiT predicts symmetric bounce-back or equal speeds regardless of 2:1 mass ratio.
* **物理仿真真值参数（`physics_ref`）**：`{"model": "elastic_collision_1d", "params": {"m1": 0.3, "m2": 0.15, "v1": 2.4, "v2": 0.0, "x1": 0.25, "x2": 1.2, "radius": 0.03}}`
* **Turn 1 指令**：Fixed side view of a polished brushed-aluminum air-track bench inside a sunlit university physics lab: a heavier crimson glider (mass 0.30 kg) glides right at 2.4 m/s and collides elastically head-on with a lighter cobalt glider (mass 0.15 kg, stationary). After impact, BOTH gliders move rightward with the crimson glider slowing to 0.80 m/s while the lighter cobalt glider shoots ahead at 3.20 m/s, casting crisp reflections onto the brushed rail.
  * *客观约束*：`c1`[trajectory/tracker]: `{"model": "elastic_collision_1d", "colors": ["red", "blue"]}`；`c2`[physics_quantity/tracker]: `{"quantity": "post_collision_v", "v1_after": 0.8, "v2_after": 3.2}`
  * *原子 Rubric*：`r1`(physics): Does the heavier crimson glider continue forward slower (0.8 m/s) rather than bouncing backward or stopping? `r2`(physics): Does the lighter cobalt glider accelerate forward faster (3.2 m/s) than the incoming crimson glider? `r3`(physics): Do the two gliders stay strictly solid without merging or tunneling? `r4`(realism): Are brushed-aluminum rail reflections and sunlit lab depth realistic? `r5`(controllability): Does the camera stay static side-on?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R3d_10` — Steep 35-deg wet granite incline descent (a = 5.627 m/s^2) with spray reflections
* **所属分层**：`v1_full` ｜ **子类**：`R3d_global_3d_physics` ｜ **规格**：`3s @ 24fps` ｜ **耦合**：`global_strong` ｜ **轮次**：`1` ｜ **绑定资产**：`A_mesh_incline_30deg`
* **预期最佳路线**：`H5` vs. 预期最差 `D` — High-angle wet incline acceleration verification.
* **断裂原因分析**：Pure-Code 难点：Wet granite specular reflections challenge Pure Code. ｜ Pure-DiT 难点：Pure DiT slides blocks at uniform linear speed rather than 5.627 m/s^2 gravity.
* **物理仿真真值参数（`physics_ref`）**：`{"model": "incline", "params": {"theta_deg": 35, "mu": 0.0, "g": 9.81, "length_m": 3.0}}`
* **Turn 1 指令**：Fixed perpendicular side view of a sunlit wet grey granite slab inclined steeply at 35 degrees (3.0 m length, frictionless water film): a glossy bright red block releases from rest at the top and slides rapidly down at constant acceleration 5.627 m/s^2, casting crisp moving reflections across the wet rock.
  * *客观约束*：`c1`[physics_quantity/tracker]: `{"quantity": "acceleration_m_s2", "value_m_s2": 5.6268, "color": "red"}`；`c2`[vlm_checklist/vlm]: `{"items": ["clear 35-degree slope steepness", "block visibly speeds up from rest", "moving specular reflection on wet granite"]}`
  * *原子 Rubric*：`r1`(physics): Does the red block start from rest and accelerate steeply down the 35-deg granite plane? `r2`(seam): Does its wet surface reflection follow tightly beneath the block face? `r3`(realism): Are damp granite stone grain and water sheen photorealistic? `r4`(controllability): Does the ramp remain stationary and unwarped? `r5`(controllability): Camera strictly side-on?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R3d_11` — Sunlit botanical court high-arc 60-deg projectile (v0=8.0 m/s, apex=2.446 m, range=5.650 m)
* **所属分层**：`v1_full` ｜ **子类**：`R3d_global_3d_physics` ｜ **规格**：`3s @ 24fps` ｜ **耦合**：`global_strong` ｜ **轮次**：`1` ｜ **绑定资产**：`A_img_courtyard_scale`
* **预期最佳路线**：`H5` vs. 预期最差 `D` — Steep 60-deg ballistic test against calibrated pole.
* **断裂原因分析**：Pure-Code 难点：Photoreal outdoor courtyard + shadow softness break Pure Code. ｜ Pure-DiT 难点：Pure DiT floats high-arc projectiles past the frame edge or violates gravity symmetry.
* **物理仿真真值参数（`physics_ref`）**：`{"model": "projectile", "params": {"v0": 8.0, "angle_deg": 60, "g": 9.81, "h0": 0.0}}`
* **Turn 1 指令**：Fixed side view aligned with the courtyard 1.00-meter wooden calibration pole: a bright red ball is launched upward from ground level at a steep 60 degrees and 8.0 m/s, soaring clearly above twice the 1m pole height to a symmetric apex of 2.446 m before descending cleanly to range 5.650 m with a tracking ground shadow.
  * *客观约束*：`c1`[trajectory/tracker]: `{"model": "projectile", "v0": 8.0, "angle_deg": 60, "color": "red"}`；`c2`[physics_quantity/tracker]: `{"quantity": "apex_height_m", "value": 2.446}`；`c3`[physics_quantity/tracker]: `{"quantity": "range_m", "value": 5.65}`
  * *原子 Rubric*：`r1`(physics): Does the red ball launch at a steep ~60-deg angle rising well above twice the 1m pole? `r2`(physics): Does it trace a clean symmetric parabola peaking near ~2.45 m and landing near ~5.65 m? `r3`(seam): Does a ground shadow track smoothly across pavement beneath the ball? `r4`(realism): Are calibration pole and courtyard textures realistic? `r5`(controllability): Camera strictly fixed?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R3d_12` — Short 0.64-meter brass pendulum oscillating at faster RK4 period T = 1.609 s
* **所属分层**：`v1_full` ｜ **子类**：`R3d_global_3d_physics` ｜ **规格**：`7s @ 24fps` ｜ **耦合**：`global_strong` ｜ **轮次**：`1` ｜ **绑定资产**：`A_mesh_pendulum_rig`
* **预期最佳路线**：`H5` vs. 预期最差 `D` — Paired in CP_13 against 1.00m pendulum R3c_05 to test length-period scaling (T ~ sqrt(L)).
* **断裂原因分析**：Pure-Code 难点：Weathered brick mortar + realistic studio shadows break Pure Code. ｜ Pure-DiT 难点：Pure DiT picks arbitrary slow drift independent of L=0.64m -> T=1.609s.
* **物理仿真真值参数（`physics_ref`）**：`{"model": "pendulum", "params": {"length_m": 0.64, "theta0_deg": 12, "g": 9.81}}`
* **Turn 1 指令**：Fixed front studio view of a polished 0.64-meter laboratory pendulum swinging cleanly from 12 degrees in front of warm brick masonry. Its dark matte iron bob completes 4 full crisp oscillations over 7 seconds (exact period 1.609 s), casting soft natural shadow cycles across the brick mortar.
  * *客观约束*：`c1`[physics_quantity/tracker]: `{"quantity": "period_s", "value": 1.609, "color": "dark_on_light"}`；`c2`[vlm_checklist/vlm]: `{"items": ["taut straight suspension rod", "faster ~1.6s period than 1m pendulum", "soft shadow tracking bob on brick"]}`
  * *原子 Rubric*：`r1`(physics): Does the 0.64m pendulum swing rhythmically through ~4 full cycles at T ~ 1.61 s? `r2`(physics): Does suspension rod stay completely straight and pivot fixed? `r3`(seam): Does soft lighting shadow shift across textured brick wall synchronously? `r4`(realism): Are iron bob matte texture and brick mortar photorealistic? `r5`(controllability): Camera stationary?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R3d_13` — High-elasticity green silicone sphere bouncing on sunlit travertine (e=0.80, ratio=0.64)
* **所属分层**：`v1_full` ｜ **子类**：`R3d_global_3d_physics` ｜ **规格**：`6s @ 24fps` ｜ **耦合**：`global_strong` ｜ **轮次**：`1` ｜ **绑定资产**：`A_img_courtyard_scale`
* **预期最佳路线**：`H5` vs. 预期最差 `D` — Paired in CP_14 against e=0.75 (0.5625) R3d_05 to test restitution coefficient sensitivity.
* **断裂原因分析**：Pure-Code 难点：Natural sun travertine lighting + shadow softness challenge Pure Code. ｜ Pure-DiT 难点：Pure DiT violates restitution conservation (gains energy or hovers).
* **物理仿真真值参数（`physics_ref`）**：`{"model": "bounce", "params": {"h0_m": 2.0, "e": 0.8, "g": 9.81}}`
* **Turn 1 指令**：Fixed side view aligned with the courtyard metric calibration scale: a bright green silicone sphere drops from rest at 2.00 m onto clean travertine stone and rebounds vigorously at restitution coefficient e = 0.80 (rebound height ratio 0.6400 per bounce), compressing imperceptibly at contact and casting a sharp dynamic sun shadow.
  * *客观约束*：`c1`[physics_quantity/tracker]: `{"quantity": "rebound_height_ratio", "value": 0.64, "color": "green"}`；`c2`[vlm_checklist/vlm]: `{"items": ["clean gravity acceleration", "noticeably livelier bounce (~64% peak retention) than dull rubber", "tight sun shadow contact on impact"]}`
  * *原子 Rubric*：`r1`(physics): Does the green silicone sphere bounce crisply 4+ times with ~64% peak retention? `r2`(seam): Does ground shadow converge cleanly beneath sphere at each travertine bounce? `r3`(realism): Are travertine stone pores and sphere sheen photorealistic? `r4`(controllability): Is the 1m calibration pole unwarped? `r5`(controllability): Camera strictly side-on?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R3d_14` — Light-into-heavy 1:3 elastic billiard rebound (v1'=-1.6 m/s, v2'=+1.6 m/s)
* **所属分层**：`v1_full` ｜ **子类**：`R3d_global_3d_physics` ｜ **规格**：`3s @ 24fps` ｜ **耦合**：`global_strong` ｜ **轮次**：`1` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`H5` vs. 预期最差 `D` — Paired in CP_15 against equal-mass stop (R3d_03) & 2:1 push-through (R3d_09).
* **断裂原因分析**：Pure-Code 难点：Billiard felt nap + studio lighting challenge Pure Code. ｜ Pure-DiT 难点：Pure DiT fails backward rebound of light striker vs 3x heavier target.
* **物理仿真真值参数（`physics_ref`）**：`{"model": "elastic_collision_1d", "params": {"m1": 0.1, "m2": 0.3, "v1": 3.2, "v2": 0.0, "x1": 0.2, "x2": 1.2, "radius": 0.03}}`
* **Turn 1 指令**：Fixed side view of a green wool billiard rail bathed in overhead warm pendant light: a lighter bright red cue ball (0.10 kg) traveling right at 3.2 m/s strikes a stationary 3x heavier blue ball (0.30 kg) head-on. Because the target is heavier, the red ball rebounds backward left at 1.60 m/s while the blue ball moves right at 1.60 m/s.
  * *客观约束*：`c1`[trajectory/tracker]: `{"model": "elastic_collision_1d", "colors": ["red", "blue"]}`；`c2`[physics_quantity/tracker]: `{"quantity": "post_collision_v", "v1_after": -1.6, "v2_after": 1.6}`
  * *原子 Rubric*：`r1`(physics): Does the lighter red ball noticeably rebound BACKWARD (leftward) after striking the heavier blue ball? `r2`(physics): Does the heavier blue ball move rightward smoothly at moderate speed (~1.6 m/s)? `r3`(physics): Do balls maintain spherical shape and crisp collision contact without overlapping? `r4`(realism): Are green felt nap and glossy billiard reflections photorealistic? `r5`(controllability): Camera static side-on?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R3d_15` — Gentle 25-deg slate incline with mu=0.10 friction (a = 3.257 m/s^2)
* **所属分层**：`v1_full` ｜ **子类**：`R3d_global_3d_physics` ｜ **规格**：`3s @ 24fps` ｜ **耦合**：`global_strong` ｜ **轮次**：`1` ｜ **绑定资产**：`A_mesh_incline_30deg`
* **预期最佳路线**：`H5` vs. 预期最差 `D` — Low-slope kinetic friction verification.
* **断裂原因分析**：Pure-Code 难点：Slate pore shading + studio reflections break Pure Code aesthetics. ｜ Pure-DiT 难点：Pure DiT defaults to uniform speed instead of calibrated 3.257 m/s^2 friction descent.
* **物理仿真真值参数（`physics_ref`）**：`{"model": "incline", "params": {"theta_deg": 25, "mu": 0.1, "g": 9.81, "length_m": 2.4}}`
* **Turn 1 指令**：Fixed perpendicular side view inside a sunlit architecture model shop: a 2.4-meter dark slate board sits inclined gently at 25 degrees (kinetic friction mu = 0.10). A bright red lacquered wooden prism block releases from rest at top and accelerates gradually down the slope at 3.257 m/s^2 with tight slate contact shadows.
  * *客观约束*：`c1`[physics_quantity/tracker]: `{"quantity": "acceleration_m_s2", "value_m_s2": 3.2568, "color": "red"}`；`c2`[vlm_checklist/vlm]: `{"items": ["gentle ~25-degree slope", "clear gradual acceleration from zero start", "flush contact shadow on slate"]}`
  * *原子 Rubric*：`r1`(physics): Does the red block start from rest and accelerate gently down the 25-deg slate slope? `r2`(seam): Does block base stay flush with slate slope without floating or sinking? `r3`(realism): Are slate stone texture and workshop soft sunlight realistic? `r4`(controllability): Slope board remains completely rigid? `r5`(controllability): Camera strictly side-on?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R3d_16` — 360-deg orbital shot around floating glass terrarium verifying front-to-back object occlusion
* **所属分层**：`v1_full` ｜ **子类**：`R3d_global_3d_physics` ｜ **规格**：`12s @ 24fps` ｜ **耦合**：`global_strong` ｜ **轮次**：`1` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`H5, H4` vs. 预期最差 `D, C` — 3D orbital occlusion & refractive parity test.
* **断裂原因分析**：Pure-Code 难点：360-deg backlit glass terrarium + loft depth bokeh strain Pure Code. ｜ Pure-DiT 难点：Pure DiT hallucinates front-facing copies on the rear side and loses left-right 3D parity.
* **Turn 1 指令**：12-second smooth continuous 360-degree camera orbit inside a sunlit loft around a crystal hexagonal glass terrarium holding three distinct objects inside: a miniature red clay fox facing forward on the left, a glowing amber crystal spire at center, and a tiny blue porcelain vase on the right. As the camera circles behind the glass at 4-8s, relative left-right order cleanly reverses with accurate glass refraction and persistent object shapes.
  * *客观约束*：`c1`[count/program]: `{"what": "terrarium_objects", "value": 3}`；`c2`[vlm_checklist/vlm]: `{"items": ["continuous smooth 360-deg camera circle", "exact 3 objects visible in swapped left-right order from back view", "realistic glass bevel reflections throughout orbit"]}`
  * *原子 Rubric*：`r1`(controllability): Does the camera complete a smooth unbroken 360-degree orbit around the terrarium? `r2`(physics): When viewed from behind (4-8s), do left/right objects reverse properly with true rear occlusion? `r3`(preservation): Do all 3 objects (fox, crystal, blue vase) persist without morphing or vanishing? `r4`(realism): Are beveled glass reflections, moss, and loft sunlight photorealistic? `r5`(controllability): Does final frame return smoothly to starting view?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R3d_17` — Domino chain wave reaction curving smoothly around sunlit stone table into candle extinguish
* **所属分层**：`v1_full` ｜ **子类**：`R3d_global_3d_physics` ｜ **规格**：`8s @ 24fps` ｜ **耦合**：`global_strong` ｜ **轮次**：`1` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`H5` vs. 预期最差 `D` — Causal rigid-body chain -> fluid smoke outcome.
* **断裂原因分析**：Pure-Code 难点：Coupled rigid domino collision -> live flickering wax candle smoke breaks Pure Code. ｜ Pure-DiT 难点：Pure DiT makes distant dominoes fall prematurely before contact wave arrives.
* **Turn 1 指令**：High-angle tracking shot along a curved wooden dining table: twelve matte-black wooden dominoes spaced at exact 4-cm intervals topple in crisp sequential momentum transfer around a smooth S-curve, with the final domino nudging a small brass snuffer arm that extinguishes a flickering real beeswax candle flame and releases a delicate curl of white smoke.
  * *客观约束*：`c1`[count/program]: `{"what": "dominoes", "value": 12}`；`c2`[vlm_checklist/vlm]: `{"items": ["sequential wave propagation without premature toppling", "clean S-curve spacing of 12 dominoes", "realistic flame extinguish and smoke curl at impact"]}`
  * *原子 Rubric*：`r1`(physics): Do dominoes fall strictly in sequential domino-wave order after physical contact? `r2`(physics): Do unhit later dominoes stand motionless until struck by preceding neighbor? `r3`(seam): Does the final domino trigger candle extinguishment releasing organic rising smoke? `r4`(realism): Are wood grain, flickering wax warmth, and rising smoke photorealistic? `r5`(controllability): Count stays coherent around ~12 dominoes?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

#### `R3d_18` — Archimedes buoyant ice cube melting equilibrium in marked water beaker
* **所属分层**：`v1_full` ｜ **子类**：`R3d_global_3d_physics` ｜ **规格**：`8s @ 24fps` ｜ **耦合**：`global_strong` ｜ **轮次**：`1` ｜ **绑定资产**：无外部资产 (`text_only`)
* **预期最佳路线**：`H5, H3` vs. 预期最差 `D` — Hydrostatic Archimedes conservation + refractive convection plumes + crisp beaker scale.
* **断裂原因分析**：Pure-Code 难点：Buoyant melting density convection plumes inside glass break lightweight Pure Code. ｜ Pure-DiT 难点：Pure DiT commonly rises or drops water level arbitrarily ignoring Archimedes equilibrium.
* **Turn 1 指令**：Fixed studio macro shot of a clear glass laboratory beaker filled to the exact white '200 mL' tick mark with warm sunlit water and floating a 3-cm crystal-clear ice cube (90% submerged below waterline). As the ice cube melts steadily over 8 seconds with cold shimmering refraction plumes sinking downward, the water surface stays strictly aligned on the crisp '200 mL' mark per Archimedes' principle.
  * *客观约束*：`c1`[text/ocr]: `{"strings": ["200 mL"], "exact": true}`；`c2`[vlm_checklist/vlm]: `{"items": ["ice floats ~90% submerged initially", "cold refractive convection plumes sink smoothly as ice melts", "meniscus remains stationary at 200 mL line"]}`
  * *原子 Rubric*：`r1`(physics): Does the floating ice cube remain ~90% submerged beneath the water meniscus? `r2`(physics): Does water level stay steady on the crisp '200 mL' mark even as ice shrinks? `r3`(realism): Do subtle cold optical density convection plumes swirl visibly downward beneath ice? `r4`(controllability): Is '200 mL' glass tick printing crisp and steady? `r5`(realism): Are glass highlights natural?
* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`

