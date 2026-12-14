#!/usr/bin/env python3
"""Static & diagnostic quality audit generator for CodeDiT-Bench (v0, v1 Core, v1_full).

Generates:
  - audit/audit_report.json
  - audit/audit_report.md
  - audit/paper_stats_table.tex
  - audit/paper_comparison_table.tex
  - audit/taxonomy_overview.svg
"""
from __future__ import annotations

from collections import Counter
import hashlib
import json
from pathlib import Path
import re
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
AUDIT_DIR = ROOT / "audit"


def _tokens(s: str) -> list[str]:
    return re.findall(r"[a-z0-9']+", s.lower())


def _sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def summarize_split(split: str) -> dict[str, Any]:
    sdir = ROOT / "tasks" / split
    files = sorted(sdir.glob("R*.json"))
    tasks = [json.loads(f.read_text(encoding="utf-8")) for f in files]

    regimes = Counter(t["regime"] for t in tasks)
    subtasks = Counter(t["subtask"] for t in tasks)
    coupling = Counter(t["axes"]["coupling_level"] for t in tasks)
    duration = Counter(t["axes"]["duration_tier"] for t in tasks)
    asset_types = Counter(t["axes"]["asset_type"] for t in tasks)
    turns_hist = Counter(str(t["axes"]["edit_turns"]) for t in tasks)
    verifiers = Counter(c["verifier"] for t in tasks for tr in t["turns"] for c in tr["constraints"])
    rub_dims = Counter(r["dimension"] for t in tasks for tr in t["turns"] for r in tr["rubrics"])

    word_counts = [len(tr["instruction"].split()) for t in tasks for tr in t["turns"]]
    all_toks = [tok for t in tasks for tr in t["turns"] for tok in _tokens(tr["instruction"])]
    ttr = len(set(all_toks)) / max(1, len(all_toks))

    t1_sets = [set(_tokens(t["turns"][0]["instruction"])) for t in tasks]
    max_jac = 0.0
    max_pair = ("", "")
    for i in range(len(tasks)):
        for j in range(i + 1, len(tasks)):
            jac = len(t1_sets[i] & t1_sets[j]) / max(1, len(t1_sets[i] | t1_sets[j]))
            if jac > max_jac:
                max_jac = jac
                max_pair = (tasks[i]["task_id"], tasks[j]["task_id"])

    n_turns_total = sum(len(t["turns"]) for t in tasks)
    n_rubrics = sum(len(tr["rubrics"]) for t in tasks for tr in t["turns"])
    n_physics_ref = sum(1 for t in tasks if "physics_ref" in t)

    return {
        "split": split,
        "n_tasks": len(tasks),
        "n_turns_total": n_turns_total,
        "n_rubrics": n_rubrics,
        "n_physics_ref_tasks": n_physics_ref,
        "prompt_words_min": min(word_counts) if word_counts else 0,
        "prompt_words_mean": round(sum(word_counts) / max(1, len(word_counts)), 1),
        "prompt_words_max": max(word_counts) if word_counts else 0,
        "lexical_ttr": round(ttr, 4),
        "max_turn1_jaccard": round(max_jac, 4),
        "max_jaccard_pair": list(max_pair),
        "regimes": dict(sorted(regimes.items())),
        "subtasks": dict(sorted(subtasks.items())),
        "coupling_level": dict(sorted(coupling.items())),
        "duration_tier": dict(sorted(duration.items())),
        "asset_type": dict(sorted(asset_types.items())),
        "edit_turns": dict(sorted(turns_hist.items())),
        "verifier_mix": dict(sorted(verifiers.items())),
        "rubric_dimensions": dict(sorted(rub_dims.items())),
    }


def verify_assets_summary() -> dict[str, Any]:
    reg = json.loads((ROOT / "assets" / "registry.json").read_text(encoding="utf-8"))
    items = reg.get("assets", [])
    by_type = Counter(x["type"] for x in items)
    verified = 0
    for x in items:
        p = ROOT / x["path"]
        if p.exists() and _sha256(p) == x.get("sha256"):
            verified += 1
    return {
        "n_registered": len(items),
        "n_sha256_verified": verified,
        "by_type": dict(sorted(by_type.items())),
    }


def collect_diag_summary() -> list[dict[str, Any]]:
    rep_root = AUDIT_DIR / "diag_validation" / "reports"
    if not rep_root.exists():
        return []
    out = []
    for rfile in sorted(rep_root.glob("*/results.json")):
        d = json.loads(rfile.read_text(encoding="utf-8"))
        out.append({
            "system_id": d["system_id"],
            "n_records": len(d["results"]),
            "r3_hybrid_track1": d["regime_summary"].get("R3_hybrid", {}).get("mean_track1_pass_rate"),
            "subtasks": {
                k: v.get("mean_track1_pass_rate")
                for k, v in sorted(d["subtask_summary"].items())
            },
        })
    return out


