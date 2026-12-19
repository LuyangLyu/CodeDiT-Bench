# Pure-DiT（MiniMax-H3-FL2VA-Q4_K）CodeDiT-Bench 实测评测报告

> **证据来源说明**：本报告由 `scripts/generate_h3_report.py` 严格依据真实评测输出 `results.json` 生成。所有通过率、误差与硬件指标均来自真实推理与评测 JSON；未启用 VLM Judge 的条目明确标为 `Pending`。

---

## 1. 评测范围与运行规格汇总

| 项目 | 实测值 |
|---|---|
| **评测系统 ID** | `MiniMax-H3-FL2VA-Q4_K` |
| **目标题库目录** | `v1`（题库共 60 题 / 76 轮） |
| **实际完成覆盖** | **60 / 60 题**（共 **76** 条视频记录） |
| **视频规格（实测）** | 分辨率 `864×480` · 帧数 `[56]` · 帧率 `[24.0]` |
| **Track-2 VLM 状态** | 已评分 `0` 条 · Pending `76` 条 |
| **结果源文件** | [results.json](h3_full_v1/results.json) |

## 2. 硬件遥测统计（实测记录）

| 统计项 | 样本数 | 均值 | 峰值 / 总计 |
|---|---:|---:|---:|
| 单条生成耗时 (s) | 76 | 133.60 | 合计 2.82 h (max 246.63s) |
| GPU 峰值显存 (MiB) | 76 | 13219 | 13350 |
| GPU 峰值温度 (°C) | 76 | 76.4 | 80 |
| 主机 RAM 占用 (MB) | 76 | 3472 | 12743 |

## 3. 分范式与分子类定量成绩矩阵

### 3.1 三大范式对比 (`regime_summary`)

| 范式 | 视频数 | Track-1 有效题数 | Track-1 平均通过率 | Accuracy-Aware 分 | Joint Pass 率 | 时序闪烁 L1 (↓) | 运动平滑度 (↑) | 动态像素比 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| R1_pure_code（Pure-Code 优势） | 12 | 11 | 27.3% | Pending | Pending / N/A | 0.0074 | 0.9717 | 0.0255 |
| R2_pure_dit（Pure-DiT 优势） | 12 | 0 | Pending / N/A | Pending | Pending / N/A | 0.0185 | 0.9661 | 0.1079 |
| R3_hybrid（Code+DiT 混合边界） | 52 | 48 | 18.4% | Pending | Pending / N/A | 0.0167 | 0.9474 | 0.0917 |

### 3.2 11 个正交子类明细 (`subtask_summary`)

| 子类 | 视频数 | Track-1 有效数 | Track-1 通过率 | 时序闪烁 L1 (↓) | 运动平滑度 (↑) | 动态像素比 |
|---|---:|---:|---:|---:|---:|---:|
| `R1a_stem_derivation` | 3 | 3 | 33.3% | 0.0058 | 0.9526 | 0.0173 |
| `R1b_data_infographic` | 3 | 3 | 0.0% | 0.0041 | 0.9918 | 0.0125 |
| `R1c_ui_motion_graphics` | 3 | 3 | 0.0% | 0.0035 | 0.9719 | 0.0102 |
| `R1d_cad_kinematics` | 3 | 2 | 100.0% | 0.0162 | 0.9706 | 0.0621 |
| `R2a_human_acting` | 4 | 0 | Pending / N/A | 0.016 | 0.9642 | 0.0843 |
| `R2b_organic_fluid_nature` | 4 | 0 | Pending / N/A | 0.023 | 0.9785 | 0.1424 |
| `R2c_cinematic_vfx` | 4 | 0 | Pending / N/A | 0.0163 | 0.9556 | 0.097 |
| `R3a_weak_layer` | 9 | 9 | 11.1% | 0.0218 | 0.9451 | 0.123 |
| `R3b_keyframe_interp` | 8 | 5 | 20.0% | 0.0312 | 0.9113 | 0.1751 |
| `R3c_local_coupled_edit` | 26 | 26 | 26.3% | 0.0108 | 0.9617 | 0.0647 |
| `R3d_global_3d_physics` | 9 | 8 | 0.0% | 0.0158 | 0.9409 | 0.0642 |

## 4. Track-1 客观确定性验证器分类拆解

### 4.1 文本与公式 OCR（`rapidocr_onnxruntime`，有效评测 52 项，通过率 17.3%，平均 CER 0.2906）

