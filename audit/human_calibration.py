#!/usr/bin/env python3
"""Human Blind-Calibration Toolkit for CodeDiT-Bench (Krippendorff's alpha, Cohen's kappa, Spearman rho).

Supports:
  1. Generating a stratified 20% blind-audit split (`audit/calibration_split_24tasks.json`) across
     all 11 subtasks of `tasks/v1_full` (120 tasks -> 24 tasks).
  2. Computing exact inter-annotator agreement statistics from 2+ exported
     `human_audit_annotations.json` files produced by `audit/benchmark_explorer.html`.
  3. Built-in `--self-test` validating statistical functions deterministically.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
AUDIT_DIR = ROOT / "audit"
VERDICT_MAP = {"Drop": 0, "Revise": 1, "Approve": 2}
VOTE_MAP = {"Ambiguous": 0, "Clear (Atomic)": 1}


def cohens_kappa(a: list[int], b: list[int]) -> float:
    """Weighted-free nominal Cohen's kappa for two aligned integer label sequences."""
    x, y = np.asarray(a, dtype=int), np.asarray(b, dtype=int)
    if len(x) == 0:
        return float("nan")
    po = float(np.mean(x == y))
    cats = sorted(set(x.tolist()) | set(y.tolist()))
    pe = sum(float(np.mean(x == c)) * float(np.mean(y == c)) for c in cats)
    if abs(1.0 - pe) < 1e-12:
        return 1.0 if abs(po - 1.0) < 1e-12 else 0.0
    return float((po - pe) / (1.0 - pe))


def krippendorffs_alpha(ratings_matrix: list[list[float | None]], level: str = "nominal") -> float:
    """Compute Krippendorff's alpha across R raters x N items (None = missing).

    level: 'nominal' or 'interval'.
    """
    # Collect per-unit non-missing values
    units: list[list[float]] = []
    n_items = len(ratings_matrix[0]) if ratings_matrix else 0
    for j in range(n_items):
        vals = [float(ratings_matrix[r][j]) for r in range(len(ratings_matrix)) if ratings_matrix[r][j] is not None]
        if len(vals) >= 2:
            units.append(vals)
    if not units:
        return float("nan")

    all_vals = [v for u in units for v in u]
    n_total = len(all_vals)

    def _delta2(v1: float, v2: float) -> float:
        if level == "nominal":
            return 0.0 if v1 == v2 else 1.0
        if level == "interval":
            return (v1 - v2) ** 2
        raise ValueError(f"Unsupported level: {level}")

    do_num = 0.0
    for u in units:
        m = len(u)
        pair_sum = sum(_delta2(u[i], u[k]) for i in range(m) for k in range(m) if i != k)
        do_num += pair_sum / (m - 1)
    do = do_num / max(1, n_total)

    de_num = sum(_delta2(all_vals[i], all_vals[k]) for i in range(n_total) for k in range(n_total) if i != k)
    de = de_num / max(1, n_total * (n_total - 1))
    if de < 1e-12:
        return 1.0
    return float(1.0 - do / de)


def spearman_rho(a: list[float], b: list[float]) -> float:
    x, y = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    if len(x) < 2:
        return float("nan")
    rx = np.argsort(np.argsort(x)).astype(float)
    ry = np.argsort(np.argsort(y)).astype(float)
    sx, sy = np.std(rx), np.std(ry)
    if sx < 1e-12 or sy < 1e-12:
        return 1.0 if np.allclose(x, y) else 0.0
    return float(np.corrcoef(rx, ry)[0, 1])