def write_taxonomy_svg(stats: dict[str, Any]) -> None:
    sub_order = [
        ("R1a_stem_derivation", "R1a STEM", "#38bdf8"),
        ("R1b_data_infographic", "R1b Chart", "#0ea5e9"),
        ("R1c_ui_motion_graphics", "R1c UI", "#0284c7"),
        ("R1d_cad_kinematics", "R1d CAD", "#0369a1"),
        ("R2a_human_acting", "R2a Human", "#f97316"),
        ("R2b_organic_fluid_nature", "R2b Organic", "#ea580c"),
        ("R2c_cinematic_vfx", "R2c VFX", "#c2410c"),
        ("R3a_weak_layer", "R3a Weak(W3)", "#22c55e"),
        ("R3b_keyframe_interp", "R3b Key(W4)", "#10b981"),
        ("R3c_local_coupled_edit", "R3c Edit(W5)", "#14b8a6"),
        ("R3d_global_3d_physics", "R3d 3D(W6)", "#0d9488"),
    ]
    subs = stats["subtasks"]
    w, h = 920, 420
    max_v = max(subs.values()) if subs else 18
    rows = []
    for idx, (key, label, color) in enumerate(sub_order):
        val = subs.get(key, 0)
        y = 74 + idx * 29
        bw = int((val / max(max_v, 1)) * 520)
        rows.append(
            f'<text x="200" y="{y + 15}" text-anchor="end" fill="#e2e8f0" font-family="monospace" font-size="13">{label}</text>'
            f'<rect x="216" y="{y}" width="{bw}" height="20" rx="4" fill="{color}"/>'
            f'<text x="{224 + bw}" y="{y + 15}" fill="#f8fafc" font-family="monospace" font-size="13">{val}</text>'
        )
    r1_n = stats["regimes"].get("R1_pure_code", 0)
    r2_n = stats["regimes"].get("R2_pure_dit", 0)
    r3_n = stats["regimes"].get("R3_hybrid", 0)
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
  <rect width="{w}" height="{h}" rx="10" fill="#0f172a"/>
  <text x="28" y="36" fill="#f8fafc" font-family="sans-serif" font-size="18" font-weight="bold">CodeDiT-Bench {stats['split']} Subtask Distribution ({stats['n_tasks']} Tasks | {r1_n} R1 / {r2_n} R2 / {r3_n} R3)</text>
  <text x="28" y="56" fill="#94a3b8" font-family="monospace" font-size="12">Total Rubrics: {stats['n_rubrics']} | Max Turn-1 Jaccard: {stats['max_turn1_jaccard']} | Prompt Mean Words: {stats['prompt_words_mean']}</text>
  {"".join(rows)}
  <rect x="770" y="90" width="128" height="120" rx="8" fill="#1e293b" stroke="#334155"/>
  <circle cx="790" cy="116" r="6" fill="#38bdf8"/><text x="804" y="120" fill="#e2e8f0" font-family="sans-serif" font-size="12">R1 Code ({r1_n})</text>
  <circle cx="790" cy="148" r="6" fill="#f97316"/><text x="804" y="152" fill="#e2e8f0" font-family="sans-serif" font-size="12">R2 DiT  ({r2_n})</text>
  <circle cx="790" cy="180" r="6" fill="#14b8a6"/><text x="804" y="184" fill="#e2e8f0" font-family="sans-serif" font-size="12">R3 Hyb  ({r3_n})</text>
