#!/usr/bin/env python3
"""Export Deliverable 2: complete human-readable Benchmark Task Review Catalog (120 tasks).

Generates `docs/BENCHMARK_TASK_REVIEW_FULL.md` summarizing:
  - Dataset architecture (`v0=30` -> `v1=60 Core` -> `v1_full=120`) & scoring link
  - All 16 Minimal-Contrast Capability-Flip Pairs
  - All 12 SHA-256 verified procedural multimodal assets
  - Full reviewable listing of all 120 tasks (instructions, constraints, physics GT,
    atomic binary rubrics, frontier failure analysis, and blind-audit checkbox)
"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _split_tag(tid: str, v0_ids: set[str], v1_ids: set[str]) -> str:
    if tid in v0_ids:
        return "v0 + v1 + v1_full"
    if tid in v1_ids:
        return "v1 (Core) + v1_full"
    return "v1_full"


def main() -> int:
    v0_ids = {p.stem for p in (ROOT / "tasks" / "v0").glob("R*.json")}
    v1_ids = {p.stem for p in (ROOT / "tasks" / "v1").glob("R*.json")}
    full_files = sorted((ROOT / "tasks" / "v1_full").glob("R*.json"))
    tasks = [json.loads(p.read_text(encoding="utf-8")) for p in full_files]

    cp = json.loads((ROOT / "tasks" / "v1_full" / "contrast_pairs.json").read_text(encoding="utf-8"))["pairs"]
    reg = json.loads((ROOT / "assets" / "registry.json").read_text(encoding="utf-8"))["assets"]

    regimes = Counter(t["regime"] for t in tasks)
    subtasks = Counter(t["subtask"] for t in tasks)
    n_rubrics = sum(len(tr["rubrics"]) for t in tasks for tr in t["turns"])
    n_turns = sum(len(t["turns"]) for t in tasks)

    lines: list[str] = [
        "# CodeDiT-Bench 题目评审全文档（交付件 2：`v0` 30 题 · `v1 Core` 60 题 · `v1_full` 120 题）",
        "",
        "> 配套交互评审看板：[benchmark_explorer.html](file:///d:/OneDrive/Studying/USTC/CodeDiT-Bench/audit/benchmark_explorer.html)（推荐浏览器打开第 4 页签直接勾选并导出 JSON）｜ 完整评分流程：[SCORING_WORKFLOW_GUIDE.md](file:///d:/OneDrive/Studying/USTC/CodeDiT-Bench/docs/SCORING_WORKFLOW_GUIDE.md) ｜ 文献定位：[07_benchmark_positioning_and_insights.md](file:///d:/OneDrive/Studying/USTC/CodeDiT-Bench/docs/07_benchmark_positioning_and_insights.md)",
        "",
        "---",
        "",
        "## 1. 题库总体规模与分布",
        "",
        f"* **总题量（`v1_full`）**：**{len(tasks)} 题**（共 **{n_turns}** 个对话轮次、**{n_rubrics}** 条原子二值 Yes/No Rubric）",
        f"* **三大阵营分布（严格 20% / 20% / 60%）**：`R1_pure_code = {regimes['R1_pure_code']}` 题 · `R2_pure_dit = {regimes['R2_pure_dit']}` 题 · `R3_hybrid = {regimes['R3_hybrid']}` 题",
        "* **盲审抽样校准集**：[calibration_split_24tasks.json](file:///d:/OneDrive/Studying/USTC/CodeDiT-Bench/audit/calibration_split_24tasks.json)（从 120 题中按 11 个子类分层抽取 20% = 24 题，供 3 名标注员互盲复核计算 Krippendorff's $\\alpha$）",
        "",
        "| 子类 | 对应范式 / 管线 | 题量 |",
        "|---|---|---:|",
    ]
    for sub in sorted(subtasks.keys()):
        lines.append(f"| `{sub}` | {'Code 优势' if sub.startswith('R1') else ('DiT 优势' if sub.startswith('R2') else 'Hybrid')} | {subtasks[sub]} |")

    lines.extend([
        "",
        "## 2. 16 组极小对比反例（Minimal-Contrast Capability-Flip Pairs）",
        "",
        "| Pair ID | Task A | Task B | 控制翻转轴 | 预期能力翻转方向 | 核心研究 Insight |",
        "|---|---|---|---|---|---|",
    ])
    for p in cp:
        lines.append(
            f"| **{p['pair_id']}** | `{p['task_a']}` | `{p['task_b']}` | {p['flip_axis']} | `{p['expected_flip']}` | {p['insight']} |"
        )

    lines.extend([
        "",
        "## 3. 12 项可校验多模态资产清单（`assets/registry.json`）",
        "",
        "| Asset ID | 类型 | 路径 | 协议 | SHA-256 前 12 位 | 说明 |",
        "|---|---|---|---|---|---|",
    ])
    for a in reg:
        lines.append(
            f"| `{a['asset_id']}` | `{a['type']}` | `{a['path']}` | `{a['license']}` | `{a['sha256'][:12]}` | {a['description']} |"
        )

    lines.extend([
        "",
        "---",
        "",
        "## 4. 全部 120 题逐题评审明细（按 `R1 → R2 → R3a → R3b → R3c → R3d` 分组）",
        "",
        "> **审题要点 Checklist**：(1) Prompt 是否零工具词泄露？(2) 是否存在单一路线可投机取巧？(3) 物理数值/OCR 字符目标是否清晰无歧义？(4) 5 条 Rubric 是否都能二值 Yes/No 判定？",
        "",
    ])

    section_order = [
        ("R1_pure_code", "4.1 R1 阵营：Pure-Code 优势区（24 题，`R1_01`–`R1_24`）"),
        ("R2_pure_dit", "4.2 R2 阵营：Pure-DiT 优势区（24 题，`R2_01`–`R2_24`）"),
        ("R3a_weak_layer", "4.3 R3a 子类：弱耦合时空分层 · ≈ W3（18 题，`R3a_01`–`R3a_18`）"),
        ("R3b_keyframe_interp", "4.4 R3b 子类：首尾帧精准锁定与中间有机演进 · ≈ W4（16 题，`R3b_01`–`R3b_16`）"),
        ("R3c_local_coupled_edit", "4.5 R3c 子类：局部强耦合与多轮防漂移编辑 · ≈ W5（20 题，`R3c_01`–`R3c_20`）"),
        ("R3d_global_3d_physics", "4.6 R3d 子类：全局 3D 定量物理与跨视角一致 · ≈ W6（18 题，`R3d_01`–`R3d_18`）"),
    ]

    for key, heading in section_order:
        lines.extend([f"### {heading}", ""])
        bucket = [t for t in tasks if (t["regime"] == key or t["subtask"] == key)]
        bucket.sort(key=lambda x: x["task_id"])
        for t in bucket:
            tid = t["task_id"]
            tag = _split_tag(tid, v0_ids, v1_ids)
            ax = t["axes"]
            assets_str = ", ".join(f"`{x}`" for x in t.get("asset_ids", [])) or "无外部资产 (`text_only`)"
            lines.extend([
                f"#### `{tid}` — {t['title']}",
                f"* **所属分层**：`{tag}` ｜ **子类**：`{t['subtask']}` ｜ **规格**：`{t['video']['duration_s']}s @ {t['video']['fps']}fps` ｜ **耦合**：`{ax['coupling_level']}` ｜ **轮次**：`{ax['edit_turns']}` ｜ **绑定资产**：{assets_str}",
                f"* **预期最佳路线**：`{', '.join(t['hypothesis']['expected_best'])}` vs. 预期最差 `{', '.join(t['hypothesis']['expected_worst'])}` — {t['hypothesis']['rationale']}",
                f"* **断裂原因分析**：Pure-Code 难点：{t['frontier_failure_analysis']['why_pure_code_fails']} ｜ Pure-DiT 难点：{t['frontier_failure_analysis']['why_pure_dit_fails']}",
            ])
            if "physics_ref" in t:
                lines.append(f"* **物理仿真真值参数（`physics_ref`）**：`{json.dumps(t['physics_ref'], ensure_ascii=False)}`")
            for tr in t["turns"]:
                lines.append(f"* **Turn {tr['turn_id']} 指令**：{tr['instruction']}")
                if tr.get("preserve"):
                    lines.append(f"  * *要求框外锁死不变*：`{', '.join(tr['preserve'])}`")
                c_txt = "；".join(f"`{c['id']}`[{c['type']}/{c['verifier']}]: `{json.dumps(c['spec'], ensure_ascii=False)}`" for c in tr["constraints"])
                lines.append(f"  * *客观约束*：{c_txt}")
                r_txt = " ".join(f"`{r['id']}`({r['dimension']}): {r['question']}" for r in tr["rubrics"])
                lines.append(f"  * *原子 Rubric*：{r_txt}")
            lines.extend([
                "* **盲审结论**：`[ ] Approve`  `[ ] Revise`  `[ ] Drop`  ｜ 审阅备注：`__________________`",
                "",
            ])

    out_path = ROOT / "docs" / "BENCHMARK_TASK_REVIEW_FULL.md"
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {out_path.relative_to(ROOT)} ({len(tasks)} tasks, {out_path.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
