#!/usr/bin/env python3
"""Run upgraded CodeDiT-Bench evaluator & blind Pairwise Arena on REAL MiniMax-H3 samples (`docs/h3_samples/`).

Compares genuine MiniMax-H3 outputs on overlapping tasks (`R1_05`, `R3c_01`):
  1. `MiniMax_H3_PureDiT`      (workflow="D", FL2VA-Q4_K)
  2. `MiniMax_H3_Phase2_Hybrid` (workflow="H6"/"H5", ControlNet-Union-2.0 / Masked Inpaint)
Plus evaluates single-turn real `PureDiT` outputs (`R1_01`, `R2_01`, `R3a_01` with new temporal OCR order).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from eval import compare_systems, pairwise_elo, run_eval, video_io  # noqa: E402

SAMPLES_DIR = ROOT / "docs" / "h3_samples"
OUT_ROOT = ROOT / "audit" / "real_samples_eval"


def _emit_sub(sub_dir: Path, task_id: str, workflow: str, system: str, turn_id: int, mp4: Path, pixel_frac: float = 1.0, reuse: float | None = None) -> None:
    sub_dir.mkdir(parents=True, exist_ok=True)
    _, meta = video_io.load_video(mp4)
    proxy = {
        "dit_calls": 1,
        "dit_frames_generated": int(meta["frames"]),
        "dit_pixel_fraction": round(float(pixel_frac), 4),
    }
    if turn_id >= 2 and reuse is not None:
        proxy["frames_reused_from_prev_turn"] = reuse
    payload = {
        "task_id": task_id,
        "workflow": workflow,
        "system": system,
        "seed": 42,
        "turn_id": turn_id,
        "video_path": str(mp4.resolve()),
        "video_meta": {
            "width": int(meta["width"]),
            "height": int(meta["height"]),
            "frames": int(meta["frames"]),
            "fps": float(meta["fps"]),
        },
        "compute_proxy": proxy,
    }
    (sub_dir / f"{task_id}_t{turn_id}.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser(description="Evaluate real MiniMax-H3 samples on CodeDiT-Bench")
    ap.add_argument("--vlm-backend", default="none", choices=["none", "openai_compat", "fal", "gemini", "anthropic", "file_import"])
    ap.add_argument("--judge-model", default=None, help="Judge model override (default: gpt-6.3-astra)")
    ap.add_argument("--arena-backend", default="none", choices=["none", "openai_compat", "gemini", "file_import"])
    ap.add_argument("--video-metrics", default="auto", choices=["fast", "auto", "full"])
    ap.add_argument("--send-video", action="store_true")
    ap.add_argument("--usd-budget", type=float, default=10.0)
    ap.add_argument(
        "--only",
        default=None,
        help="Optional comma-separated task IDs to evaluate (e.g. R1_01,R1_05,R2_01,R3a_01) to limit API spend",
    )
    args = ap.parse_args()

    only_ids = {t.strip() for t in args.only.split(",") if t.strip()} if args.only else None

    sub_dit = OUT_ROOT / "submissions" / "MiniMax_H3_PureDiT"
    sub_hyb = OUT_ROOT / "submissions" / "MiniMax_H3_Phase2_Hybrid"
    rep_dit = OUT_ROOT / "reports" / "MiniMax_H3_PureDiT"
    rep_hyb = OUT_ROOT / "reports" / "MiniMax_H3_Phase2_Hybrid"

    # Remove stale submission JSONs so `--only` evaluates strictly the requested subset
    for sdir in (sub_dit, sub_hyb):
        if sdir.exists():
            for stale in sdir.glob("*.json"):
                stale.unlink()

    def _keep(tid: str) -> bool:
        return only_ids is None or tid in only_ids

    # Real Pure-DiT samples
    for tid, turn_id, fname, reuse in [
        ("R1_01", 1, "R1_01_t1.mp4", None),
        ("R1_05", 1, "R1_05_t1.mp4", None),
        ("R2_01", 1, "R2_01_t1.mp4", None),
        ("R3a_01", 1, "R3a_01_t1.mp4", None),
        ("R3c_01", 1, "R3c_01_t1.mp4", None),
        ("R3c_01", 2, "R3c_01_t2.mp4", 0.0),
    ]:
        if _keep(tid):
            _emit_sub(sub_dit, tid, "D", "MiniMax-H3-FL2VA-Q4_K", turn_id, SAMPLES_DIR / fname, reuse=reuse)

    # Real Phase 2 Hybrid samples (Turn 1 shared baseline on R3c_01, Turn 2 real masked inpaint; R1_05 real Canny ControlNet)
    for tid, wf, sys_name, turn_id, fname, pfrac, reuse in [
        ("R1_05", "H6", "MiniMax-H3-ControlNet-2.0", 1, "ControlNet_2A_gears_canny.mp4", 1.0, None),
        ("R3c_01", "H5", "MiniMax-H3-Inpaint-PostNorm", 1, "R3c_01_t1.mp4", 1.0, None),
        ("R3c_01", "H5", "MiniMax-H3-Inpaint-PostNorm", 2, "Inpaint_2B_steam_cyan.mp4", 0.48, 0.52),
    ]:
        if _keep(tid):
            _emit_sub(sub_hyb, tid, wf, sys_name, turn_id, SAMPLES_DIR / fname, pixel_frac=pfrac, reuse=reuse)

    r_dit = run_eval.evaluate_submissions(
        ROOT / "tasks" / "v1",
        sub_dit,
        rep_dit,
        video_metrics_mode=args.video_metrics,
        vlm_backend=args.vlm_backend,
        system_id="MiniMax_H3_PureDiT",
        judge_model=args.judge_model,
        usd_budget=args.usd_budget,
    )
    r_hyb = run_eval.evaluate_submissions(
        ROOT / "tasks" / "v1",
        sub_hyb,
        rep_hyb,
        video_metrics_mode=args.video_metrics,
        vlm_backend=args.vlm_backend,
        system_id="MiniMax_H3_Phase2_Hybrid",
        judge_model=args.judge_model,
        usd_budget=args.usd_budget,
    )

    roi_overrides = {
        "R3c_01_t2": {
            "Gauge (Unmasked Left)": [0.04, 0.12, 0.48, 0.88],
            "Cyan Mist (Masked Right)": [0.52, 0.12, 0.96, 0.88],
        },
        "R1_05_t1": {
            "Sun/Ring Gear": [0.16, 0.08, 0.56, 0.90],
            "Ratio Label/Teeth": [0.54, 0.08, 0.98, 0.90],
        },
    }

    arena = pairwise_elo.run_pairwise_arena(
        ROOT / "tasks" / "v1",
        {"MiniMax_H3_PureDiT": sub_dit, "MiniMax_H3_Phase2_Hybrid": sub_hyb},
        OUT_ROOT / "arena",
        send_video=True if args.send_video else None,
        backend=args.arena_backend,
        report_dirs={"MiniMax_H3_PureDiT": rep_dit, "MiniMax_H3_Phase2_Hybrid": rep_hyb},
        roi_overrides=roi_overrides,
        model_override=args.judge_model,
    )
    compare_systems.compare_reports(
        [rep_dit, rep_hyb],
        OUT_ROOT / "comparison.md",
        tasks_dir=ROOT / "tasks" / "v1",
        arena_json=OUT_ROOT / "arena" / "arena_results.json",
    )

    print("REAL_SAMPLES_EVAL_OK")
    print("  PureDiT evaluated:", r_dit["n_evaluated"], "Hybrid evaluated:", r_hyb["n_evaluated"], "Arena pairs:", arena["n_pairs"])
    for item in r_dit["results"]:
        if item["task_id"] in ("R3a_01", "R3c_01"):
            print("  PureDiT", item["task_id"], f"t{item['turn_id']}", "T1=", item["track1_pass_rate"], {k: v.get("status") for k, v in item["constraints"].items()})
    for item in r_hyb["results"]:
        if item["task_id"] == "R3c_01" and item["turn_id"] == 2:
            print("  Hybrid ", item["task_id"], f"t{item['turn_id']}", "T1=", item["track1_pass_rate"], item["constraints"].get("c4"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