| Task (Turn) | Constraint | 状态 | Mean CER (↓) | 目标命中率 | 通过 |
|---|---|---|---:|---:|:---:|
| `R1_01` (t1) | `c1` | `ok` | 0.1637 | 0.0% | ✗ |
| `R1_02` (t1) | `c1` | `ok` | 0 | 100.0% | ✓ |
| `R1_03` (t1) | `c1` | `ok` | 0.1345 | 25.0% | ✗ |
| `R1_04` (t1) | `c1` | `ok` | 0.5848 | 0.0% | ✗ |
| `R1_05` (t1) | `c1` | `ok` | 0 | 100.0% | ✓ |
| `R1_07` (t1) | `c1` | `ok` | 0.1963 | 33.3% | ✗ |
| `R1_08` (t1) | `c1` | `ok` | 0.0882 | 0.0% | ✗ |
| `R1_09` (t1) | `c1` | `ok` | 0.108 | 0.0% | ✗ |
| `R1_10` (t1) | `c1` | `ok` | 0.1051 | 0.0% | ✗ |
| `R1_11` (t1) | `c1` | `ok` | 0.0167 | 75.0% | ✗ |
| `R1_12` (t1) | `c1` | `ok` | 0 | 100.0% | ✓ |
| `R3a_01` (t1) | `c1` | `ok` | 0.0543 | 60.0% | ✗ |
| `R3a_02` (t1) | `c1` | `ok` | 0.2273 | 50.0% | ✗ |
| `R3a_03` (t1) | `c1` | `ok` | 0.1429 | 0.0% | ✗ |
| `R3a_04` (t1) | `c1` | `ok` | 0 | 100.0% | ✓ |
| `R3a_05` (t1) | `c1` | `ok` | 0.1146 | 0.0% | ✗ |
| `R3a_06` (t1) | `c1` | `ok` | 0.6017 | 0.0% | ✗ |
| `R3a_07` (t1) | `c1` | `ok` | 0.4722 | 0.0% | ✗ |
| `R3a_08` (t1) | `c1` | `ok` | 0.4365 | 0.0% | ✗ |
| `R3a_09` (t1) | `c1` | `ok` | 0.3333 | 66.7% | ✗ |
| `R3b_02` (t1) | `c1` | `ok` | 0.1429 | 50.0% | ✗ |
| `R3b_03` (t1) | `c1` | `ok` | 0.1 | 0.0% | ✗ |
| `R3b_04` (t1) | `c1` | `ok` | 0.3 | 0.0% | ✗ |
| `R3b_05` (t1) | `c1` | `ok` | 0.5137 | 0.0% | ✗ |
| `R3b_08` (t1) | `c1` | `ok` | 0 | 100.0% | ✓ |
| `R3c_01` (t1) | `c1` | `ok` | 0.1458 | 50.0% | ✗ |
| `R3c_01` (t2) | `c3` | `ok` | 0.2292 | 50.0% | ✗ |
| `R3c_02` (t1) | `c1` | `ok` | 0.0667 | 0.0% | ✗ |
| `R3c_02` (t2) | `c2` | `ok` | 0 | 100.0% | ✓ |
| `R3c_02` (t3) | `c4` | `ok` | 0.9286 | 0.0% | ✗ |
| `R3c_03` (t1) | `c1` | `ok` | 0.5 | 50.0% | ✗ |
| `R3c_03` (t2) | `c3` | `ok` | 0.5 | 50.0% | ✗ |
| `R3c_03` (t3) | `c5` | `ok` | 0.75 | 25.0% | ✗ |
| `R3c_04` (t1) | `c1` | `ok` | 0.2 | 0.0% | ✗ |
| `R3c_04` (t2) | `c3` | `ok` | 0.3 | 0.0% | ✗ |
| `R3c_05` (t1) | `c1` | `ok` | 0.3478 | 0.0% | ✗ |
| `R3c_05` (t2) | `c3` | `ok` | 0.3043 | 0.0% | ✗ |
| `R3c_05` (t3) | `c6` | `ok` | 0.1481 | 0.0% | ✗ |
| `R3c_06` (t1) | `c1` | `ok` | 0.4444 | 0.0% | ✗ |
| `R3c_06` (t2) | `c3` | `ok` | 0.3333 | 0.0% | ✗ |
| `R3c_07` (t1) | `c1` | `ok` | 0 | 100.0% | ✓ |
| `R3c_07` (t2) | `c2` | `ok` | 0 | 100.0% | ✓ |
| `R3c_07` (t3) | `c4` | `ok` | 0 | 100.0% | ✓ |
| `R3c_08` (t1) | `c1` | `ok` | 0.1 | 0.0% | ✗ |
| `R3c_08` (t2) | `c2` | `ok` | 0.1 | 0.0% | ✗ |
| `R3c_08` (t3) | `c4` | `ok` | 0.2222 | 0.0% | ✗ |
| `R3c_09` (t1) | `c1` | `ok` | 0.75 | 0.0% | ✗ |
| `R3c_09` (t2) | `c2` | `ok` | 0.75 | 0.0% | ✗ |
| `R3c_10` (t1) | `c1` | `ok` | 0.75 | 0.0% | ✗ |
| `R3c_10` (t2) | `c2` | `ok` | 0.6944 | 0.0% | ✗ |
| `R3c_10` (t3) | `c4` | `ok` | 0.8333 | 0.0% | ✗ |
| `R3d_08` (t1) | `c1` | `ok` | 0.875 | 0.0% | ✗ |

