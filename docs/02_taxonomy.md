# Step 2：任务分类学与题量规划（Code / DiT / Hybrid 细分）

> 对应飞书规划：**Data 组 Step 2**——“明确哪些是需要纯 code / 纯 dit / 二者混合，其中 hybrid 也可以后续分为几个小类；确定 bench 的分类，以及题量”。

## 1. 分类原则：按需求特征定义任务，以试跑实测验证归属

* **禁止工具泄露（Anti-Leakage）**：Prompt 中绝不出现 `Manim`、`Blender`、`Three.js`、`Remotion`、`DiT`、`ControlNet`、`H3` 等实现词汇，确保公平对比所有范式。
* **三宏观阵营 × 十一个子类**：显式对应 `Pure-Code`、`Pure-DiT` 与飞书文档中 `Hybrid` 的四类耦合形态（W3 分层、W4 关键帧、W5 局部强交互、W6 全局 3D 物理耦合）。

---

## 2. 三大阵营与 11 个细分子类

### R1：Pure-Code 优势区（`R1_pure_code`｜v0: 6 题 → v1: 40 题）
*内在需求：高精确控制（Precision=3）、符号/参数主导（Realism=1）、无写实环境耦合。*

| 子类 ID | 子类名称 | 典型前沿难点（为何难倒 Pure DiT） | v0 | v1 |
|---|---|---|---:|---:|
| `R1a_stem_derivation` | 长程 STEM 公式/算法推导 | 10–15s 多行 LaTeX 符号、矩阵/图算法状态机同步演进，DiT 极易错字与状态失忆 | 2 | 10 |
| `R1b_data_infographic` | 多系列实时联动数据看板 | 多轴坐标、动态数值标签与精确比例映射，DiT 无法保证数值与条形高度一致 | 1 | 10 |
| `R1c_ui_motion_graphics` | 多状态交互 UI 与动态排版 | 精确控件对齐、多步交互点击状态与高频文字，DiT 易出现界面闪烁与文本畸变 | 1 | 10 |
| `R1d_cad_kinematics` | 精密机械连杆与齿轮传动 | 给定齿数比/角速度比（如 3:1 行星齿轮、四连杆轨迹），DiT 无法维持齿牙啮合与精确相位 | 2 | 10 |

### R2：Pure-DiT 优势区（`R2_pure_dit`｜v0: 6 题 → v1: 40 题）
*内在需求：低刚性符号约束（Precision=1–2）、极高视觉真实感与非刚体动态（Realism=3）。*

| 子类 ID | 子类名称 | 典型前沿难点（为何难倒 Pure Code） | v0 | v1 |
|---|---|---|---:|---:|
| `R2a_human_acting` | 人物表情、手部灵巧动作与衣着动态 | 面部微表情、多指手部接触、织物皱褶与自然步态；纯 Code 缺乏真实感且工程成本爆炸 | 2 | 15 |
| `R2b_organic_fluid_nature` | 有机生物、流体与自然环境 | 动物毛发肌肉、风吹树叶、火焰/烟雾/飞溅水花；程序化建模难以达到摄影级自然度 | 2 | 15 |
| `R2c_cinematic_vfx` | 高视觉密度电影级材质与光影 | 玻璃折射、次表面散射、景深虚化、雨夜霓虹反射等全局光学质感 | 2 | 10 |

### R3：Hybrid 混合必争区（`R3_hybrid`｜v0: 18 题 → v1: 120 题）
*内在需求：同时要求高精确控制（Precision=3）与高视觉真实感/非刚体动态（Realism=3），单一范式无法双达标。*

| 子类 ID | 耦合形态（对应 Pipeline） | 核心特征与细分任务 | v0 | v1 |
|---|---|---|---|---|
| `R3a_weak_layer` | 弱耦合时空分层（≈ **W3**） | 写实动态背景/实景主体 + 密集精确 HUD、实时物理读数（如 `'93.5°C'`）、清晰多行字幕或刚体 CAD 叠加（无局部物理穿插） | 5 | 30 |
| `R3b_keyframe_interp` | 首尾精准锁定 + 中间有机过渡（≈ **W4**） | 起止帧布局/构图/文字/几何位置严格锁定，中间过程为复杂自然演进（发芽开花、冰雕融化、建筑穿过转场、墨滴扩散成图） | 4 | 25 |
| `R3c_local_coupled_edit` | 强局部非刚体交互 + 多轮改稿（≈ **W5**） | 精确机械/铭文/参数化基底 + 局部强非刚体交互（手操作带刻度旋钮、火焰/水雾贴近精密文字），并包含 **2–3 轮局部修改指令**，要求未修改区零漂移 | 5 | 35 |
| `R3d_global_3d_physics` | 全局 3D 物理严谨 + 多镜头协同（≈ **W6**） | 写实环境下严格满足守恒律/光学定律/多球碰撞/摆长周期的定量物理，或带精确 3D 运镜的多镜头跨视角物体状态记忆 | 4 | 30 |

---

## 3. 每道题的正交元数据标签（用于细粒度切片分析）

每道题在 JSON 中额外标注以下正交标签，方便做消融切片：
* `precision_axes`：多选 `["text_formula", "numeric_physics", "count_order", "geometry_kinematics", "camera_trajectory", "keyframe_lock", "edit_locality"]`
* `realism_axes`：多选 `["photoreal_lighting", "human_anatomy", "fluid_fire_smoke", "organic_motion", "material_refraction", "clean_typography"]`
* `coupling_level`：`none | weak | keyframe | local_strong | global_strong`
* `duration_tier`：`5s`（短时紧凑）/ `8-10s`（中长时序）/ `12-15s`（长程状态与多镜头）
* `edit_turns`：`1`（单轮）/ `2`（双轮局部编辑）/ `3`（三轮累积抗漂移编辑）
* `asset_type`：`text_only | ref_image | svg | mesh_cc0`

## 4. 题量汇总（v0 → v1）

| 阵营 | v0 种子题 | v1 正式版 | 占比 |
|---|---:|---:|---:|
| `R1_pure_code`（4 子类） | 6 | 40 | 20% |
| `R2_pure_dit`（3 子类） | 6 | 40 | 20% |
| `R3_hybrid`（4 子类） | 18 | 120 | 60% |
| **合计（11 子类）** | **30** | **200** | **100%** |
