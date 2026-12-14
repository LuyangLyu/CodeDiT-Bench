# Step 6：题目、环境、评测统一格式规范（Data / Method / Infra 接口协议）

> 对应飞书规划：**Data 组 Step 6（文档标黄重点）**——“确定好题目、环境、评测的格式规范与统一，可以参考下一些高水平的相近领域论文都是怎么规范的”。
>
> 参考对标：`VBench-2.0`（目录+提示词套件）、`CodeVid-Bench`（多图多轮参照）、`FrontierVideo`（源工程+MP4 双交付与对象契约）、`BlenderWorld`（二值原子 Rubric）、`ChatVE-Bench`（多轮轨迹检查清单）。

---

## 1. 仓库标准目录结构

```text
CodeDiT-Bench/
├── docs/
│   ├── 01_frontier_landscape.md       # Step 1 前沿断点综述
│   ├── 02_taxonomy.md                 # Step 2 分类树与题量规划
│   ├── 04_evaluation_protocol.md      # Step 4 三级四维评测协议
│   ├── 05_audit_and_pilot_protocol.md # Step 5 扩充、审计与试跑协议
│   ├── 06_format_specification.md     # Step 6 本统一规范
│   └── kemove_h3_feasibility.md       # 算力与 H3 部署实测记录
├── schema/
│   ├── task.schema.json               # 1. 题目格式规范（Draft-07）
│   ├── asset.schema.json              # 2. 外部资产清单规范
│   ├── submission.schema.json         # 3. 系统提交物规范（对齐 Infra HTTP 字段）
│   └── eval_report.schema.json        # 4. 评测输出报告规范（供 Leaderboard / RSI 读取）
├── assets/
│   └── registry.json                  # 外部 CC0/自生成资产索引与 SHA256
├── tasks/
│   └── v0/                            # R1_01..R3d_04.json + manifest.jsonl（公开无 GT）
├── eval/                              # 统一评测 CLI 与模块（python -m eval.run_eval）
├── submissions/<system_id>/           # 被测系统输出目录
├── reports/<system_id>/               # 评测产出 results.json + summary.md + contacts/
├── build_v0.py / validate.py / test_eval.py
```

---

## 2. 四份核心 JSON Schema 规范

### 2.1 题目规范（`schema/task.schema.json`）
* **ID 命名**：`^R(1|2|3[a-d])_[0-9]{2}$`（如 `R1_01`、`R2_03`、`R3c_02`）。
* **核心字段**：
  * `regime`（`R1_pure_code | R2_pure_dit | R3_hybrid`）、`subtask`（11 个子类之一）、`axes`（精确轴、写实轴、耦合度、时长档、编辑轮次、资产类型）。
  * `video`：`duration_s`、`fps`、`resolution`（`[W, H]`）。
  * `turns[]`：每轮含 `turn_id`、`instruction`（中立自然语言）、`constraints[]`（带 `verifier` 与 `tolerance`）、`rubrics[]`（$\ge 5$ 条原子 Yes/No 问题）；`turn_id >= 2` 强制包含 `preserve[]` 与 `preserve_region` 约束。
  * `physics_ref`（仅物理定量题）：仿真模型名称与参数字典。
  * `frontier_failure_analysis` & `hypothesis`：**内部审计字段，生成公开 `manifest.jsonl` 时自动剥离**，防止泄露给被测 Harness/Pipeline。

### 2.2 资产规范（`schema/asset.schema.json`）
* 记录 `asset_id`、`type`（`image|video|mesh|svg|font|audio`）、`path`、`license`（仅限 `CC0|MIT|Apache-2.0|procedural`）、`sha256`、`source_url`。

### 2.3 环境与提交物规范（`schema/submission.schema.json`）
被测 Pipeline / Method Harness 针对每个 `(task_id, turn_id)` 在 `submissions/<system_id>/` 下交付：
1. 视频文件：`<task_id>_t<turn_id>.mp4`（H.264 / `yuv420p`）。
2. 提交元数据：`<task_id>_t<turn_id>.json`：
   * 必填：`task_id`、`workflow`（`C|D|H1..H6`）、`system`（具体模型/工具链名，如 `ClaudeOpus+Manim`、`MiniMax-H3`、`CodeBase+H3-Inpaint`）、`turn_id`、`video_path`、`compute_proxy`。
   * 可选：`source_project`（代码/工程目录，用于验证“改稿 0 DiT 重算”）、`video_meta`、`infra_meta`（直接对齐飞书 Infra HTTP 服务统一返回的 `model`、`gpu_seconds`、`wall_seconds`、`width`、`height`、`frames`）。
   * `compute_proxy`：网络无关确定性代理（`dit_calls`、`dit_frames_generated`、`dit_pixel_fraction`、`frames_reused_from_prev_turn`、`code_iterations`、`code_lines`、`llm_tokens_in`、`llm_tokens_out`）。

### 2.4 评测输出规范（`schema/eval_report.schema.json`）
评测脚本输出统一 `results.json`，除汇总外还可用于 **Method 组 RSI（从错误中学习）** 闭环消费：
* 含 `schema_version`、`system_id`、`n_evaluated`、`regime_summary`、`subtask_summary`、`results[]`（每条含 `track1_pass_rate`、`vlm_completion_rate`、`realism_0_1`、`accuracy_aware_score`、`joint_pass`、以及各 `constraints` 明细和 `contact_sheet` 路径）。

---

## 3. 与 Method 组 Harness / Infra 服务的对接命令

1. **生成/获取公开题目清单（无 GT 泄露）**：读取 `tasks/v0/manifest.jsonl`。
2. **校验提交目录格式**：
   ```bash
   python -m eval.run_eval --tasks tasks/v0 --submissions submissions/<system_id> --out reports/<system_id> --vlm-backend none
   ```
3. **跨系统生成能力边界对比表（输出飞书可用 Markdown 矩阵）**：
   ```bash
   python -m eval.compare_systems --reports reports/pure_code reports/h3_t2v reports/hybrid_router --out reports/boundary_matrix.md
   ```