### 4.2 定量物理解析 / RK4 真值验证（共 7 项，通过率 0.0%）

| Task (物理模型) | Constraint | 实测与真值对比 | 通过 |
|---|---|---|:---:|
| `R3d_01` (`incline`) | `c1` | `status=ok, detection_rate=0.6786` | ✗ |
| `R3d_02` (`projectile`) | `c1` | `status=ok, detection_rate=0.5, gt_shape_rmse_norm=0.129, apex_range_ratio_meas=0.2685, apex_range_ratio_gt=0.25` | ✗ |
| `R3d_03` (`elastic_collision_1d`) | `c1` | `status=ok` | ✗ |
| `R3d_05` (`bounce`) | `c1` | `status=ok, detection_rate=0.9286` | ✗ |
| `R3d_06` (`projectile`) | `c1` | `status=ok, detection_rate=1.0, gt_shape_rmse_norm=0.3421, apex_range_ratio_meas=0.6937, apex_range_ratio_gt=0.1751` | ✗ |
| `R3d_07` (`incline`) | `c1` | `status=ok, detection_rate=1.0` | ✗ |
| `R3d_09` (`elastic_collision_1d`) | `c1` | `status=objects_missing` | ✗ |

### 4.3 多轮局部防漂移（Turn 1→2 及 Turn 1→3 累积，共 16 项，通过率 56.2%）

| Task (Turn) | Constraint | 相邻 PSNR | 相邻 UCR | Turn1→3 累积 PSNR | Turn1→3 累积 UCR | 通过 |
|---|---|---:|---:|---:|---:|:---:|
| `R3c_01` (t2) | `c4` | 23.12 dB | 0.3015 | N/A dB | N/A | ✗ |
| `R3c_02` (t2) | `c3` | 36.60 dB | 0.0003 | N/A dB | N/A | ✗ |
| `R3c_02` (t3) | `c5` | 39.46 dB | 0.0002 | 33.64 dB | 0.0002 | ✓ |
| `R3c_03` (t2) | `c4` | 36.19 dB | 0.0002 | N/A dB | N/A | ✓ |
| `R3c_03` (t3) | `c6` | 37.26 dB | 0.0002 | 32.88 dB | 0.0013 | ✓ |
| `R3c_04` (t2) | `c4` | 33.01 dB | 0.0287 | N/A dB | N/A | ✓ |
| `R3c_05` (t2) | `c5` | 33.91 dB | 0.0012 | N/A dB | N/A | ✓ |
| `R3c_05` (t3) | `c7` | 36.09 dB | 0.0001 | 29.54 dB | 0.0041 | ✗ |
| `R3c_06` (t2) | `c4` | 35.26 dB | 0.0004 | N/A dB | N/A | ✓ |
| `R3c_07` (t2) | `c3` | 21.64 dB | 0.3612 | N/A dB | N/A | ✗ |
| `R3c_07` (t3) | `c5` | 26.82 dB | 0.1209 | 24.56 dB | 0.2888 | ✗ |
| `R3c_08` (t2) | `c3` | 34.95 dB | 0.0002 | N/A dB | N/A | ✓ |
| `R3c_08` (t3) | `c5` | 36.63 dB | 0.0002 | 30.66 dB | 0.0018 | ✗ |
| `R3c_09` (t2) | `c3` | 31.65 dB | 0.0323 | N/A dB | N/A | ✗ |
| `R3c_10` (t2) | `c3` | 37.65 dB | 0.0003 | N/A dB | N/A | ✓ |
| `R3c_10` (t3) | `c5` | 38.16 dB | 0.0002 | 33.47 dB | 0.0008 | ✓ |

## 5. 极小对比反例表现（Contrast Flip Pairs）

