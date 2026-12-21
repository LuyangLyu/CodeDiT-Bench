"""Aggregate 2+ evaluated system reports into a Regime x System Capability Boundary table.

Includes:
  - Regime & Subtask matrix (Track-1 / Joint Pass)
  - Video quality metrics (CLIP / DINOv2 / Optical Flow / Sharpness / Anomalies)
  - Deterministic compute proxy (DiT Calls / Pixel Frac / Edit Reuse)
  - Paired Bootstrap 95% CI deltas & Contrast-Pair Flip Table
  - Optional Pairwise Arena Bradley-Terry Elo Leaderboard (`--arena`)
  - `cross_judge_agreement(report_a, report_b)` helper for inter-judge reliability auditing

Usage:
  python -m eval.compare_systems --reports reports/sysA reports/sysB --tasks tasks/v1 --arena reports/arena/arena_results.json --out reports/boundary_matrix.md
"""
from __future__ import annotations

import argparse
from collections import defaultdict
from itertools import combinations
import json
from pathlib import Path
from typing import Any

import numpy as np


def _fmt_pct(v):
    return f"{v:.1%}" if v is not None else "—"


def _fmt_num(v, digits=4):
    return f"{v:.{digits}f}" if isinstance(v, (int, float)) else "—"


def _score_of(rec: dict[str, Any]) -> float | None:
    asc = rec.get("axis_scores") or {}
    if asc.get("joint_score") is not None:
        return float(asc["joint_score"])
    if rec.get("track1_pass_rate") is not None:
        return float(rec["track1_pass_rate"])
    return None


def _paired_bootstrap(a_map: dict[str, float], b_map: dict[str, float], n_boot: int = 10000, seed: int = 2026) -> dict[str, Any] | None:
    common = sorted(set(a_map.keys()) & set(b_map.keys()))
    if not common:
        return None
    diffs = np.array([a_map[k] - b_map[k] for k in common], dtype=np.float64)
    rng = np.random.default_rng(seed)
    draws = rng.choice(diffs, size=(n_boot, len(diffs)), replace=True).mean(axis=1)
    lo, hi = np.quantile(draws, [0.025, 0.975])
    return {"n": len(common), "delta": round(float(diffs.mean()), 4), "ci_low": round(float(lo), 4), "ci_high": round(float(hi), 4)}


def cross_judge_agreement(report_a: dict[str, Any], report_b: dict[str, Any]) -> dict[str, Any]:
    """Inter-judge reliability stats between two reports evaluated on the same submissions."""
    map_a = {(r["task_id"], int(r["turn_id"])): r for r in report_a.get("results", [])}
    map_b = {(r["task_id"], int(r["turn_id"])): r for r in report_b.get("results", [])}
    keys = sorted(set(map_a.keys()) & set(map_b.keys()))
    if not keys:
        return {"n": 0}

    sx, sy, pa, pb, rdiffs = [], [], [], [], []
    for k in keys:
        ra, rb = map_a[k], map_b[k]
        va, vb = _score_of(ra), _score_of(rb)
        if va is not None and vb is not None:
            sx.append(va)
            sy.append(vb)
        if isinstance(ra.get("joint_pass"), bool) and isinstance(rb.get("joint_pass"), bool):
            pa.append(1 if ra["joint_pass"] else 0)
            pb.append(1 if rb["joint_pass"] else 0)
        rma = (ra.get("vlm_judge") or {}).get("rubrics") or {}
        rmb = (rb.get("vlm_judge") or {}).get("rubrics") or {}
        for rk in set(rma.keys()) & set(rmb.keys()):
            xa = 2 if rma[rk] is True else (0 if rma[rk] is False else int(rma[rk]))
            xb = 2 if rmb[rk] is True else (0 if rmb[rk] is False else int(rmb[rk]))
            rdiffs.append(abs(xa - xb))

    out: dict[str, Any] = {"n": len(keys), "n_rubrics": len(rdiffs)}
    if len(sx) >= 2:
        ax, ay = np.asarray(sx, dtype=float), np.asarray(sy, dtype=float)
        out["mae"] = round(float(np.mean(np.abs(ax - ay))), 4)
        out["pearson_r"] = round(float(np.corrcoef(ax, ay)[0, 1]), 4) if np.ptp(ax) > 0 and np.ptp(ay) > 0 else None
        rx, ry = np.argsort(np.argsort(ax)).astype(float), np.argsort(np.argsort(ay)).astype(float)
        out["spearman_rho"] = round(float(np.corrcoef(rx, ry)[0, 1]), 4) if np.ptp(rx) > 0 and np.ptp(ry) > 0 else None
    if pa:
        aa, ab = np.asarray(pa), np.asarray(pb)
        po = float(np.mean(aa == ab))
        pe = float(aa.mean() * ab.mean() + (1.0 - aa.mean()) * (1.0 - ab.mean()))
        out["pass_agreement"] = round(po, 4)
        out["cohen_kappa"] = round(float((po - pe) / (1.0 - pe)), 4) if pe < 1.0 else 1.0
    if rdiffs:
        arr = np.asarray(rdiffs)
        out["rubric_exact"] = round(float(np.mean(arr == 0)), 4)
        out["rubric_within_1"] = round(float(np.mean(arr <= 1)), 4)
    return out


