"""Aggregate 2+ evaluated system reports into a Regime x System Capability Boundary table.

Usage:
  python -m eval.compare_systems --reports reports/sysA reports/sysB --out reports/boundary_matrix.md
"""
import argparse
import json
from pathlib import Path

import numpy as np


def _fmt_pct(v):
    return f"{v:.1%}" if v is not None else "—"


def compare_reports(report_dirs, out_path=None):
    reports = []
    for d in report_dirs:
        p = Path(d)
        rfile = p / "results.json" if p.is_dir() else p
        reports.append(json.loads(rfile.read_text(encoding="utf-8")))

    sys_ids = [r["system_id"] for r in reports]
    regimes = sorted({reg for r in reports for reg in r["regime_summary"].keys()})
    subtasks = sorted({sub for r in reports for sub in r["subtask_summary"].keys()})

    lines = [
        "# CodeDiT-Bench Capability Boundary Comparison",
        "",
        "## 1. Regime x System (Track-1 Objective Pass / Joint Pass)",
        "",
        "| Regime | " + " | ".join(sys_ids) + " |",
        "|---|" + "|".join("---:" for _ in sys_ids) + "|",
    ]
    for reg in regimes:
        cells = []
        for r in reports:
            s = r["regime_summary"].get(reg)
            if not s:
                cells.append("—")
            else:
                t1 = _fmt_pct(s.get("mean_track1_pass_rate"))
                jp = _fmt_pct(s.get("joint_pass_rate"))
                cells.append(f"{t1} / {jp} (n={s['n_records']})")
        lines.append(f"| {reg} | " + " | ".join(cells) + " |")

    lines.extend([
        "",
        "## 2. Subtask x System Breakdown (Track-1 Objective Pass)",
        "",
        "| Subtask | " + " | ".join(sys_ids) + " |",
        "|---|" + "|".join("---:" for _ in sys_ids) + "|",
    ])
    for sub in subtasks:
        cells = []
        for r in reports:
            s = r["subtask_summary"].get(sub)
            cells.append(_fmt_pct(s.get("mean_track1_pass_rate")) if s else "—")
        lines.append(f"| {sub} | " + " | ".join(cells) + " |")

    lines.extend([
        "",
        "## 3. Deterministic Compute Proxy Summary (Network-Independent)",
        "",
        "| System | Records | Mean DiT Calls | Mean DiT Pixel Frac | Mean Edit Reuse |",
        "|---|---:|---:|---:|---:|",
    ])
    for r in reports:
        res = r["results"]
        calls = [x["compute_proxy"].get("dit_calls", 0) for x in res]
        pfrac = [x["compute_proxy"].get("dit_pixel_fraction", 0.0) for x in res]
        reuse = [
            x["compute_proxy"]["frames_reused_from_prev_turn"]
            for x in res
            if x["turn_id"] >= 2 and "frames_reused_from_prev_turn" in x["compute_proxy"]
        ]
        reuse_str = f"{np.mean(reuse):.1%}" if reuse else "—"
        lines.append(
            f"| {r['system_id']} | {len(res)} | {np.mean(calls):.2f} | {np.mean(pfrac):.2f} | {reuse_str} |"
        )

    # 4. Paradigm Boundary & Hybrid Synergy Summary
    c_reports = [r for r in reports if any(x.get("workflow") == "C" for x in r["results"])]
    d_reports = [r for r in reports if any(x.get("workflow") == "D" for x in r["results"])]
    h_reports = [r for r in reports if any(str(x.get("workflow", "")).startswith("H") for x in r["results"])]

    def _reg_score(r_list, reg):
        vals = [
            r["regime_summary"].get(reg, {}).get("mean_track1_pass_rate")
            for r in r_list
            if r["regime_summary"].get(reg, {}).get("mean_track1_pass_rate") is not None
        ]
        return max(vals) if vals else None

    c_r1, d_r1 = _reg_score(c_reports, "R1_pure_code"), _reg_score(d_reports, "R1_pure_code")
    c_r2, d_r2 = _reg_score(c_reports, "R2_pure_dit"), _reg_score(d_reports, "R2_pure_dit")
    c_r3, d_r3, h_r3 = (
        _reg_score(c_reports, "R3_hybrid"),
        _reg_score(d_reports, "R3_hybrid"),
        _reg_score(h_reports, "R3_hybrid"),
    )

    lines.extend([
        "",
        "## 4. Paradigm Boundary & Hybrid Synergy Summary",
        "",
    ])
    if c_r1 is not None and d_r1 is not None:
        lines.append(f"- **R1 Dominance Gap (Delta_R1 = C - D)**: `{(c_r1 - d_r1):+.1%}` (`C={c_r1:.1%}` vs `D={d_r1:.1%}`)")
    if c_r2 is not None and d_r2 is not None:
        lines.append(f"- **R2 Dominance Gap (Delta_R2 = D - C)**: `{(d_r2 - c_r2):+.1%}` (`D={d_r2:.1%}` vs `C={c_r2:.1%}`)")
    if h_r3 is not None and (c_r3 is not None or d_r3 is not None):
        best_single = max(v for v in (c_r3, d_r3) if v is not None)
        lines.append(
            f"- **R3 Hybrid Synergy Gain (Delta_R3 = max_H - max(C, D))**: `{(h_r3 - best_single):+.1%}` "
            f"(`max_H={h_r3:.1%}` vs `best_single={best_single:.1%}`)"
        )
    elif c_r3 is not None and d_r3 is not None:
        lines.append(f"- **R3 Track-1 Baseline Gap (C vs D without H)**: `{(c_r3 - d_r3):+.1%}` (`C={c_r3:.1%}` vs `D={d_r3:.1%}`)")

    # Dynamic Routing Oracle Upper Bound (per-subtask best vs best single static system)
    sub_bests = []
    for sub in subtasks:
        vals = [
            r["subtask_summary"][sub].get("mean_track1_pass_rate")
            for r in reports
            if sub in r["subtask_summary"] and r["subtask_summary"][sub].get("mean_track1_pass_rate") is not None
        ]
        if vals:
            sub_bests.append(max(vals))
    sys_means = []
    for r in reports:
        vals = [
            s.get("mean_track1_pass_rate")
            for s in r["subtask_summary"].values()
            if s.get("mean_track1_pass_rate") is not None
        ]
        if vals:
            sys_means.append((r["system_id"], float(np.mean(vals))))
    if sub_bests and sys_means:
        oracle_mean = float(np.mean(sub_bests))
        best_sys, best_mean = max(sys_means, key=lambda kv: kv[1])
        lines.append(
            f"- **Dynamic Routing Oracle Upper Bound**: `{oracle_mean:.1%}` vs best static `{best_sys}` (`{best_mean:.1%}`, gain `{(oracle_mean - best_mean):+.1%}`)"
        )

    md = "\n".join(lines) + "\n"
    if out_path:
        Path(out_path).parent.mkdir(parents=True, exist_ok=True)
        Path(out_path).write_text(md, encoding="utf-8")
    return md


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reports", nargs="+", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    compare_reports(args.reports, args.out)
    print(f"Wrote comparison matrix -> {args.out}")


if __name__ == "__main__":
    main()
