#!/usr/bin/env python3
"""Local CPU end-to-end evaluator discrimination diagnostic (NOT real model scores).

Renders real MP4 files using `eval/physics_gt.py` + `eval/video_io.py` into
`audit/diag_validation/submissions/<system>/` for 5 benchmark tasks
(`R3d_01`, `R3d_02`, `R3d_03`, `R3d_05`, `R3c_05` multi-turn 1..3) under three
explicitly synthetic diagnostic profiles:
  1. Diag_Exact_Code      (workflow="C")  : exact RK4/analytic physics + clean edit locality
  2. Diag_Drifted_Physics (workflow="D")  : wrong physics laws + background edit drift
  3. Diag_Hybrid_Textured (workflow="H6") : exact RK4/analytic physics + textured backdrop + clean locality

Runs `eval.run_eval.evaluate_submissions` against `tasks/v1` and compares them with
`eval.compare_systems.compare_reports`, verifying schema compliance and clear separation.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Any

import jsonschema
import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from eval import compare_systems, physics_gt as P, run_eval, video_io  # noqa: E402

DIAG_ROOT = ROOT / "audit" / "diag_validation"
W, H = 384, 240
FPS = 24


def _make_bg(n: int, textured: bool = False, phase: float = 0.0) -> np.ndarray:
    if not textured:
        return np.full((n, H, W, 3), 0.90, dtype=np.float32)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    wall = np.zeros((H, W, 3), dtype=np.float32)
    # Soft sunlit upper wall + textured warm stone lower floor
    sky_mask = yy < (H * 0.78)
    grain = 0.04 * np.sin(xx * 0.14 + phase) * np.cos(yy * 0.18)
    wall[sky_mask, 0] = 0.84 + grain[sky_mask]
    wall[sky_mask, 1] = 0.87 + grain[sky_mask]
    wall[sky_mask, 2] = 0.91 + grain[sky_mask]
    wall[~sky_mask, 0] = 0.72 + grain[~sky_mask]
    wall[~sky_mask, 1] = 0.67 + grain[~sky_mask]
    wall[~sky_mask, 2] = 0.61 + grain[~sky_mask]
    return np.broadcast_to(wall[None, ...], (n, H, W, 3)).copy()


def _draw_disc(frame: np.ndarray, cx: float, cy: float, r: float, color: list[float]) -> None:
    yy, xx = np.ogrid[:H, :W]
    m = (xx - cx) ** 2 + (yy - cy) ** 2 <= r ** 2
    frame[m] = color


def _draw_rect(frame: np.ndarray, x0: int, y0: int, x1: int, y1: int, color: list[float]) -> None:
    x0c, x1c = max(0, x0), min(W, x1)
    y0c, y1c = max(0, y0), min(H, y1)
    if frame.ndim == 4:
        frame[:, y0c:y1c, x0c:x1c] = color
    else:
        frame[y0c:y1c, x0c:x1c] = color


def _render_incline(exact: bool, textured: bool) -> np.ndarray:
    params = {"theta_deg": 30, "mu": 0.0, "g": 9.81, "length_m": 2.0}
    gt = P.incline(**params)
    n = max(20, int(math.floor(gt["t_end"] * FPS)))  # active ramp descent window (~0.90s = 21 frames)
    arr = _make_bg(n, textured=textured)
    th = math.radians(30.0)
    x_start, y_start = 48.0, 48.0
    px_per_m = 135.0
    for f in range(n):
        t = min(f / FPS, gt["t_end"])
        if exact:
            s = float(np.interp(t, gt["t"], gt["s"]))
        else:
            # Constant speed (zero acceleration) — typical pure-pixel physics failure
            s = (t / max(gt["t_end"], 1e-6)) * params["length_m"]
        cx = x_start + s * px_per_m * math.cos(th)
        cy = y_start + s * px_per_m * math.sin(th)
        _draw_disc(arr[f], cx, cy, 13.0, [0.92, 0.12, 0.12])
    return arr


def _render_projectile(exact: bool, textured: bool) -> np.ndarray:
    n = 60  # 2.5s @ 24fps
    arr = _make_bg(n, textured=textured)
    gt = P.projectile(6.0, 45, 9.81, 0.0)
    px_per_m = 78.0
    for f in range(n):
        t = min(f / FPS, gt["t_end"])
        if exact:
            xm = float(np.interp(t, gt["t"], gt["x"]))
            ym = float(np.interp(t, gt["t"], gt["y"]))
            cx = 44.0 + xm * px_per_m
            cy = 200.0 - ym * px_per_m
        else:
            # Linear diagonal drift without gravity curvature
            cx = 44.0 + (f / (n - 1)) * 280.0
            cy = 180.0 - (f / (n - 1)) * 90.0
        _draw_disc(arr[f], cx, cy, 12.0, [0.92, 0.12, 0.12])
    return arr


def _render_collision(exact: bool, textured: bool) -> np.ndarray:
    n = 72  # 3.0s @ 24fps
    arr = _make_bg(n, textured=textured)
    gt = P.elastic_collision_1d(0.17, 0.17, 2.0, 0.0, 0.2, 1.4, 0.03, t_end=3.2)
    px_per_m = 135.0
    for f in range(n):
        t = f / FPS
        if exact:
            x1 = float(np.interp(t, gt["t"], gt["x1"]))
            x2 = float(np.interp(t, gt["t"], gt["x2"]))
        else:
            # Failed exchange: both balls bounce away / move synchronously together
            x1 = 0.2 + 0.45 * t
            x2 = 1.4 + 0.15 * t
        _draw_disc(arr[f], 30.0 + x1 * px_per_m, H * 0.55, 13.0, [0.92, 0.12, 0.12])
        _draw_disc(arr[f], 30.0 + x2 * px_per_m, H * 0.55, 13.0, [0.12, 0.22, 0.90])
    return arr


def _render_bounce(exact: bool, textured: bool) -> np.ndarray:
    n = 144  # 6.0s @ 24fps -> >= 4 clean peaks
    arr = _make_bg(n, textured=textured)
    gt = P.bounce(1.8, 0.75, 9.81, t_end=6.2)
    px_per_m = 92.0
    for f in range(n):
        t = f / FPS
        if exact:
            ym = float(np.interp(t, gt["t"], gt["y"]))
        else:
            # Uniform gentle sinusoidal hover failing restitution decay
            ym = 0.9 + 0.45 * math.sin(2.0 * math.pi * 0.4 * t)
        _draw_disc(arr[f], W * 0.5, 206.0 - ym * px_per_m, 13.0, [0.12, 0.78, 0.18])
    return arr


def _draw_plaque(frames: np.ndarray, text: str, bg_color: list[float]) -> None:
    from PIL import ImageFont

    fnt = ImageFont.load_default()
    for p in ("C:/Windows/Fonts/arial.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        if Path(p).exists():
            try:
                fnt = ImageFont.truetype(p, size=18)
                break
            except OSError:
                pass
    _draw_rect(frames, 10, 10, 310, 44, bg_color)
    im = Image.fromarray((np.clip(frames[0], 0, 1) * 255).astype(np.uint8))
    ImageDraw.Draw(im).text((16, 17), text, fill=(18, 22, 28), font=fnt)
    patch = np.asarray(im, dtype=np.float32)[10:44, 10:310] / 255.0
    frames[:, 10:44, 10:310] = patch


def _render_pendulum_turns(exact: bool, textured: bool) -> dict[int, np.ndarray]:
    n = 168  # 7.0s @ 24fps -> >3 full oscillations
    rng = np.random.default_rng(123)
    gt = P.pendulum(1.0, 10.0, 9.81, t_end=7.2)
    base = _make_bg(n, textured=textured)
    # Turn 1 plaque rectangle top-left (keep lum > 0.22 so 'dark_on_light' tracks only the bob)
    _draw_plaque(base, "L = 1.00 m | T = 2.01 s" if exact else "L = 9.99 m | ??", [0.84, 0.87, 0.92])

    def _draw_swing(bg: np.ndarray, bob_color: list[float], period_scale: float) -> np.ndarray:
        out = bg.copy()
        for f in range(n):
            t = f / FPS
            t_q = (t * period_scale) % gt["t"][-1] if not exact else t
            th = float(np.interp(t_q, gt["t"], gt["theta"]))
            bob_x = W * 0.5 + 115.0 * math.sin(th) * 3.2
            bob_y = 32.0 + 145.0 * math.cos(th)
            _draw_disc(out[f], bob_x, bob_y, 14.0, bob_color)
        return out

    if exact:
        t1 = _draw_swing(base, [0.06, 0.06, 0.08], 1.0)  # dark_on_light
        t2 = _draw_swing(base, [0.95, 0.45, 0.06], 1.0)  # orange amber bob
        bg_t3 = base.copy()
        _draw_plaque(bg_t3, "E = const | theta0 = 10 deg", [0.90, 0.85, 0.48])  # Turn 3 local plaque edit
        t3 = _draw_swing(bg_t3, [0.95, 0.45, 0.06], 1.0)
    else:
        # Wrong swing period (1.65x too fast) + global background drift on Turn 2 & Turn 3
        t1 = _draw_swing(base, [0.06, 0.06, 0.08], 1.65)
        drift2 = np.clip(base + rng.normal(0.0, 0.07, base.shape).astype(np.float32), 0, 1)
        t2 = _draw_swing(drift2, [0.95, 0.45, 0.06], 1.65)
        drift3 = np.clip(drift2 + 0.06 + rng.normal(0.0, 0.05, base.shape).astype(np.float32), 0, 1)
        t3 = _draw_swing(drift3, [0.95, 0.45, 0.06], 1.65)

    return {1: t1, 2: t2, 3: t3}


def _write_sub(sub_dir: Path, task_id: str, workflow: str, system: str, turn_id: int, arr: np.ndarray, reuse: float | None = None) -> None:
    mp4 = sub_dir / f"{task_id}_t{turn_id}.mp4"
    video_io.save_video(arr, mp4, fps=FPS)
    proxy: dict[str, Any] = {
        "dit_calls": 0 if workflow == "C" else 1,
        "dit_frames_generated": 0 if workflow == "C" else int(len(arr)),
        "dit_pixel_fraction": 0.0 if workflow == "C" else (0.12 if (workflow.startswith("H") and turn_id >= 2) else 1.0),
    }
    if turn_id >= 2 and reuse is not None:
        proxy["frames_reused_from_prev_turn"] = reuse
    payload = {
        "task_id": task_id,
        "workflow": workflow,
        "system": system,
        "seed": 42,
        "turn_id": turn_id,
        "video_path": mp4.name,
        "video_meta": {"width": W, "height": H, "frames": int(len(arr)), "fps": float(FPS)},
        "compute_proxy": proxy,
    }
    (sub_dir / f"{task_id}_t{turn_id}.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")


def main() -> int:
    sub_root = DIAG_ROOT / "submissions"
    rep_root = DIAG_ROOT / "reports"
    profiles = [
        ("Diag_Exact_Code", "C", True, False),
        ("Diag_Drifted_Physics", "D", False, True),
        ("Diag_Hybrid_Textured", "H6", True, True),
    ]

    rep_dirs: list[Path] = []
    rep_schema = json.loads((ROOT / "schema" / "eval_report.schema.json").read_text(encoding="utf-8"))

    for sys_id, wf, exact, textured in profiles:
        sdir = sub_root / sys_id
        rdir = rep_root / sys_id
        sdir.mkdir(parents=True, exist_ok=True)

        _write_sub(sdir, "R3d_01", wf, sys_id, 1, _render_incline(exact, textured))
        _write_sub(sdir, "R3d_02", wf, sys_id, 1, _render_projectile(exact, textured))
        _write_sub(sdir, "R3d_03", wf, sys_id, 1, _render_collision(exact, textured))
        _write_sub(sdir, "R3d_05", wf, sys_id, 1, _render_bounce(exact, textured))

        pturns = _render_pendulum_turns(exact, textured)
        for tid, arr in pturns.items():
            reuse = 1.0 if (exact and tid >= 2) else 0.0
            _write_sub(sdir, "R3c_05", wf, sys_id, tid, arr, reuse=reuse)

        report = run_eval.evaluate_submissions(
            ROOT / "tasks" / "v1",
            sdir,
            rdir,
            vlm_backend="none",
            system_id=sys_id,
        )
        jsonschema.validate(instance=report, schema=rep_schema)
        t1_r3 = report["regime_summary"]["R3_hybrid"]["mean_track1_pass_rate"]
        print(f"Diagnostic [{sys_id}] ({wf}): R3_hybrid Track-1 mean pass = {t1_r3:.4f}")
        rep_dirs.append(rdir)

    cmp_path = DIAG_ROOT / "comparison.md"
    md = compare_systems.compare_reports(rep_dirs, cmp_path)
    print(f"\nWrote diagnostic comparison -> {cmp_path.relative_to(ROOT)}\n")
    print(md)

    exact_r3 = json.loads((rep_root / "Diag_Exact_Code" / "results.json").read_text())["regime_summary"]["R3_hybrid"]["mean_track1_pass_rate"]
    drift_r3 = json.loads((rep_root / "Diag_Drifted_Physics" / "results.json").read_text())["regime_summary"]["R3_hybrid"]["mean_track1_pass_rate"]
    hybrid_r3 = json.loads((rep_root / "Diag_Hybrid_Textured" / "results.json").read_text())["regime_summary"]["R3_hybrid"]["mean_track1_pass_rate"]
    assert exact_r3 >= 0.85, f"Expected Diag_Exact_Code >= 0.85, got {exact_r3}"
    assert hybrid_r3 >= 0.85, f"Expected Diag_Hybrid_Textured >= 0.85, got {hybrid_r3}"
    assert drift_r3 <= 0.35, f"Expected Diag_Drifted_Physics <= 0.35, got {drift_r3}"
    print("DISCRIMINATION ASSERTIONS PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
