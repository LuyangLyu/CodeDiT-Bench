# CodeDiT-Bench 总体设计方案与规范总览（Feishu Data 组 Step 1–6）

> 目标：面向 **2026 前沿 Code & DiT 模型**（Claude/GPT/Gemini + Manim/Remotion/Three.js/Blender vs. MiniMax-H3/Veo 3.1/Seedance 2.5/Wan 2.x），构建可支撑顶会论文的 **Code × DiT × Hybrid 能力边界 Benchmark**。
>
> 仓库目录：`d:\OneDrive\Studying\USTC\CodeDiT-Bench\`（已扩充至 **v1 60 题 + 8 极小对比对 + 12 资产 + 交互审查台**）

## 文档索引（已按飞书 Data 组 6 步 + 文献定位落地）

| 飞书步骤 | 对应文档 / 产物 | 核心内容摘要 |
|---|---|---|
| **Step 1：大规模调研** | [01_frontier_landscape.md](file:///d:/OneDrive/Studying/USTC/CodeDiT-Bench/docs/01_frontier_landscape.md) + [benchmark_matrix.csv](file:///d:/OneDrive/Studying/USTC/CodeDiT-Bench/survey/benchmark_matrix.csv) | 95 篇核验文献；剖析 2026 前沿 Pure Code（Code2Video-Compass/FrontierVideo/BlenderWorld）与 Pure DiT（RigidBench/VTR-Bench/VideoPhy-2/ChatVE-Bench）的真实断点，明确与 CodeV / VideoCoCo 的差异 |
| **Step 2：任务分类与题量** | [02_taxonomy.md](file:///d:/OneDrive/Studying/USTC/CodeDiT-Bench/docs/02_taxonomy.md) | 3 大阵营（`R1_pure_code` / `R2_pure_dit` / `R3_hybrid`）× **11 个细分子类**（其中 Hybrid 按 W3 分层 / W4 关键帧 / W5 局部强交互+多轮改稿 / W6 全局 3D 物理细分）；v0=30 题 → **v1=60 题（12+12+36 + 8 对比对）** → 远期 200 题 |
| **Step 3：前沿题库与资产** | [build_v0.py](file:///d:/OneDrive/Studying/USTC/CodeDiT-Bench/build_v0.py) + [build_v1.py](file:///d:/OneDrive/Studying/USTC/CodeDiT-Bench/build_v1.py) + [build_assets.py](file:///d:/OneDrive/Studying/USTC/CodeDiT-Bench/scripts/build_assets.py) | 12 项自生成可校验多模态资产（4 SVG + 4 PNG + 4 3D OBJ，带 SHA-256）、60 道人工深挖前沿题（380 条原子 Rubric）、8 组极小对比反例 [contrast_pairs.json](file:///d:/OneDrive/Studying/USTC/CodeDiT-Bench/tasks/v1/contrast_pairs.json) |
| **Step 4：评测与判别验证** | [04_evaluation_protocol.md](file:///d:/OneDrive/Studying/USTC/CodeDiT-Bench/docs/04_evaluation_protocol.md) + `eval/` + [run_local_baselines.py](file:///d:/OneDrive/Studying/USTC/CodeDiT-Bench/scripts/run_local_baselines.py) | 4 大支柱（可控 / 真实感 / 跨层光影与 **Turn 1→3 累积 UCR** & 重算代理 / Accuracy-Aware 联合分 + Dynamic Routing Oracle）；CPU 端到端合成对照已验证评估器区分度 |
| **Step 5：审计、交互看板与部署** | [05_audit_and_pilot_protocol.md](file:///d:/OneDrive/Studying/USTC/CodeDiT-Bench/docs/05_audit_and_pilot_protocol.md) + [quality_audit.py](file:///d:/OneDrive/Studying/USTC/CodeDiT-Bench/audit/quality_audit.py) + [benchmark_explorer.html](file:///d:/OneDrive/Studying/USTC/CodeDiT-Bench/audit/benchmark_explorer.html) | 静态/SHA-256/物理 `<1%` 审计、顶会 LaTeX `booktabs` 表格、4 页签独立浏览器审查工作台；`kemove` 通过 `sd.cpp`（CUDA 12.9 + GGUF Q4_K + CPU offload）已实测跑通 H3 冒烟，见 [kemove_h3_feasibility.md](file:///d:/OneDrive/Studying/USTC/CodeDiT-Bench/docs/kemove_h3_feasibility.md) |
| **Step 6：格式规范统一** | [06_format_specification.md](file:///d:/OneDrive/Studying/USTC/CodeDiT-Bench/docs/06_format_specification.md) + `schema/*.json` | 4 份标准 Draft-07 Schema（`task` / `asset` / `submission` / `eval_report`），兼容 [h3_sdcpp_runner.py](file:///d:/OneDrive/Studying/USTC/CodeDiT-Bench/infra/h3_sdcpp_runner.py) 与 Method 组 Harness/RSI 消费 |
| **Step 7：文献定位与课题 Insight** | [07_benchmark_positioning_and_insights.md](file:///d:/OneDrive/Studying/USTC/CodeDiT-Bench/docs/07_benchmark_positioning_and_insights.md) | 对位 12 篇代表性前人基准，凝练三维能力相图、Intra-Hybrid 动态路由增益、8 极小对比对与防偏置联合评估等 5 大核心研究 Insight |

---

## 组内分工对齐建议（Data × Method × Infra）

1. **Data 组（`luyang, zihan, Tianfei, Yongxuan`）**：
   - 先用本次重构后的 30 道 v0 种子题与 `zihan`、师姐过一遍难度与分类边界。
   - 优先补齐 OCR 后端（在具备环境的机器安装 `easyocr` / `paddleocr`）并确认 VLM Judge API 选型，随后按 `02_taxonomy.md` 分头把 `R1`/`R2`/`R3a–d` 从 30 题扩充到 200 题。
2. **Infra 组（`zhipeng`）**：
   - MiniMax-H3（及 `H3-ControlNet` / `inpainting`）需在学校大卡机或华为侧部署，按 `submission.schema.json` 的 `infra_meta` 对齐输出，生成 `submissions/<system_id>/` 后即可一键调用 `python -m eval.run_eval`。
3. **Method 组（`Tianfei, Yongxuan, zhipeng`）**：
   - `harness` 只需读取无 GT 泄露的 `tasks/v1/manifest.jsonl`（60 题 Core）或 `tasks/v1_full/manifest.jsonl`（120 题全集），输出 `<task_id>_t<turn>.mp4` + `.json`，即可直接复用 `eval/run_eval.py` 与 `eval/compare_systems.py` 自动产出能力边界矩阵与错误反馈（供 RSI 使用）。

## 新增全量交付与文档索引（v1_full: 120 题 / 755 条 Rubric / 16 对 Contrast Pairs）
- **H3 接口与单卡部署文档**：[`docs/H3_API_GUIDE.md`](H3_API_GUIDE.md)（对应 [`infra/h3_sdcpp_runner.py`](../infra/h3_sdcpp_runner.py) HTTP API 与单卡安全模式）。
- **Benchmark 题目评审全文档**：[`docs/BENCHMARK_TASK_REVIEW_FULL.md`](BENCHMARK_TASK_REVIEW_FULL.md)（导出自 `tasks/v1_full` 全部 120 题，配套 [`audit/human_calibration.py`](../audit/human_calibration.py) 与 [`audit/calibration_split_24tasks.json`](../audit/calibration_split_24tasks.json)）。
- **纯 H3（MiniMax-H3 Q4_K_M）先导评测报告**：[`docs/H3_BENCH_EVAL_REPORT.md`](H3_BENCH_EVAL_REPORT.md)（汇总 `kemove` RTX 3090 4 题先导实测、RapidOCR 实测、物理 Track-1 实测及单卡断点续传指南）。
- **易读版完整评分流程指南**：[`docs/SCORING_WORKFLOW_GUIDE.md`](SCORING_WORKFLOW_GUIDE.md)。
