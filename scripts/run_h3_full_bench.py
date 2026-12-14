#!/usr/bin/env python3
"""Resumable Single-GPU (PSU-Safe Default) MiniMax-H3 Full-Bench Runner for CodeDiT-Bench.

Processes Turn 1 (and Turn 2/3 sequential I2V turns when `--all-turns` is enabled) across all 60
`tasks/v1` tasks (reusing completed clips from persistent `work_dir` or seed dirs) prioritizing:
  1. 8 cross-paradigm pilot tasks (R1_01, R1_05, R2_01, R2_05, R3a_02, R3a_08, R3d_01, R3d_02)
  2. Remaining sorted `tasks/v1` tasks -> Milestone Checkpoints 30 and 60

Defaults to `--gpus 1` (single RTX 3090) and persistent storage under `CodeDiT-Bench/runs/h3_full_v1`
so multi-hour runs survive server reboots and avoid dual-GPU PSU trips.
Each milestone triggers `eval.run_eval.evaluate_submissions` with active OCR & physics.
"""
from __future__ import annotations

import argparse
import json
import queue
import shutil
import sys
import threading
import time
from pathlib import Path
from typing import Any

import jsonschema

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from eval import run_eval, video_io  # noqa: E402
from infra.h3_sdcpp_runner import (  # noqa: E402
    GenerationRequest,
    RunnerConfig,
    load_task_prompt,
    query_ram_mb,
    run_generation,
)

PRIORITY_8 = ["R1_01", "R1_05", "R2_01", "R2_05", "R3a_02", "R3a_08", "R3d_01", "R3d_02"]


def build_task_queue(tasks_dir: Path) -> list[str]:
    v1_ids = sorted(p.stem for p in tasks_dir.glob("R*.json"))
    ordered: list[str] = []
    for tid in PRIORITY_8:
        if tid in v1_ids and tid not in ordered:
            ordered.append(tid)
    for tid in v1_ids:
        if tid not in ordered:
            ordered.append(tid)
    return ordered


def _task_turn_ids(tasks_dir: Path, tid: str, all_turns: bool) -> list[int]:
    if not all_turns:
        return [1]
    data = json.loads((tasks_dir / f"{tid}.json").read_text(encoding="utf-8"))
    return [int(tr["turn_id"]) for tr in data.get("turns", [])] or [1]


def seed_existing_clips(
    sub_dir: Path,
    seed_dirs: list[Path],
    ordered_ids: list[str],
    tasks_dir: Path,
    all_turns: bool,
) -> tuple[set[tuple[str, int]], set[str]]:
    done_pairs: set[tuple[str, int]] = set()
    done_tasks: set[str] = set()
    for tid in ordered_ids:
        turns = _task_turn_ids(tasks_dir, tid, all_turns)
        all_ok = True
        for turn_id in turns:
            j_dst = sub_dir / f"{tid}_t{turn_id}.json"
            m_dst = sub_dir / f"{tid}_t{turn_id}.mp4"
            if j_dst.exists() and m_dst.exists():
                done_pairs.add((tid, turn_id))
                continue
            reused = False
            for sdir in seed_dirs:
                j_src = sdir / f"{tid}_t{turn_id}.json"
                m_src = sdir / f"{tid}_t{turn_id}.mp4"
                if j_src.exists() and m_src.exists():
                    shutil.copy2(m_src, m_dst)
                    shutil.copy2(j_src, j_dst)
                    done_pairs.add((tid, turn_id))
                    print(f"[REUSE] {tid} t{turn_id} copied from {sdir}", flush=True)
                    reused = True
                    break
            if not reused:
                all_ok = False
        if all_ok:
            done_tasks.add(tid)
    return done_pairs, done_tasks