def compare_reports(report_dirs, out_path=None, arena_json=None, tasks_dir=None):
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
        "## 3. Standard Video Metrics (Flow / Sharpness / CLIP / DINOv2 / Anomalies)",
        "",
        "| System | Flow Dyn | Flow Smooth | Sharpness | CLIPScore | CLIP-Frame | DINO-Subj | DINO-Pres | DINO-Asset | Anomalies (B/F/J) |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ])
    for r in reports:
        vms = r.get("video_metrics_summary") or {}
        anom = f"{vms.get('n_blank_or_corrupt', 0)}/{vms.get('n_frozen_static', 0)}/{vms.get('n_abrupt_jump', 0)}"
        lines.append(
            f"| {r['system_id']} | {_fmt_num(vms.get('mean_flow_dynamic_degree'), 5)} | "
            f"{_fmt_num(vms.get('mean_flow_smoothness'), 4)} | {_fmt_num(vms.get('mean_laplacian_sharpness'), 1)} | "
            f"{_fmt_num(vms.get('mean_clip_text_score'), 4)} | {_fmt_num(vms.get('mean_clip_frame_consistency'), 4)} | "
            f"{_fmt_num(vms.get('mean_dino_subject_consistency'), 4)} | {_fmt_num(vms.get('mean_dino_preservation_similarity'), 4)} | "
            f"{_fmt_num(vms.get('mean_dino_asset_fidelity'))} | {anom} |"
        )

    lines.extend([
        "",
        "### Off-the-Shelf Vision Baselines (CLIP / DINO) vs. Fused Law 1–3",
        "",
        "Vision Mean averages the three displayed vision scores when all three are available.",
        "",
        "| Regime | System | CLIP-Text | CLIP-Frame | DINO-Subj | Vision Mean | Joint Score | Joint Pass |",
        "|---|---|---:|---:|---:|---:|---:|---:|",
    ])
    for reg in regimes:
        for r in reports:
            summary = r["regime_summary"].get(reg)
            if not summary:
                continue
            values = [summary.get(k) for k in ("mean_clip_text_score", "mean_clip_frame_consistency",
                                               "mean_dino_subject_consistency")]
            mean = float(np.mean(values)) if None not in values else None
            cells = [_fmt_num(v) for v in (*values, mean, summary.get("mean_joint_score"))]
            lines.append(f"| {reg} | {r['system_id']} | " + " | ".join(cells)
                         + f" | {_fmt_pct(summary.get('joint_pass_rate'))} |")

    lines.extend([
        "",
        "## 4. Deterministic Compute Proxy Summary (Network-Independent)",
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

    # 5. Paradigm Boundary & Paired Bootstrap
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

    lines.extend(["", "## 5. Paradigm Boundary & Paired Bootstrap (95% CI, seed=2026)", ""])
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

    # Paired bootstrap on task-level scores across common tasks
    by_sys_task: dict[str, dict[str, dict[str, float]]] = defaultdict(lambda: defaultdict(dict))
    for r in reports:
        sid = r["system_id"]
        for x in r["results"]:
            sc = _score_of(x)
            if sc is not None:
                key = f"{x['task_id']}_t{x['turn_id']}"
                by_sys_task[sid][x["regime"]][key] = sc
    boot_rows = []
    for sa, sb in combinations(sys_ids, 2):
        for reg in regimes:
            pb = _paired_bootstrap(by_sys_task[sa].get(reg, {}), by_sys_task[sb].get(reg, {}))
            if pb:
                boot_rows.append(
                    f"| `{sa}` vs `{sb}` | `{reg}` | {pb['n']} | {pb['delta']:+.4f} | [{pb['ci_low']:+.4f}, {pb['ci_high']:+.4f}] |"
                )
    if boot_rows:
        lines.extend([
            "",
            "| Pair | Regime | Common Turns | Delta (A - B) | 95% Bootstrap CI |",
            "|---|---|---:|---:|---:|",
            *boot_rows,
        ])

    # Optional Contrast-Pair Flip Table
    if tasks_dir and (Path(tasks_dir) / "contrast_pairs.json").exists():
        cp_list = json.loads((Path(tasks_dir) / "contrast_pairs.json").read_text(encoding="utf-8")).get("pairs", [])
        t1_scores = {
            r["system_id"]: {x["task_id"]: _score_of(x) for x in r["results"] if int(x["turn_id"]) == 1}
            for r in reports
        }
        flip_rows = []
        for cp in cp_list:
            ta, tb = cp["task_a"], cp["task_b"]
            for sid in sys_ids:
                va, vb = t1_scores[sid].get(ta), t1_scores[sid].get(tb)
                if va is not None and vb is not None:
                    flip_rows.append(
                        f"| `{cp['pair_id']}` | `{cp['flip_axis']}` | `{sid}` | `{ta}`={va:.2f} | `{tb}`={vb:.2f} | {(vb - va):+.2f} |"
                    )
        if flip_rows:
            lines.extend([
                "",
                "## 6. Contrast-Pair Flip Table",
                "",
                "| Pair | Flip Axis | System | Task A | Task B | B - A |",
                "|---|---|---|---|---|---:|",
                *flip_rows,
            ])

    if arena_json and Path(arena_json).exists():
        arena = json.loads(Path(arena_json).read_text(encoding="utf-8"))
        elo_sum = arena.get("elo_summary", {})
        by_sys: dict[str, dict[str, Any]] = {}
        for ax in ("ctrl", "real", "overall"):
            for r in elo_sum.get(ax, {}).get("overall", {}).get("rankings", []):
                by_sys.setdefault(r["system"], {})[ax] = r
        if by_sys:
            lines.extend([
                "",
                "## 7. Pairwise Arena Bradley-Terry Elo Leaderboard (95% Bootstrap CI)",
                "",
                "| System | Ctrl-Elo (95% CI) | Real-Elo (95% CI) | Overall-Elo (95% CI) |",
                "|---|---:|---:|---:|",
            ])
            for sid in sorted(by_sys.keys(), key=lambda s: -by_sys[s].get("overall", {}).get("elo", 1000.0)):
                cells = []
                for ax in ("ctrl", "real", "overall"):
                    rv = by_sys[sid].get(ax)
                    cells.append(f"**{rv['elo']:.1f}** [{rv['ci_low']:.0f}, {rv['ci_high']:.0f}]" if rv else "—")
                lines.append(f"| `{sid}` | " + " | ".join(cells) + " |")

    md = "\n".join(lines) + "\n"
    if out_path:
        Path(out_path).parent.mkdir(parents=True, exist_ok=True)
        Path(out_path).write_text(md, encoding="utf-8")
    return md


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reports", nargs="+", required=False, default=[])
    ap.add_argument("--cross-judge", nargs=2, metavar=("REPORT_A", "REPORT_B"), default=None, help="Compute cross-judge reliability agreement between two report JSONs/dirs")
    ap.add_argument("--tasks", default=None, help="Optional tasks dir (e.g. tasks/v1) for contrast-pair flip table")
    ap.add_argument("--arena", default=None, help="Optional arena_results.json from eval.pairwise_elo")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    if args.cross_judge:
        def _load_rep(p_str: str) -> dict[str, Any]:
            p = Path(p_str)
            if p.is_dir():
                p = p / "results.json"
            return json.loads(p.read_text(encoding="utf-8"))

        agr = cross_judge_agreement(_load_rep(args.cross_judge[0]), _load_rep(args.cross_judge[1]))
        out_p = Path(args.out)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        if out_p.suffix.lower() == ".json":
            out_p.write_text(json.dumps(agr, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        else:
            md_lines = [
                "# Cross-Judge Reliability Audit",
                "",
                f"- Report A: `{args.cross_judge[0]}`",
                f"- Report B: `{args.cross_judge[1]}`",
                "",
                "| Metric | Value |",
                "|---|---:|",
            ]
            for k, v in agr.items():
                md_lines.append(f"| `{k}` | `{v}` |")
            out_p.write_text("\n".join(md_lines) + "\n", encoding="utf-8")
        print(f"Wrote cross-judge agreement -> {out_p} | {agr}")
        return

    if not args.reports:
        ap.error("--reports is required unless --cross-judge is specified")
    compare_reports(args.reports, args.out, arena_json=args.arena, tasks_dir=args.tasks)
    print(f"Wrote comparison matrix -> {args.out}")


if __name__ == "__main__":
    main()
