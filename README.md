# CodeDiT-Bench

Benchmark for mapping the **capability boundary of Pure Code vs. Pure DiT vs. Code+DiT Hybrid** across 2026 frontier video-generation systems, organized strictly along the Feishu Data-group 6-step plan.

```text
docs/
  01_frontier_landscape.md              Step 1: 2026 frontier Code & DiT failure analysis
  02_taxonomy.md                        Step 2: 3 regimes x 11 subtasks (v0=30 -> v1=60 -> full 200)
  04_evaluation_protocol.md             Step 4: 4-pillar 3-tier evaluation & human calibration
  05_audit_and_pilot_protocol.md        Step 5: expansion, procedural assets, audit & frontier pilot
  06_format_specification.md            Step 6: unified task/asset/submission/report contracts
  07_benchmark_positioning_and_insights.md  Positioning vs. 12 prior benchmarks & 5 Feishu insights
  kemove_h3_feasibility.md              kemove RTX 3090 sd.cpp GGUF MiniMax-H3 deployment log
  BENCHMARK_MASTER_SPEC.md              consolidated overview
schema/                                 task, asset, submission, eval_report JSON Schemas (Draft-07)
assets/                                 12 procedural SVG/PNG/OBJ assets + SHA-256 registry.json
tasks/v1/                               60 Core hand-crafted frontier tasks + manifest.jsonl + 8 contrast_pairs.json
tasks/v1_full/                          120 full frontier tasks + manifest.jsonl + 16 contrast_pairs.json
scripts/                                build_assets.py, task_seed_defs.py, run_local_baselines.py, export_task_review_doc.py, generate_h3_report.py, run_h3_full_bench.py
infra/                                  h3_sdcpp_runner.py (unified Phase 1 + Phase 2 HTTP gateway), h3_phase2_worker.py (ComfyUI ControlNet & Inpainting worker)
audit/                                  quality_audit.py, human_calibration.py, paper LaTeX tables, taxonomy_overview.svg, benchmark_explorer.html
eval/                                   physics_gt, video_io, trackers, preservation (cumulative UCR), ocr_eval (+ temporal order), roi_crops, video_metrics (flow/sharpness/CLIP/DINOv2/anomalies), scoring (symmetric AND bottleneck gate + RSI feedback), vlm_judge (blind calibrated fal/gemini/openai_compat/anthropic), pairwise_elo (dual-MP4 AB/BA BT-Elo), run_eval, compare_systems (paired bootstrap + contrast flip + cross-judge audit)
survey/                                 95-entry verified literature CSV + survey reports
build_v1.py / build_v1_full.py / validate.py / test_eval.py
```

## Quick Verification & Usage
```bash
python scripts/build_assets.py
python build_v1.py && python build_v1_full.py
python validate.py --split all
python test_eval.py
python scripts/run_local_baselines.py
python audit/human_calibration.py --self-test --emit-split
python audit/quality_audit.py && python audit/build_explorer.py
python scripts/export_task_review_doc.py
python -m eval.run_eval --tasks tasks/v1 --submissions submissions/<system_id> --out reports/<system_id>
python -m eval.compare_systems --reports reports/sysA reports/sysB --tasks tasks/v1 --out reports/boundary_matrix.md
```

> **在线 VLM 裁判配置（使用前必读）**：如需启用主裁判（默认 `gpt-6.3-astra`），请先将 [`.env.example`](.env.example) 复制为 `.env`，并**替换为你自己的 API 接口链接 (`VLM_API_BASE`) 与密钥 (`VLM_API_KEY`)**（`.env` 已被 `.gitignore` 忽略，切勿提交真实 Key）。调试阶段建议用 `python scripts/run_real_samples_eval.py --only R1_01,R1_05,R2_01,R3a_01 --vlm-backend openai_compat --arena-backend openai_compat --usd-budget 5.0` 先测小样本（内置 `cache/` 哈希缓存防重复扣费）。

## Key Deliverables & Documentation Index (`v1_full`: 120 Tasks / 755 Rubrics / 16 Contrast Pairs)
1. **统一评测方案定稿（v3：融合 `zihan` 盲评校准 + CLIP/DINOv2/光流 + 对称 AND 短板门控 + RSI 诊断 + 双视频 Pairwise BT-Elo）**: [`docs/EVALUATION_PLAN_FINAL.md`](docs/EVALUATION_PLAN_FINAL.md) · [`docs/04_evaluation_protocol.md`](docs/04_evaluation_protocol.md) · [`docs/SCORING_WORKFLOW_GUIDE.md`](docs/SCORING_WORKFLOW_GUIDE.md)
2. **交互式人类评审与盲测校准工作台**: [`audit/eval_workbench.html`](audit/eval_workbench.html) · [`audit/benchmark_explorer.html`](audit/benchmark_explorer.html) · [`audit/human_calibration.py`](audit/human_calibration.py)
3. **MiniMax-H3 服务与接口文档（无鉴权直连 `server39` GPU 1）**: [`docs/H3_API_GUIDE.md`](docs/H3_API_GUIDE.md) · [`infra/h3_sdcpp_runner.py`](infra/h3_sdcpp_runner.py) · [`infra/h3_phase2_worker.py`](infra/h3_phase2_worker.py)
4. **Benchmark 题目评审全文档（120 题全量）**: [`docs/BENCHMARK_TASK_REVIEW_FULL.md`](docs/BENCHMARK_TASK_REVIEW_FULL.md)
5. **Pure-DiT（MiniMax-H3）实测评测文档与样例展示**: [`docs/H3_BENCH_EVAL_REPORT.md`](docs/H3_BENCH_EVAL_REPORT.md) · [`docs/h3_full_v1/summary.md`](docs/h3_full_v1/summary.md) · [`docs/H3_SAMPLES_SHOWCASE.md`](docs/H3_SAMPLES_SHOWCASE.md) · [`docs/h3_samples/`](docs/h3_samples/)