def emit_stratified_split(tasks_dir: Path, out_path: Path, n_target: int = 24) -> list[dict[str, Any]]:
    tasks = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(tasks_dir.glob("R*.json"))]
    by_sub: dict[str, list[dict]] = {}
    for t in tasks:
        by_sub.setdefault(t["subtask"], []).append(t)

    picked: list[dict[str, Any]] = []
    # Guarantee at least 2 tasks per subtask across all 11 subtasks (= 22), + 2 extra R3d/R3c
    for sub in sorted(by_sub.keys()):
        items = by_sub[sub]
        take = 3 if sub in ("R3c_local_coupled_edit", "R3d_global_3d_physics") else 2
        for item in items[: min(take, len(items))]:
            picked.append({
                "task_id": item["task_id"],
                "regime": item["regime"],
                "subtask": item["subtask"],
                "title": item["title"],
                "edit_turns": item["axes"]["edit_turns"],
                "asset_type": item["axes"]["asset_type"],
            })

    payload = {
        "schema_version": "1.0",
        "source_split": tasks_dir.name,
        "total_sampled": len(picked),
        "fraction_of_v1_full": round(len(picked) / max(1, len(tasks)), 4),
        "tasks": picked,
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return picked


def evaluate_annotations(ann_paths: list[Path]) -> dict[str, Any]:
    files = [json.loads(p.read_text(encoding="utf-8")) for p in ann_paths]
    all_tids = sorted({tid for d in files for tid in d.get("annotations", {}).keys()})

    verdict_mat: list[list[float | None]] = []
    for d in files:
        ann = d.get("annotations", {})
        row: list[float | None] = []
        for tid in all_tids:
            v = ann.get(tid, {}).get("verdict")
            row.append(float(VERDICT_MAP[v]) if v in VERDICT_MAP else None)
        verdict_mat.append(row)

    # Collect rubric-level binary clarity votes across raters
    rub_keys = sorted({
        (tid, rk)
        for d in files
        for tid, entry in d.get("annotations", {}).items()
        for rk in entry.get("rubricVotes", {}).keys()
    })
    rub_mat: list[list[float | None]] = []
    for d in files:
        ann = d.get("annotations", {})
        row = []
        for tid, rk in rub_keys:
            rv = ann.get(tid, {}).get("rubricVotes", {}).get(rk)
            row.append(float(VOTE_MAP[rv]) if rv in VOTE_MAP else None)
        rub_mat.append(row)

    kappas = []
    for i in range(len(files)):
        for j in range(i + 1, len(files)):
            a, b = [], []
            for idx in range(len(all_tids)):
                if verdict_mat[i][idx] is not None and verdict_mat[j][idx] is not None:
                    a.append(int(verdict_mat[i][idx]))
                    b.append(int(verdict_mat[j][idx]))
            if a:
                kappas.append(cohens_kappa(a, b))

    return {
        "n_raters": len(files),
        "n_tasks_union": len(all_tids),
        "verdict_krippendorff_alpha_nominal": round(krippendorffs_alpha(verdict_mat, "nominal"), 4),
        "verdict_krippendorff_alpha_interval": round(krippendorffs_alpha(verdict_mat, "interval"), 4),
        "mean_pairwise_cohens_kappa": round(float(np.mean(kappas)), 4) if kappas else None,
        "rubric_clarity_alpha_nominal": round(krippendorffs_alpha(rub_mat, "nominal"), 4) if rub_keys else None,
    }


def pairwise_agreement(human_votes: dict[str, str], auto_votes: dict[str, str]) -> dict[str, Any]:
    """Compute exact & non-tie agreement between human and VLM/auto pairwise labels."""
    keys = sorted(set(human_votes.keys()) & set(auto_votes.keys()))
    if not keys:
        return {"n_pairs": 0, "exact_agreement": None, "non_tie_agreement": None}
    exact = sum(1 for k in keys if str(human_votes[k]).lower() == str(auto_votes[k]).lower()) / len(keys)
    non_tie_keys = [k for k in keys if str(human_votes[k]).lower() != "tie" and str(auto_votes[k]).lower() != "tie"]
    non_tie = (
        sum(1 for k in non_tie_keys if str(human_votes[k]).lower() == str(auto_votes[k]).lower()) / len(non_tie_keys)
        if non_tie_keys
        else None
    )
    return {
        "n_pairs": len(keys),
        "n_non_tie": len(non_tie_keys),
        "exact_agreement": round(float(exact), 4),
        "non_tie_agreement": round(float(non_tie), 4) if non_tie is not None else None,
    }


def self_test() -> None:
    perfect = [[2, 1, 0, 2, 1], [2, 1, 0, 2, 1], [2, 1, 0, 2, 1]]
    assert abs(krippendorffs_alpha(perfect, "nominal") - 1.0) < 1e-6
    assert abs(cohens_kappa([2, 1, 0, 2], [2, 1, 0, 2]) - 1.0) < 1e-6
    partial = [[2, 2, 1, 0, 2, 1], [2, 2, 1, 0, 1, 1], [2, 2, 1, 0, 2, 1]]
    a_val = krippendorffs_alpha(partial, "nominal")
    assert 0.5 < a_val < 1.0, a_val
    rho = spearman_rho([0.1, 0.4, 0.7, 0.9], [0.2, 0.5, 0.8, 1.0])
    assert abs(rho - 1.0) < 1e-6
    pw = pairwise_agreement({"p1": "a", "p2": "b", "p3": "tie"}, {"p1": "a", "p2": "b", "p3": "a"})
    assert pw["non_tie_agreement"] == 1.0 and abs(pw["exact_agreement"] - 2 / 3) < 1e-3
    print(f"CALIBRATION_SELF_TEST_OK (sample_alpha={a_val:.4f}, rho={rho:.4f})")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--self-test", action="store_true")
    ap.add_argument("--emit-split", action="store_true")
    ap.add_argument("--tasks-dir", type=Path, default=ROOT / "tasks" / "v1_full")
    ap.add_argument("--annotations", nargs="+", type=Path, default=[])
    ap.add_argument("--out", type=Path, default=AUDIT_DIR / "calibration_report.json")
    args = ap.parse_args()

    if args.self_test:
        self_test()
    if args.emit_split:
        picked = emit_stratified_split(args.tasks_dir, AUDIT_DIR / "calibration_split_24tasks.json")
        print(f"Wrote stratified calibration split ({len(picked)} tasks) -> audit/calibration_split_24tasks.json")
    if args.annotations:
        rep = evaluate_annotations(args.annotations)
        args.out.write_text(json.dumps(rep, indent=2), encoding="utf-8")
        print(json.dumps(rep, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
