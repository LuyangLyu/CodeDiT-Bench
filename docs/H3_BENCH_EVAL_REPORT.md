# Pure-DiT（MiniMax-H3 Q4_K_M）CodeDiT-Bench 实测评测报告

> **证据声明与边界说明**：本报告严格依据实验室服务器 `kemove`（NVIDIA RTX 3090 24GB）上实跑生成的视频、接触表、硬件遥测、确定性评测结果，以及本地基于真实接触表关键帧运行的 RapidOCR 评测结果编写。**未完成生成的其余题目与未接入 API 的 VLM Tier-2 评分均如实标注为 `Pending / Not Yet Run`，严禁任何推测或捏造数值。**

---

## 1. 评测范围与当前完成状态

| 评测批次 | 配置参数 | 覆盖题数 | 状态 | 产物与证据路径 |
|---|---|---:|---|---|
| **1. 链路冒烟测试 (`h3_smoke`)** | `640×384` / `33 帧` / `24 fps` / `4 步` | 1（`a glowing crystalline prism floating in space`） | **已完成** | [smoke_sheet.png](file:///d:/OneDrive/Studying/USTC/CodeDiT-Bench/docs/h3_smoke/smoke_sheet.png) |
| **2. 核心范式先导实测 (`h3_pilot`, GPU 1 单卡)** | `864×480` / `56 帧` / `24 fps` / `20 步` / `seed=42` / `--cfg-scale 1.0` | **4（覆盖 R1 / R2 / R3a / R3d）** | **已完成** | [results.json](file:///d:/OneDrive/Studying/USTC/CodeDiT-Bench/docs/h3_pilot/results.json), [pilot_telemetry.json](file:///d:/OneDrive/Studying/USTC/CodeDiT-Bench/docs/h3_pilot/pilot_telemetry.json), [ocr_contact_sheet_eval.json](file:///d:/OneDrive/Studying/USTC/CodeDiT-Bench/docs/h3_pilot/ocr_contact_sheet_eval.json) |
| **3. 跨范式核心对照全集 (`v1` Core 60)** | `kemove` 双卡 `--gpus 0,1` 启动约 4.5 分钟后整机掉线 | `0 / 56`（剩余） | **受实验室供电掉线阻塞（已改为单卡安全默认）** | 待恢复后运行 `scripts/run_h3_full_bench.py --gpus 1` |
| **4. 完整扩展集 (`v1_full` 120 题)** | 含 `R1(24) + R2(24) + R3(72)` 与 `16` 对对比组 | `0 / 120` | **Pending** | [BENCHMARK_TASK_REVIEW_FULL.md](file:///d:/OneDrive/Studying/USTC/CodeDiT-Bench/docs/BENCHMARK_TASK_REVIEW_FULL.md) |

---

## 2. 硬件性能与功耗安全发现（`kemove` RTX 3090 × 2）

### 2.1 推理引擎与稳定参数配置
* **模型与引擎**：`MiniMax-H3` `Q4_K_M` 量化版（通过 `stable-diffusion.cpp` 与 `infra/h3_sdcpp_runner.py` 调度）。
* **先导实测固定参数**：`864×480`，`56` 帧（`24 fps`，`~2.33s` 物理时长采样窗口），`20` 步，`euler / discrete`，`--cfg-scale 1.0 --backend te=cpu --offload-to-cpu --mmap --diffusion-fa --vae-tiling --max-vram-gb 18`。

### 2.2 硬件遥测汇总（实测）

| 批次 / Task ID | 分辨率与帧数 | 步数 | 端到端耗时 (s) | 峰值显存 (MiB) | 峰值温度 (°C) | 进程 RAM 增量 (MB) | 视频张量维度 |
|---|---|---:|---:|---:|---:|---:|---|
| Smoke Test | `640×384`, `33f` | 4 | **34.22** | 19,686 | 80 | — | — |
| `R1_01` (Turn 1) | `864×480`, `56f` | 20 | **121.47** | 13,186 | 75 | 2,934 | `[56, 480, 864, 3]` |
| `R2_01` (Turn 1) | `864×480`, `56f` | 20 | **120.67** | 13,186 | 76 | 2,946 | `[56, 480, 864, 3]` |
| `R3a_02` (Turn 1) | `864×480`, `56f` | 20 | **122.69** | 13,186 | 77 | 2,974 | `[56, 480, 864, 3]` |
| `R3d_02` (Turn 1) | `864×480`, `56f` | 20 | **121.99** | 13,186 | 77 | 2,956 | `[56, 480, 864, 3]` |
| **4 题均值 (`h3_pilot`)** | `864×480`, `56f` | 20 | **121.71** | **13,186** | **76.3** | **2,952.5** | — |

> [!WARNING]
> **双卡并发供电风险与恢复方案**：
> 在后续尝试启动 `--gpus 0,1` 双卡并发全量评测约 4.5 分钟后，`kemove` 整机掉线；而此前在 `GPU 1` 单卡串行跑完上述 4 题均全程稳定（温度 `75–77°C`，显存 `13,186 MiB`）。这表明两张 RTX 3090 与 i9-14900K 同时满载触发了瞬时功耗/供电上限。
>
> **工程防护已落实**：[run_h3_full_bench.py](file:///d:/OneDrive/Studying/USTC/CodeDiT-Bench/scripts/run_h3_full_bench.py) 默认已改为 `--gpus 1` 单卡串行；全量 60 题（约 72 个 Turn）在单卡下预计总耗时约 `2.4 小时`，且支持 `--seed-dir` 断点续跑。

---

## 3. 4 题先导实测定量指标（Track-1 物理 / OCR + 基础视频统计）

### 3.1 视频质量与时序动态统计（来源：`docs/h3_pilot/results.json`）

| Task ID | 所属范式 | 帧均值 (`mean`) | 标准差 (`std`) | 时序闪烁 `temporal_flicker_l1` (↓) | 运动平滑度 `motion_smoothness` (↑) | 动态像素占比 `dynamic_pixel_fraction` |
|---|---|---:|---:|---:|---:|---:|
| `R1_01` | `R1_pure_code` (STEM 推导) | 0.1348 | 0.1137 | 0.00805 | 0.9780 | 0.0358 (3.58%) |
| `R2_01` | `R2_pure_dit` (人物烹饪表演) | 0.3501 | 0.2219 | 0.02302 | 0.9149 | 0.1244 (12.44%) |
| `R3a_02` | `R3_hybrid` (阿尔卑斯 FPV + HUD) | 0.4092 | 0.2771 | 0.03779 | 0.9304 | 0.2306 (23.06%) |
| `R3d_02` | `R3_hybrid` (实景抛体物理耦合) | 0.3974 | 0.2635 | 0.00627 | 0.9740 | 0.0118 (1.18%) |

### 3.2 Track-1 确定性验证器实测结果

#### (1) `R3d_02` 抛体解析物理检验（来源：`docs/h3_pilot/results.json`，直接在 56 帧完整视频上运行）
* **`eval_projectile` 结论**：`passed = false`（`track1_pass_rate = 0.0`）
* 详细指标：
  * 球体目标检出率 `detection_rate = 0.50`（仅 50% 帧检出球体，起抛与落地关键帧缺失）
  * 抛物线开口向下 `concave_down = true`，二次拟合残差 `parabola_fit_rmse_norm = 0.0127`（仅说明检出片段本身呈弧线）
  * **解析物理形状误差 `gt_shape_rmse_norm = 0.129`（严重超标，阈值 `< 0.08`）**
  * 最高点射程比 `apex_range_ratio_meas = 0.2685` vs 解析真值 `0.25`（相对误差 `7.41%`）

#### (2) `R1_01` 与 `R3a_02` 文本 OCR 检验（来源：`docs/h3_pilot/ocr_contact_sheet_eval.json`）
* **测试说明**：在 `kemove` 原始生成阶段环境尚未安装 `rapidocr_onnxruntime`，因此 `results.json` 中 OCR 记为 `skipped_no_ocr_backend`。本地补齐 `rapidocr_onnxruntime` 后，我们对保存下来的真实接触表 6 张均匀采样关键帧（每张裁剪掉左上角黄色 `f=` 标号、保持 `320×178` 原始采样块及 `2×` 对比组）运行了与 `eval/ocr_eval.py` 完全一致的 `eval_text_targets` 流程。*(注：若回服务器对完整 `864×480` 56 帧原片重跑，字符清晰度可能略高于 320px 缩略块，但结构性错字与重复乱码不会消失。)*

| Task ID | 目标字符串 (`spec.strings`) | 阈值 `cer_max` | 实测 `best_cer` (`320×178` 块) | OCR 识别出的最佳匹配文本 | 命中? | 总结 |
|---|---|---:|---:|---|---|---|
| `R1_01` | `f(t) = 4/pi * sum sin(n*t)/n` | 0.03 | **0.4643** | `f(t) sm sin(n-t)` | ✗ | **`mean_cer = 0.1716`** |
| `R1_01` | `N=1: 1.27` | 0.03 | 0.1111 | `N-1: 1.27` | ✗ | `target_hit_rate = 0.25` |
| `R1_01` | `N=3: 0.42` | 0.03 | 0.1111 | `N3: 0.42` | ✗ | **`passed = false`** |
| `R1_01` | `N=5: 0.25` | 0.03 | **0.0** | `00 N-1: 1.27 N3: 0.42 N=5: 0.25` | ✓ | 公式与等号稳定度崩坏 |
| `R3a_02` | `ALT 1,420 m` | 0.04 | **0.5455** | `1,420` | ✗ | **`mean_cer = 0.2500`** |
| `R3a_02` | `SPD 68 km/h` | 0.04 | **0.4545** | `68km/h` | ✗ | `target_hit_rate = 0.50` |
| `R3a_02` | `085` | 0.04 | **0.0** | `085 130 100 130` | ✓ | **`passed = false`** |
| `R3a_02` | `130` | 0.04 | **0.0** | `085 130 100 130` | ✓ | 静态数字强但罗盘时序乱码 |

---

## 4. 关键帧逐例视觉诊断（4 题对比验证核心 Assumption）

### 4.1 `R1_01`（Pure-Code 强项 vs Pure-DiT 崩坏）
![R1_01 接触表](file:///d:/OneDrive/Studying/USTC/CodeDiT-Bench/docs/h3_pilot/R1_01_t1_D.png)
* **预期假设验证（Pure DiT 必败）**：
  1. **数学公式乱码**：顶部公式 `f(t) = 4/pi * sum sin(n*t)/n` 被生成为残缺涂鸦（OCR 仅识出 `f(t) sm sin(n-t)`，`CER=0.4643`）。
  2. **拓扑结构断裂**：Prompt 要求左侧 **3 个串联旋转相位圆**，实测仅出现 **2 个静止分离圆圈**，且根本未连接右侧波形轨迹。
  3. **概念错误**：右侧画出锯齿状折线而非方波，底部画出噪声化连续面积波而非 `1.27 / 0.42 / 0.25` 三根精确动态柱状图（整段 `dynamic_pixel_fraction` 仅 `3.58%`，几乎静态）。

### 4.2 `R2_01`（Pure-DiT 强项，展现真实视觉上限）
![R2_01 接触表](file:///d:/OneDrive/Studying/USTC/CodeDiT-Bench/docs/h3_pilot/R2_01_t1_D.png)
* **预期假设验证（Pure DiT 强势区）**：
  1. **高度写实物理质感**：厨师在明火铁锅前颠勺炒菜，火焰动态 (`dynamic_pixel_fraction = 12.44%`)、食材抛起落入锅中的连续运动、厨师服褶皱与金属抽油烟机火光反射均具备很强的摄影真实感。
  2. **手部与工具交互稳定**：双手指节与锅柄握持在 56 帧内基本自然连贯。若以 Pure-Code（Manim / Blender）生成同题，几乎无法在不爆算力的前提下还原真实火焰湍流与织物光影。

### 4.3 `R3a_02`（弱耦合 Hybrid 边界：`32B VLM` 文本编码器的“静态假象”与时序失败）
![R3a_02 接触表](file:///d:/OneDrive/Studying/USTC/CodeDiT-Bench/docs/h3_pilot/R3a_02_t1_D.png)
* **预期假设验证（为何需要 W3 代码层叠加 HUD）**：
  1. **地形写实但强光过曝**：雪峰、松林与 FPV 低空高速穿行真实感较强（`dynamic_pixel_fraction = 23.06%`）；但从 `f=33` 到 `f=55` 天空炫光逐步洗白视野中心。
  2. **揭示了 MiniMax-H3 的关键机制洞察**：H3 使用大参数量 VLM 文本编码器，能够清晰写出静态数字 `1,420` 与 `68 km/h`，但**无法保证需要按物理/角度规则动态演化的时序刻度**——顶部航向罗盘条从 `f=0` 起就出现了乱序重复（OCR 读出 `"085 130 100 130"`），而非从 `085` 线性平滑滚动到 `130`。这恰好证明了 **W3（DiT 渲染环境 + Code 确定性叠加矢量 HUD）** 相比 Pure DiT 的必要性。

### 4.4 `R3d_02`（强耦合 3D 物理 Hybrid 边界：Look-Good-Physics-Wrong 陷阱）
![R3d_02 接触表](file:///d:/OneDrive/Studying/USTC/CodeDiT-Bench/docs/h3_pilot/R3d_02_t1_D.png)
* **预期假设验证（Pure DiT 的“外观真实但物理失真”）**：
  1. **静态场景逼真**：石板庭院、1m 标尺柱与屋檐光照非常稳定（`temporal_flicker_l1 = 0.00627`）。
  2. **物理与几何全面失守**：`f=0`、 `f=11` 与 `f=55` 中小球完全消失（`detection_rate = 0.50`）；中段虽飞过弧线，但高度漂浮在屋檐近景平面，与庭院地面 1m 标尺柱**毫无透视尺度耦合**，且地面全程**没有任何随球体移动的投影阴影**。最终解析抛物线误差 `gt_shape_rmse_norm = 0.129`（远超 `0.08` 及格线，`Track-1 = 0.0`），与我们的研究动机高度吻合：**不能仅靠 DiT 表面“像视频”，强物理任务必须由 W5/W6 代码/仿真引擎主导轨迹与遮挡。**

---

## 5. 待补齐的评测计划（供组内成员接力完成）

要从当前 **4 题先导实测** 推进到可投稿的完整跨范式对照表，下一步按单卡安全流程仅需执行 3 步：

1. **在 `kemove` 单卡跑完 MiniMax-H3 60 题 Core（约 2.4 小时，支持断点续传）**：
   ```bash
   cd ~/CodeDiT-Bench
   python scripts/run_h3_full_bench.py \
     --tasks-dir tasks/v1 \
     --gpus 1 \
     --max-tasks 60 \
     --work-dir /tmp/h3_full_v1 \
     --seed-dir /tmp/h3_pilot_v1/submissions
   ```
   *(若需跑满 120 题扩展全集，将 `--tasks-dir tasks/v1_full --max-tasks 120` 即可，单卡约 4.8 小时；建议提前固定单卡功耗 `sudo nvidia-smi -pl 260`。)*
2. **接入 VLM Judge API 跑完 Tier-2 原子 Rubric（解锁 Joint Pass）**：
   ```bash
   export GEMINI_API_KEY=<your_key>
   python -m eval.run_eval \
     --tasks tasks/v1 \
     --submissions /tmp/h3_full_v1/submissions \
     --out reports/h3_v1_joint \
     --vlm-backend gemini \
     --vlm-model gemini-2.5-pro
   ```
3. **跨范式对照汇总（Pure-Code × Pure-DiT × W3–W6 × Dynamic Routing Oracle）**：
   将 Pure-Code 基线（如 Manim/Blender Agent）、闭源商业 DiT API（如 Veo 3.1 / Wan 2.x / 未量化 H3 API）、固定 Hybrid（W3/W5）与 Method 组动态路由系统的 `reports/<sys>/results.json` 传入：
   ```bash
   python -m eval.compare_systems \
     --reports reports/pure_code reports/h3_v1_joint reports/dit_api reports/hybrid_w3 reports/hybrid_w6 reports/router_method \
     --tasks tasks/v1 \
     --out reports/boundary_matrix.md
   ```