| Pair ID | Task A (Track-1 / Flicker) | Task B (Track-1 / Flicker) | 翻转轴 |
|---|---|---|---|
| `CP_01` | `R1_05` (T1=100.0%, FL=0.0266) | `R3a_09` (T1=0.0%, FL=0.014) | realism_axis (symbolic CAD -> espresso fluid seam) |
| `CP_02` | `R2_05` (T1=Pending / N/A, FL=0.0125) | `R3a_08` (T1=0.0%, FL=0.0171) | precision_axis (pure Tokyo rain scene -> + live vector bar chart) |
| `CP_03` | `R1_09` (T1=0.0%, FL=0.0021) | `R3b_05` (T1=0.0%, FL=0.0284) | realism + keyframe_lock (pure vector logo -> blueprint-to-concrete morph) |
| `CP_04` | `R3a_01` (T1=0.0%, FL=0.0081) | `R3c_01` (T1=0.0%, FL=0.0124) | coupling + edit_turns (1-turn espresso HUD -> 2-turn steam + dial edit) |
| `CP_05` | `R3b_01` (T1=Pending / N/A, FL=0.0169) | `R3c_09` (T1=0.0%, FL=0.0411) | edit_locality (1-turn keyframe morph -> 2-turn mist around bonsai & LCD) |
| `CP_06` | `R2_04` (T1=Pending / N/A, FL=0.022) | `R3d_02` (T1=0.0%, FL=0.0063) | numeric_physics (windy outdoor realism -> calibrated 45-deg ballistic arc) |
| `CP_07` | `R3d_01` (T1=0.0%, FL=0.013) | `R3d_07` (T1=0.0%, FL=0.0124) | physics_parameter (frictionless mu=0.0 a=4.905 -> oak mu=0.15 a=3.631) |
| `CP_08` | `R3c_04` (T1=0.0%, FL=0.0104) | `R3c_05` (T1=0.0%, FL=0.0098) | cumulative_turn_complexity (2-turn dye swap -> 3-turn RK4 pendulum + 0-DiT edit) |

## 6. 关键帧接触表抽样可视化

### `R1_01` (Turn 1, `R1a_stem_derivation`, Track-1: `0.0%`)
![R1_01 接触表](h3_full_v1/contacts/R1_01_t1_D.png)

### `R1_02` (Turn 1, `R1a_stem_derivation`, Track-1: `100.0%`)
![R1_02 接触表](h3_full_v1/contacts/R1_02_t1_D.png)

### `R1_03` (Turn 1, `R1b_data_infographic`, Track-1: `0.0%`)
![R1_03 接触表](h3_full_v1/contacts/R1_03_t1_D.png)

### `R1_04` (Turn 1, `R1c_ui_motion_graphics`, Track-1: `0.0%`)
![R1_04 接触表](h3_full_v1/contacts/R1_04_t1_D.png)

### `R1_05` (Turn 1, `R1d_cad_kinematics`, Track-1: `100.0%`)
![R1_05 接触表](h3_full_v1/contacts/R1_05_t1_D.png)

### `R1_06` (Turn 1, `R1d_cad_kinematics`, Track-1: `Pending / N/A`)
![R1_06 接触表](h3_full_v1/contacts/R1_06_t1_D.png)

### `R1_07` (Turn 1, `R1a_stem_derivation`, Track-1: `0.0%`)
![R1_07 接触表](h3_full_v1/contacts/R1_07_t1_D.png)

### `R1_08` (Turn 1, `R1b_data_infographic`, Track-1: `0.0%`)
![R1_08 接触表](h3_full_v1/contacts/R1_08_t1_D.png)

### `R1_09` (Turn 1, `R1b_data_infographic`, Track-1: `0.0%`)
![R1_09 接触表](h3_full_v1/contacts/R1_09_t1_D.png)

### `R1_10` (Turn 1, `R1c_ui_motion_graphics`, Track-1: `0.0%`)
![R1_10 接触表](h3_full_v1/contacts/R1_10_t1_D.png)

### `R1_11` (Turn 1, `R1c_ui_motion_graphics`, Track-1: `0.0%`)
![R1_11 接触表](h3_full_v1/contacts/R1_11_t1_D.png)

### `R1_12` (Turn 1, `R1d_cad_kinematics`, Track-1: `100.0%`)
![R1_12 接触表](h3_full_v1/contacts/R1_12_t1_D.png)

### `R2_01` (Turn 1, `R2a_human_acting`, Track-1: `Pending / N/A`)
![R2_01 接触表](h3_full_v1/contacts/R2_01_t1_D.png)

### `R3a_02` (Turn 1, `R3a_weak_layer`, Track-1: `0.0%`)
![R3a_02 接触表](h3_full_v1/contacts/R3a_02_t1_D.png)

### `R3b_05` (Turn 1, `R3b_keyframe_interp`, Track-1: `0.0%`)
![R3b_05 接触表](h3_full_v1/contacts/R3b_05_t1_D.png)

### `R3c_01` (Turn 1, `R3c_local_coupled_edit`, Track-1: `0.0%`)
![R3c_01 接触表](h3_full_v1/contacts/R3c_01_t1_D.png)

### `R3c_01` (Turn 2, `R3c_local_coupled_edit`, Track-1: `0.0%`)
![R3c_01 接触表](h3_full_v1/contacts/R3c_01_t2_D.png)

### `R3d_02` (Turn 1, `R3d_global_3d_physics`, Track-1: `0.0%`)
![R3d_02 接触表](h3_full_v1/contacts/R3d_02_t1_D.png)