def _extract_frame0(mp4_path: Path, dst_png: Path) -> str:
    frames, _ = video_io.load_video(mp4_path)
    arr = np.clip(frames[0] * 255.0 + 0.5, 0, 255).astype(np.uint8)
    dst_png.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(arr).save(str(dst_png))
    return str(dst_png)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tasks-dir", type=Path, default=ROOT / "tasks" / "v1")
    ap.add_argument("--work-dir", type=Path, default=ROOT / "runs" / "h3_full_v1")
    ap.add_argument("--seed-dir", type=Path, action="append", default=[Path("/tmp/h3_pilot_v1/submissions")])
    ap.add_argument(
        "--gpus",
        default="1",
        help="Comma-separated GPU indices (default single-GPU '1' for PSU safety; only use '0,1' after capping power e.g. sudo nvidia-smi -pl 260)",
    )
    ap.add_argument("--width", type=int, default=864)
    ap.add_argument("--height", type=int, default=480)
    ap.add_argument("--frames", type=int, default=56)
    ap.add_argument("--fps", type=int, default=24)
    ap.add_argument("--steps", type=int, default=20)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--max-tasks", type=int, default=60)
    ap.add_argument("--all-turns", dest="all_turns", action="store_true", default=True, help="Run all turns sequentially per task (default: True)")
    ap.add_argument("--turn1-only", dest="all_turns", action="store_false", help="Only execute Turn 1 per task")
    ap.add_argument("--sd-cli-bin", default=None, help="Override path to sd-cli binary")
    ap.add_argument("--models-dir", type=Path, default=None, help="Override MiniMax-H3-GGUF base directory")
    ap.add_argument("--cuda-lib-dir", default=None, help="Override CUDA shared library directory for LD_LIBRARY_PATH")
    args = ap.parse_args()

    work_dir = args.work_dir
    sub_dir = work_dir / "submissions"
    runs_dir = work_dir / "runs"
    sub_dir.mkdir(parents=True, exist_ok=True)
    runs_dir.mkdir(parents=True, exist_ok=True)

    ordered = build_task_queue(args.tasks_dir)[: args.max_tasks]
    done_pairs, done_tasks = seed_existing_clips(
        sub_dir, args.seed_dir, ordered, args.tasks_dir, args.all_turns
    )
    pending = [tid for tid in ordered if tid not in done_tasks]
    total_turns = sum(len(_task_turn_ids(args.tasks_dir, tid, args.all_turns)) for tid in ordered)
    print(
        f"Queue tasks={len(ordered)} (turns={total_turns}) reused_tasks={len(done_tasks)} "
        f"reused_clips={len(done_pairs)} pending_tasks={len(pending)}",
        flush=True,
    )

    q: queue.Queue[str] = queue.Queue()
    for tid in pending:
        q.put(tid)

    lock = threading.Lock()
    eval_lock = threading.Lock()
    completed_tasks = len(done_tasks)
    milestones_run: set[int] = set()
    tel_log = work_dir / "telemetry.jsonl"
    rep_schema = json.loads((ROOT / "schema" / "eval_report.schema.json").read_text(encoding="utf-8"))

    def maybe_eval_checkpoint(n_done: int, force: bool = False) -> None:
        if not (force or n_done in (8, 30, len(ordered))):
            return
        with eval_lock:
            if n_done in milestones_run and not force:
                return
            milestones_run.add(n_done)
            out_rep = work_dir / f"report_checkpoint_{n_done}"
            print(f"[CHECKPOINT] Running eval on {n_done} tasks -> {out_rep}", flush=True)
            rep = run_eval.evaluate_submissions(
                args.tasks_dir,
                sub_dir,
                out_rep,
                vlm_backend="none",
                system_id="MiniMax-H3-FL2VA-Q4_K",
            )
            jsonschema.validate(instance=rep, schema=rep_schema)
            print(f"[CHECKPOINT {n_done} DONE] {json.dumps(rep['regime_summary'])}", flush=True)

    if completed_tasks >= 8:
        maybe_eval_checkpoint(completed_tasks, force=False)

    gpu_ids = [int(g.strip()) for g in args.gpus.split(",") if g.strip()]

    def worker(gpu_id: int) -> None:
        nonlocal completed_tasks
        cfg = RunnerConfig(
            gpu_id=gpu_id,
            max_vram_gb=18,
            max_ram_gb=24,
            min_free_vram_mib=14000,
            min_avail_ram_mb=18000,
            max_gpu_temp_c=82,
        )
        if args.sd_cli_bin:
            cfg.sd_cli_bin = args.sd_cli_bin
        if args.cuda_lib_dir:
            cfg.cuda_lib_dir = args.cuda_lib_dir
        if args.models_dir is not None:
            mdir = args.models_dir
            cfg.diffusion_model = str(mdir / "minimax_h3_fl2va_pruned-Q4_K.gguf")
            cfg.ref2va_diffusion_model = str(mdir / "minimax_h3_ref2va_pruned-Q4_K.gguf")
            cfg.text_encoder = str(mdir / "qwen3vl_32b_minimax_h3-Q4_K_M.gguf")
            cfg.vae_model = str(mdir / "vae" / "minimax_h3_video_vae_fp16.safetensors")
            cfg.audio_vae_model = str(mdir / "vae" / "minimax_h3_audio_vae_fp32.safetensors")
        while True:
            try:
                tid = q.get_nowait()
            except queue.Empty:
                return
            try:
                task_path = args.tasks_dir / f"{tid}.json"
                turn_ids = _task_turn_ids(args.tasks_dir, tid, args.all_turns)
                _, turn1_prompt, _, _, _ = load_task_prompt(task_path, 1)
                task_ok = True

                for turn_id in turn_ids:
                    mp4_dst = sub_dir / f"{tid}_t{turn_id}.mp4"
                    json_dst = sub_dir / f"{tid}_t{turn_id}.json"
                    if (tid, turn_id) in done_pairs or (mp4_dst.exists() and json_dst.exists()):
                        continue

                    for _ in range(4):
                        _, total_mb, avail_mb = query_ram_mb()
                        if total_mb == 0 or avail_mb >= 20000:
                            break
                        print(f"[GPU {gpu_id}] RAM guard wait (avail={avail_mb}MB)...", flush=True)
                        time.sleep(20)

                    turn_run_dir = runs_dir / f"{tid}_t{turn_id}"
                    init_img: str | None = None
                    if turn_id == 1:
                        prompt = turn1_prompt
                    else:
                        prev_mp4 = sub_dir / f"{tid}_t{turn_id - 1}.mp4"
                        if not prev_mp4.exists():
                            raise FileNotFoundError(f"Missing previous turn video {prev_mp4} for {tid} turn {turn_id}")
                        init_img = _extract_frame0(prev_mp4, turn_run_dir / f"t{turn_id - 1}_frame0.png")
                        _, turn_k_prompt, _, _, _ = load_task_prompt(task_path, turn_id)
                        prompt = f"{turn1_prompt}\nEdit instruction (Turn {turn_id}): {turn_k_prompt}"

                    req = GenerationRequest(
                        prompt=prompt,
                        out_dir=turn_run_dir,
                        task_id=tid,
                        workflow="D",
                        turn_id=turn_id,
                        width=args.width,
                        height=args.height,
                        frames=args.frames,
                        fps=args.fps,
                        steps=args.steps,
                        seed=args.seed,
                        init_img=init_img,
                    )
                    print(f"[GPU {gpu_id} START] {tid} t{turn_id}", flush=True)
                    res = run_generation(cfg, req)
                    shutil.copy2(res["artifacts"]["mp4"], mp4_dst)
                    sub = dict(res["submission"])
                    sub["video_path"] = mp4_dst.name
                    json_dst.write_text(
                        json.dumps(sub, indent=2, ensure_ascii=False), encoding="utf-8"
                    )
                    rec = {
                        "task_id": tid,
                        "turn_id": turn_id,
                        "gpu_id": gpu_id,
                        "wall_seconds": res["wall_seconds"],
                        "telemetry": res["telemetry"],
                        "video_stats": res["video_stats"],
                    }
                    with lock:
                        with tel_log.open("a", encoding="utf-8") as fh:
                            fh.write(json.dumps(rec) + "\n")
                    print(
                        f"[GPU {gpu_id} CLIP DONE] {tid}_t{turn_id}: {res['wall_seconds']}s "
                        f"VRAM={res['telemetry']['max_vram_used_mib']}MiB temp={res['telemetry']['max_temp_c']}C",
                        flush=True,
                    )

                if task_ok:
                    with lock:
                        completed_tasks += 1
                        cur_n = completed_tasks
                    print(f"[GPU {gpu_id} TASK {cur_n}/{len(ordered)}] {tid} complete", flush=True)
                    maybe_eval_checkpoint(cur_n)
            except Exception as exc:
                print(f"[GPU {gpu_id} ERROR] {tid}: {exc}", flush=True)
            finally:
                q.task_done()

    threads = []
    for idx, gid in enumerate(gpu_ids):
        if idx > 0:
            time.sleep(4)  # stagger mmap/init slightly so host RAM doesn't spike simultaneously
        th = threading.Thread(target=worker, args=(gid,), daemon=True)
        th.start()
        threads.append(th)

    for th in threads:
        th.join()

    maybe_eval_checkpoint(completed_tasks, force=True)
    print(f"=== BENCH COMPLETE: {completed_tasks}/{len(ordered)} tasks ===", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