</svg>
"""
    (AUDIT_DIR / "taxonomy_overview.svg").write_text(svg, encoding="utf-8")


def write_latex_tables(
    v0_stats: dict[str, Any],
    v1_stats: dict[str, Any],
    v1_full_stats: dict[str, Any],
) -> None:
    sub_names = [
        ("R1a_stem_derivation", "R1a STEM Derivation (Code)"),
        ("R1b_data_infographic", "R1b Data Infographic (Code)"),
        ("R1c_ui_motion_graphics", "R1c UI Motion Graphics (Code)"),
        ("R1d_cad_kinematics", "R1d CAD Kinematics (Code)"),
        ("R2a_human_acting", "R2a Human Acting (DiT)"),
        ("R2b_organic_fluid_nature", "R2b Organic Fluid \\& Nature (DiT)"),
        ("R2c_cinematic_vfx", "R2c Cinematic VFX (DiT)"),
        ("R3a_weak_layer", "R3a Weak Layer (Hybrid W3)"),
        ("R3b_keyframe_interp", "R3b Keyframe Interp (Hybrid W4)"),
        ("R3c_local_coupled_edit", "R3c Multi-Turn Edit (Hybrid W5)"),
        ("R3d_global_3d_physics", "R3d Global 3D Physics (Hybrid W6)"),
    ]
    rows = []
    for key, label in sub_names:
        c0 = v0_stats["subtasks"].get(key, 0)
        c1 = v1_stats["subtasks"].get(key, 0)
        cf = v1_full_stats["subtasks"].get(key, 0)
        pct = 100.0 * cf / max(1, v1_full_stats["n_tasks"])
        rows.append(f"    {label} & {c0} & {c1} & {cf} & {pct:.1f}\\% \\\\")

    stats_tex = "\n".join([
        r"\begin{table}[t]",
        r"  \centering",
        r"  \caption{CodeDiT-Bench split composition across all 3 regimes and 11 subtasks.}",
        r"  \label{tab:benchmark_stats}",
        r"  \begin{tabular}{lrrrr}",
        r"    \toprule",
        r"    Subtask / Paradigm Regime & v0 Seed & v1 Core & v1\_full & Full Share \\",
        r"    \midrule",
        *rows,
        r"    \midrule",
        f"    Total Tasks (Total Rubrics) & {v0_stats['n_tasks']} ({v0_stats['n_rubrics']}) & {v1_stats['n_tasks']} ({v1_stats['n_rubrics']}) & {v1_full_stats['n_tasks']} ({v1_full_stats['n_rubrics']}) & 100.0\\% \\\\",
        r"    \bottomrule",
        r"  \end{tabular}",
        r"\end{table}",
        "",
    ])
    (AUDIT_DIR / "paper_stats_table.tex").write_text(stats_tex, encoding="utf-8")

    cmp_tex = "\n".join([
        r"\begin{table*}[t]",
        r"  \centering",
        r"  \caption{Positioning of CodeDiT-Bench against 12 representative video generation, editing, and code-video benchmarks.}",
        r"  \label{tab:literature_comparison}",
        r"  \resizebox{\textwidth}{!}{%",
        r"  \begin{tabular}{llcccccc}",
        r"    \toprule",
        r"    Benchmark & Venue/Year & Pure Code & Pure DiT & Hybrid (W3--W6) & Analytic Physics GT & Multi-Turn UCR & Re-Compute Proxy \\",
        r"    \midrule",
        r"    VBench-2.0 & arXiv 2025 & $\times$ & \checkmark & $\times$ & Partial & $\times$ & $\times$ \\",
        r"    T2V-CompBench & CVPR 2025 & $\times$ & \checkmark & $\times$ & $\times$ & $\times$ & $\times$ \\",
        r"    PhyGenBench & ICML 2024 & $\times$ & \checkmark & $\times$ & VLM-only & $\times$ & $\times$ \\",
        r"    VideoPhy-2 & ICLR 2025 & $\times$ & \checkmark & $\times$ & Rule+Human & $\times$ & $\times$ \\",
        r"    RigidBench & arXiv 2026 & $\times$ & \checkmark & $\times$ & 3D Track & $\times$ & $\times$ \\",
        r"    VTR-Bench & arXiv 2026 & $\times$ & \checkmark & $\times$ & OCR-only & $\times$ & $\times$ \\",
        r"    FiVE & ICCV 2025 & $\times$ & $\times$ & V2V & $\times$ & 1-turn & Runtime \\",
        r"    ChatVE-Bench & arXiv 2026 & $\times$ & $\times$ & Pixel-edit & $\times$ & \checkmark & $\times$ \\",
        r"    Code2Video-Compass & arXiv 2026 & \checkmark & $\times$ & $\times$ & $\times$ & $\times$ & $\times$ \\",
        r"    FrontierVideo & arXiv 2026 & \checkmark & $\times$ & $\times$ & $\times$ & $\times$ & $\times$ \\",
        r"    CodeVid-Bench (CodeV) & arXiv 2026 & Ref & Ref & W6-only & $\times$ & $\times$ & $\times$ \\",
        r"    CodingVBench & arXiv 2026 & Judge & Judge & $\times$ & $\times$ & $\times$ & $\times$ \\",
        r"    \midrule",
        r"    \textbf{CodeDiT-Bench (Ours, v1\_full)} & \textbf{2026} & \textbf{\checkmark} & \textbf{\checkmark} & \textbf{\checkmark\ (W3--W6 + 16 Flip Pairs)} & \textbf{\checkmark\ (<1\% GT)} & \textbf{\checkmark\ (Turn 1$\to$3)} & \textbf{\checkmark\ (Net-Free)} \\",
        r"    \bottomrule",
        r"  \end{tabular}}",
        r"\end{table*}",
        "",
    ])
    (AUDIT_DIR / "paper_comparison_table.tex").write_text(cmp_tex, encoding="utf-8")


def main() -> int:
    AUDIT_DIR.mkdir(parents=True, exist_ok=True)
    v0_stats = summarize_split("v0")
    v1_stats = summarize_split("v1")
    v1_full_stats = summarize_split("v1_full")
    assets_sum = verify_assets_summary()
    diag_sum = collect_diag_summary()
    cp_path = ROOT / "tasks" / "v1_full" / "contrast_pairs.json"
    if not cp_path.exists():
        cp_path = ROOT / "tasks" / "v1" / "contrast_pairs.json"
    cp_data = json.loads(cp_path.read_text(encoding="utf-8"))

    report = {
        "schema_version": "1.1",
        "splits": {"v0": v0_stats, "v1": v1_stats, "v1_full": v1_full_stats},
        "assets": assets_sum,
        "contrast_pairs": cp_data.get("pairs", []),
        "diagnostic_validation": diag_sum,
    }
    (AUDIT_DIR / "audit_report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    write_taxonomy_svg(v1_full_stats)
    write_latex_tables(v0_stats, v1_stats, v1_full_stats)

    md_lines = [
        "# CodeDiT-Bench Quality Audit & Diagnostic Summary",
        "",
        "## 1. Split Summary (v0 Seed vs. v1 Core vs. v1_full)",
        "",
        "| Metric | v0 Seed | v1 Core | v1_full |",
        "|---|---:|---:|---:|",
        f"| Total Tasks | {v0_stats['n_tasks']} | {v1_stats['n_tasks']} | {v1_full_stats['n_tasks']} |",
        f"| Total Prompt Turns | {v0_stats['n_turns_total']} | {v1_stats['n_turns_total']} | {v1_full_stats['n_turns_total']} |",
        f"| Total Atomic Rubrics | {v0_stats['n_rubrics']} | {v1_stats['n_rubrics']} | {v1_full_stats['n_rubrics']} |",
        f"| Contrast Flip Pairs | — | 8 | {len(cp_data.get('pairs', []))} |",
        f"| Physics Simulator GT Tasks | {v0_stats['n_physics_ref_tasks']} | {v1_stats['n_physics_ref_tasks']} | {v1_full_stats['n_physics_ref_tasks']} |",
        f"| Prompt Mean Words | {v0_stats['prompt_words_mean']} | {v1_stats['prompt_words_mean']} | {v1_full_stats['prompt_words_mean']} |",
        f"| Lexical Diversity (TTR) | {v0_stats['lexical_ttr']} | {v1_stats['lexical_ttr']} | {v1_full_stats['lexical_ttr']} |",
        f"| Max Turn-1 Jaccard | {v0_stats['max_turn1_jaccard']} ({v0_stats['max_jaccard_pair'][0]} vs {v0_stats['max_jaccard_pair'][1]}) | {v1_stats['max_turn1_jaccard']} ({v1_stats['max_jaccard_pair'][0]} vs {v1_stats['max_jaccard_pair'][1]}) | {v1_full_stats['max_turn1_jaccard']} ({v1_full_stats['max_jaccard_pair'][0]} vs {v1_full_stats['max_jaccard_pair'][1]}) |",
        "",
        "## 2. Procedural Assets Integrity",
        f"- Registered: **{assets_sum['n_registered']}** | SHA-256 verified: **{assets_sum['n_sha256_verified']}** | By type: `{assets_sum['by_type']}`",
        "",
        "## 3. Orthogonal Coverage (v1_full)",
        f"- Coupling levels: `{v1_full_stats['coupling_level']}`",
        f"- Duration tiers: `{v1_full_stats['duration_tier']}`",
        f"- Asset types: `{v1_full_stats['asset_type']}`",
        f"- Edit turns: `{v1_full_stats['edit_turns']}`",
        f"- Verifier mix: `{v1_full_stats['verifier_mix']}`",
        f"- Rubric dimensions: `{v1_full_stats['rubric_dimensions']}`",
        "",
        "## 4. Synthetic Evaluator Diagnostic Separation",
        "| System Profile | Records | R3_hybrid Track-1 Pass | R3c Pass | R3d Pass |",
        "|---|---:|---:|---:|---:|",
    ]
    for d in diag_sum:
        md_lines.append(
            f"| {d['system_id']} | {d['n_records']} | {d['r3_hybrid_track1']:.1%} | "
            f"{d['subtasks'].get('R3c_local_coupled_edit', 0):.1%} | "
            f"{d['subtasks'].get('R3d_global_3d_physics', 0):.1%} |"
        )
    (AUDIT_DIR / "audit_report.md").write_text("\n".join(md_lines) + "\n", encoding="utf-8")
    print("Wrote audit_report.json, audit_report.md, paper_stats_table.tex, paper_comparison_table.tex, taxonomy_overview.svg")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
