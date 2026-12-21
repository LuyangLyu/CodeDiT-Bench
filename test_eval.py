"""End-to-end unit tests for CodeDiT-Bench eval suite (no toy baseline claims).

Tests:
1-5. physics_gt analytic & RK4 checks
6-8. trackers & preservation unit tests
9.   vlm_judge accuracy-aware penalty
10.  full run_eval + eval_report.schema.json + compare_systems on synthetic fixtures (runs when imageio is available)

Usage: python test_eval.py
"""
import importlib.util
import json
import pathlib
import sys
import tempfile

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from eval import physics_gt as P  # noqa: E402
from eval import ocr_eval, preservation, trackers, vlm_judge  # noqa: E402

rng = np.random.default_rng(0)


def _draw_disc(frame, cx_px, cy_px, radius_px, rgb):
    h, w, _ = frame.shape
    yy, xx = np.mgrid[0:h, 0:w]
    m = ((xx - cx_px) ** 2 + (yy - cy_px) ** 2) <= radius_px ** 2
    frame[m] = rgb


def test_incline_acceleration_recovery():
    r = P.incline(30, 0.0, 9.81, 2.0)
    s = r["s"] + rng.normal(0, 0.005, len(r["s"]))
    assert P.rel_error(P.fit_acceleration(r["t"], s), 4.905) < 0.05


def test_pendulum_period_recovery():
    r = P.pendulum(1.0, 10, 9.81)
    sub = slice(None, None, 8)
    th = r["theta"][sub] + rng.normal(0, 0.002, len(r["theta"][sub]))
    assert P.rel_error(P.estimate_period(r["t"][sub], th), 2.010) < 0.02


def test_spring_period_recovery():
    r = P.spring_mass(0.5, 20.0, 0.1)
    assert P.rel_error(P.estimate_period(r["t"], r["x"]), 0.9935) < 0.01


def test_trajectory_rmse_detects_wrong_physics():
    ref = P.projectile(6.0, 45, 9.81)
    good = np.stack([ref["x"], ref["y"]], 1) + rng.normal(0, 0.01, (len(ref["x"]), 2))
    bad = P.projectile(6.0, 45, 1.62)
    assert P.trajectory_rmse(good, np.stack([ref["x"], ref["y"]], 1)) < 0.05
    assert P.trajectory_rmse(np.stack([bad["x"], bad["y"]], 1), np.stack([ref["x"], ref["y"]], 1)) > 0.5


def test_collision_exchanges_velocity():
    r = P.elastic_collision_1d(0.17, 0.17, 2.0, 0.0, 0.2, 1.4, 0.03)
    assert abs(r["v1_after"]) < 1e-9 and abs(r["v2_after"] - 2.0) < 1e-9


def test_tracker_projectile_video():
    gt = P.projectile(6.0, 45, 9.81)
    fps, n, h, w = 16, 24, 240, 360
    frames = np.full((n, h, w, 3), 0.9, dtype=np.float32)
    scale = 75.0
    for f in range(n):
        t = min(f / fps, gt["t_end"])
        xm = float(np.interp(t, gt["t"], gt["x"]))
        ym = float(np.interp(t, gt["t"], gt["y"]))
        _draw_disc(frames[f], 40.0 + xm * scale, 200.0 - ym * scale, 12, [0.9, 0.1, 0.1])
    res = trackers.eval_projectile(frames, {"v0": 6.0, "angle_deg": 45, "g": 9.81, "h0": 0.0}, color="red", fps=fps)
    assert res["status"] == "ok" and res["passed"], res


def test_tracker_count_order_timing():
    fps, dur = 16, 6
    n, h, w = fps * dur, 240, 360
    frames = np.full((n, h, w, 3), 0.85, dtype=np.float32)
    colors = ["red", "blue", "green", "yellow", "purple"]
    rgbs = [[0.9, 0.1, 0.1], [0.1, 0.25, 0.9], [0.1, 0.8, 0.2], [0.92, 0.92, 0.1], [0.7, 0.15, 0.85]]
    onsets = [0.5, 1.5, 2.5, 3.5, 4.5]
    for f in range(n):
        t = f / fps
        for k, (ons, rgb) in enumerate(zip(onsets, rgbs)):
            if t >= ons:
                _draw_disc(frames[f], 50 + k * 60, 120, 14, rgb)
    res = trackers.eval_count_order_timing(frames, colors, onsets, fps=fps)
    assert res["passed"] and res["order_acc"] == 1.0, res


def test_preservation_local_vs_drifted():
    n, h, w = 16, 120, 160
    bg = rng.uniform(0.2, 0.7, (1, h, w, 3)).astype(np.float32)
    base = np.repeat(bg, n, axis=0)
    local_edit = base.copy()
    mask = np.zeros((n, h, w), dtype=bool)
    mask[:, 45:75, 65:95] = True
    local_edit[:, 45:75, 65:95] = [0.9, 0.1, 0.1]
    res_good = preservation.eval_preservation(base, local_edit, edit_mask=mask)
    assert res_good["passed"] and res_good["outside_mask_psnr"] >= 59.0, res_good

    drifted = np.clip(local_edit + rng.normal(0, 0.08, local_edit.shape).astype(np.float32), 0, 1)
    res_bad = preservation.eval_preservation(base, drifted, edit_mask=mask)
    assert not res_bad["passed"] and res_bad["outside_mask_ucr"] > 0.3, res_bad


def test_cumulative_drift_multi_turn():
    rng = np.random.default_rng(7)
    t1 = np.full((12, 64, 64, 3), 0.35, dtype=np.float32)
    mask = np.zeros((12, 64, 64), dtype=bool)
    mask[:, 16:40, 16:40] = True
    t2 = t1.copy()
    t2[mask] = 0.75
    t3_clean = t2.copy()
    t3_clean[mask] = 0.90
    res_ok = preservation.eval_cumulative_drift(t1, t2, t3_clean, edit_mask=mask)
    assert res_ok["passed"] and res_ok["cumulative_ucr"] == 0.0, res_ok

    # Cumulative subtle drift across turns (4% per turn -> undetectable per turn if small, but fails Turn 1->3)
    t2_d = np.clip(t2 + rng.uniform(-0.04, 0.04, t2.shape).astype(np.float32), 0, 1)
    t3_d = np.clip(t2_d + rng.uniform(0.03, 0.07, t2.shape).astype(np.float32), 0, 1)
    res_drift = preservation.eval_cumulative_drift(t1, t2_d, t3_d, edit_mask=mask, delta=0.05, ucr_max=0.08)
    assert res_drift["cumulative_ucr"] > 0.5 and not res_drift["passed"], res_drift


def test_accuracy_aware_score():
    from eval import pairwise_elo, roi_crops

    high_real_wrong = vlm_judge.accuracy_aware_score(1.0, [False, False, False, False, True])
    high_real_right = vlm_judge.accuracy_aware_score(1.0, [True, True, True, True, True])
    assert high_real_wrong == 0.4 and high_real_right == 1.0

    parsed_010 = vlm_judge._finalize_parsed(
        {"rubrics": [{"id": "r1"}, {"id": "r2"}]},
        {"rubrics": {"r1": True, "r2": True}, "realism_0_10": 8.5, "seam_0_10": 9.0, "notes": "clean"},
    )
    assert parsed_010["realism_0_1"] == 0.85 and parsed_010["accuracy_aware_score"] == 0.85
    assert parsed_010["seam_0_10"] == 9.0

    # Swapped pairwise vote logic & Bradley-Terry MLE Elo ranking
    assert pairwise_elo.resolve_swapped_vote("A", "B") == ("a", True)
    assert pairwise_elo.resolve_swapped_vote("B", "A") == ("b", True)
    assert pairwise_elo.resolve_swapped_vote("A", "A") == ("tie", False)
    matches = [
        {"system_a": "Hybrid", "system_b": "PureDiT", "winner": "a"},
        {"system_a": "Hybrid", "system_b": "PureCode", "winner": "a"},
        {"system_a": "PureCode", "system_b": "PureDiT", "winner": "a"},
        {"system_a": "Hybrid", "system_b": "PureDiT", "winner": "a"},
    ]
    bt = pairwise_elo.fit_bradley_terry_elo(matches, n_bootstrap=200)
    top_sys = [r["system"] for r in bt["rankings"]]
    assert top_sys == ["Hybrid", "PureCode", "PureDiT"], bt

    # ROI box detector on synthetic video
    vid = np.full((8, 240, 320, 3), 0.2, dtype=np.float32)
    vid[:, 40:100, 200:260, :] = 0.8
    for f in range(8):
        vid[f, 120:160, 40 + f * 5 : 70 + f * 5, 0] = 0.95
    boxes = roi_crops.detect_roi_boxes(vid, n_boxes=2, crop_size=120)
    assert len(boxes) == 2 and boxes[0][0] == "ROI-Motion" and boxes[1][0] == "ROI-Detail"

    # Dual native MP4 + ROI comparison plate payload check
    with tempfile.TemporaryDirectory() as tmp:
        tp = pathlib.Path(tmp)
        plate = tp / "plate.png"
        va = tp / "a.mp4"
        vb = tp / "b.mp4"
        plate.write_bytes(b"png")
        va.write_bytes(b"mp4a")
        vb.write_bytes(b"mp4b")
        p_vid = pairwise_elo.build_pairwise_payload_parts(plate, "judge", "gemini", va, vb, send_video=True)
        assert [x.get("inline_data", {}).get("mime_type") for x in p_vid[1:]] == ["video/mp4", "video/mp4", "image/png"]
        p_img = pairwise_elo.build_pairwise_payload_parts(plate, "judge", "gemini", va, vb, send_video=False)
        assert [x.get("inline_data", {}).get("mime_type") for x in p_img[1:]] == ["image/png"]


def test_ocr_order_sequence():
    from PIL import Image, ImageDraw, ImageFont

    def _font(sz):
        for p in ("C:/Windows/Fonts/arial.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
            if pathlib.Path(p).exists():
                try:
                    return ImageFont.truetype(p, size=sz)
                except OSError:
                    pass
        return ImageFont.load_default()

    f_big = _font(40)
    evs = ["00:00", "00:02", "00:04"]
    frames = []
    for label in evs:
        im = Image.new("RGB", (480, 180), (15, 23, 42))
        ImageDraw.Draw(im).text((40, 60), label, fill=(248, 250, 252), font=f_big)
        arr = np.asarray(im, dtype=np.float32) / 255.0
        frames.extend([arr, arr])
    res = ocr_eval.eval_text_order(np.stack(frames, axis=0), evs, cer_max=0.10, n_sample_frames=6)
    assert res["status"] == "ok" and res["order_acc"] == 1.0 and res["passed"], res


def test_ocr_eval_real_text_frame():
    from PIL import Image, ImageDraw, ImageFont

    if not ocr_eval.has_ocr_backend():
        raise AssertionError("Expected rapidocr_onnxruntime or easyocr backend to be installed")

    def _font(sz):
        for p in ("C:/Windows/Fonts/arial.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "C:/Windows/Fonts/consola.ttf"):
            if pathlib.Path(p).exists():
                try:
                    return ImageFont.truetype(p, size=sz)
                except OSError:
                    pass
        return ImageFont.load_default()

    f_big = _font(36)
    img_ok = Image.new("RGB", (640, 240), (15, 23, 42))
    d1 = ImageDraw.Draw(img_ok)
    d1.text((40, 40), "ALT 1,420 m", fill=(248, 250, 252), font=f_big)
    d1.text((40, 120), "SPD 68 km/h", fill=(248, 250, 252), font=f_big)
    frames_ok = np.repeat(np.asarray(img_ok, dtype=np.float32)[None] / 255.0, 4, axis=0)
    res_ok = ocr_eval.eval_text_targets(frames_ok, ["ALT 1,420 m", "SPD 68 km/h"], cer_max=0.10, n_sample_frames=2)
    assert res_ok["status"] == "ok" and res_ok["passed"], res_ok

    img_bad = Image.new("RGB", (640, 240), (15, 23, 42))
    d2 = ImageDraw.Draw(img_bad)
    d2.text((40, 40), "XZQ 9999", fill=(248, 250, 252), font=f_big)
    frames_bad = np.repeat(np.asarray(img_bad, dtype=np.float32)[None] / 255.0, 4, axis=0)
    res_bad = ocr_eval.eval_text_targets(frames_bad, ["ALT 1,420 m", "SPD 68 km/h"], cer_max=0.10, n_sample_frames=2)
    assert res_bad["status"] == "ok" and not res_bad["passed"], res_bad


def test_end_to_end_eval_and_compare():
    if importlib.util.find_spec("imageio") is None and importlib.util.find_spec("cv2") is None:
        print("skip test_end_to_end_eval_and_compare (neither imageio nor cv2 installed locally)")
        return
    from eval import compare_systems, run_eval, video_io  # noqa: E402

    root = pathlib.Path(__file__).parent
    with tempfile.TemporaryDirectory() as tmp:
        tmp_p = pathlib.Path(tmp)
        sub_a = tmp_p / "sub_a"
        sub_b = tmp_p / "sub_b"
        sub_a.mkdir()
        sub_b.mkdir()

        # Synthetic fixture for R3d_02 projectile (correct physics in sub_a, wrong uniform-line in sub_b)
        gt = P.projectile(6.0, 45, 9.81)
        fps, n, h, w = 24, 36, 240, 360
        fa = np.full((n, h, w, 3), 0.9, dtype=np.float32)
        fb = np.full((n, h, w, 3), 0.9, dtype=np.float32)
        for f in range(n):
            t = min(f / fps, gt["t_end"])
            xm = float(np.interp(t, gt["t"], gt["x"]))
            ym = float(np.interp(t, gt["t"], gt["y"]))
            _draw_disc(fa[f], 40.0 + xm * 75.0, 200.0 - ym * 75.0, 12, [0.9, 0.1, 0.1])
            _draw_disc(fb[f], 40.0 + f * 7.0, 160.0, 12, [0.9, 0.1, 0.1])
        video_io.save_video(fa, sub_a / "R3d_02_t1.mp4", fps=fps)
        video_io.save_video(fb, sub_b / "R3d_02_t1.mp4", fps=fps)

        (sub_a / "R3d_02_t1.json").write_text(json.dumps({
            "task_id": "R3d_02", "workflow": "H5", "system": "SimFixture", "turn_id": 1,
            "video_path": "R3d_02_t1.mp4",
            "compute_proxy": {"dit_calls": 1, "dit_frames_generated": 36, "dit_pixel_fraction": 1.0}
        }), encoding="utf-8")
        (sub_b / "R3d_02_t1.json").write_text(json.dumps({
            "task_id": "R3d_02", "workflow": "D", "system": "NaiveFixture", "turn_id": 1,
            "video_path": "R3d_02_t1.mp4",
            "compute_proxy": {"dit_calls": 1, "dit_frames_generated": 36, "dit_pixel_fraction": 1.0}
        }), encoding="utf-8")

        rep_a = run_eval.evaluate_submissions(root / "tasks" / "v1", sub_a, tmp_p / "rep_a", system_id="H5_Sim")
        rep_b = run_eval.evaluate_submissions(root / "tasks" / "v1", sub_b, tmp_p / "rep_b", system_id="D_Naive")
        assert rep_a["regime_summary"]["R3_hybrid"]["mean_track1_pass_rate"] == 1.0, rep_a
        assert rep_b["regime_summary"]["R3_hybrid"]["mean_track1_pass_rate"] == 0.0, rep_b
        assert "video_metrics_summary" in rep_a and "rsi_feedback" in rep_a["results"][0]

        md = compare_systems.compare_reports([tmp_p / "rep_a", tmp_p / "rep_b"], tmp_p / "cmp.md", tasks_dir=root / "tasks" / "v1")
        assert "H5_Sim" in md and "D_Naive" in md and "100.0%" in md and "0.0%" in md and "Flow Dyn" in md


def test_video_metrics_scoring_and_blind_judge():
    from eval import compare_systems, scoring, video_metrics

    # 1. Video metrics: blank/frozen detection + optical flow & sharpness + graceful CLIP/DINO skip
    blank = np.zeros((10, 120, 160, 3), dtype=np.float32)
    vm_blank = video_metrics.eval_video_metrics(blank, prompt="test", mode="full")
    assert vm_blank["temporal"]["is_blank_or_corrupt"] is True
    assert vm_blank["temporal"]["is_frozen_static"] is True
    assert vm_blank["flow_sharpness"]["status"] == "ok"
    assert vm_blank["clip"]["status"] in ("ok", "skipped_missing_dependency")
    assert vm_blank["dino"]["status"] in ("ok", "skipped_missing_dependency")

    moving = np.full((12, 120, 160, 3), 0.25, dtype=np.float32)
    for f in range(12):
        _draw_disc(moving[f], 25 + f * 9, 60, 14, [0.9, 0.2, 0.2])
    vm_mov = video_metrics.eval_video_metrics(moving, prompt="red ball moving", mode="fast")
    assert vm_mov["temporal"]["is_blank_or_corrupt"] is False
    assert vm_mov["temporal"]["is_frozen_static"] is False
    assert vm_mov["flow_sharpness"]["flow_dynamic_degree"] > 0.0

    # 2. Blind leak redaction & style calibration guard
    redacted = vlm_judge.redact_blind_text("Generated by Minimax-H3 via ComfyUI -> foo/bar.mp4 Pure-DiT")
    assert "minimax" not in redacted.lower() and "comfyui" not in redacted.lower() and ".mp4" not in redacted.lower()

    cal = vlm_judge._finalize_parsed(
        {"rubrics": [{"id": "r1"}, {"id": "r2"}]},
        {
            "visual_style_detected": "2d_vector_graphic",
            "graphic_clarity_raw": 0.96,
            "photorealism_raw": 0.88,
            "rubrics": {"r1": 2, "r2": 2},
        },
        presentation_target="mixed",
    )
    assert cal["photorealism_raw"] <= 0.20 and cal["graphic_clarity_raw"] == 0.96

    # 3. Symmetric bottleneck AND-gate: high precision + 0 photorealism FAILS R3 mixed, PASSES R1 graphic_clarity!
    t_r3 = {"task_id": "R3a_01", "regime": "R3_hybrid"}
    t_r1 = {"task_id": "R1_01", "regime": "R1_pure_code"}
    turn = {
        "turn_id": 1,
        "rubrics": [
            {"id": "r1", "dimension": "controllability"},
            {"id": "r2", "dimension": "seam"},
        ],
    }
    vlm_vec = {
        "status": "ok",
        "rubrics": {"r1": 2, "r2": 2},
        "graphic_clarity_raw": 0.98,
        "photorealism_raw": 0.10,
        "visual_style_detected": "2d_vector_graphic",
        "injection_suspected": False,
    }
    s_r3 = scoring.score_turn_decoupled(t_r3, turn, {"c1": {"passed": True}}, vlm_vec, vm_mov)
    assert s_r3["joint_pass"] is False and s_r3["axis_scores"]["presentation"] == 0.10
    assert s_r3["rsi_feedback"]["bottleneck_axis"] == "presentation"

    s_r1 = scoring.score_turn_decoupled(t_r1, turn, {"c1": {"passed": True}}, vlm_vec, vm_mov)
    assert s_r1["joint_pass"] is True and s_r1["axis_scores"]["presentation"] == 0.98

    # Visual prompt-injection flag hard-blocks pass
    vlm_inj = dict(vlm_vec, injection_suspected=True)
    s_inj = scoring.score_turn_decoupled(t_r1, turn, {"c1": {"passed": True}}, vlm_inj, vm_mov)
    assert s_inj["joint_pass"] is False and "injection_suspected" in s_inj["constraint_violations"]

    # 4. Lexicographic ranking prefers passing candidate over high-realism blocked candidate
    k_pass = scoring.lexicographic_rank_key({"joint_pass": True, "constraint_violations": [], "axis_scores": {"joint_score": 0.72}, "rsi_feedback": {"axis_gaps": {"precision": 0.1}}, "compute_proxy": {"dit_pixel_fraction": 0.5, "dit_calls": 1}})
    k_fail = scoring.lexicographic_rank_key({"joint_pass": False, "constraint_violations": ["c1"], "axis_scores": {"joint_score": 0.0}, "rsi_feedback": {"axis_gaps": {"precision": 1.0}}, "compute_proxy": {"dit_pixel_fraction": 1.0, "dit_calls": 1}})
    assert k_pass > k_fail

    # 5. Cross-judge agreement helper
    rep_x = {"results": [{"task_id": "R1_01", "turn_id": 1, "joint_pass": True, "axis_scores": {"joint_score": 0.90}, "vlm_judge": {"rubrics": {"r1": 2, "r2": 2}}}]}
    rep_y = {"results": [{"task_id": "R1_01", "turn_id": 1, "joint_pass": True, "axis_scores": {"joint_score": 0.85}, "vlm_judge": {"rubrics": {"r1": 2, "r2": 1}}}]}
    agr = compare_systems.cross_judge_agreement(rep_x, rep_y)
    assert agr["pass_agreement"] == 1.0 and agr["rubric_within_1"] == 1.0 and agr["rubric_exact"] == 0.5

    # 6. No stale placeholder judge models & blind pairwise prompt
    vlm_src = (pathlib.Path(__file__).parent / "eval" / "vlm_judge.py").read_text(encoding="utf-8")
    elo_src = (pathlib.Path(__file__).parent / "eval" / "pairwise_elo.py").read_text(encoding="utf-8")
    for bad_model in ("gemini-2.5-flash", "gpt-4o", "claude-opus-4-6"):
        assert bad_model not in vlm_src and bad_model not in elo_src, bad_model
    from eval import pairwise_elo as _pe
    bp = _pe.build_pairwise_prompt(t_r3, {"turn_id": 1, "instruction": "test", "rubrics": []})
    assert "R3_hybrid" not in bp and "regime" not in bp.lower()

    # 7. Pure-acting R2 task gets precision=1.0 (no false None joint_pass) & Turn-1 preservation blends into temporal
    t_r2 = {"task_id": "R2_01", "regime": "R2_pure_dit"}
    turn_r2 = {
        "turn_id": 1,
        "rubrics": [
            {"id": "r1", "dimension": "realism"},
            {"id": "r2", "dimension": "preservation"},
        ],
    }
    vlm_r2 = {
        "status": "ok",
        "rubrics": {"r1": 2, "r2": 2},
        "graphic_clarity_raw": 0.80,
        "photorealism_raw": 0.85,
        "visual_style_detected": "photoreal_synthetic",
        "injection_suspected": False,
    }
    s_r2 = scoring.score_turn_decoupled(t_r2, turn_r2, {"c1": {"passed": None}}, vlm_r2, vm_mov)
    assert s_r2["axis_scores"]["precision"] == 1.0, s_r2
    assert s_r2["joint_pass"] is True and s_r2["axis_scores"]["joint_score"] is not None, s_r2
    assert s_r2["axis_scores"]["temporal"] > vm_mov["temporal"]["motion_smoothness"] - 1e-6

    # 8. Zero-leakage manifest_public.jsonl & aligned 8-task seed split
    root = pathlib.Path(__file__).parent
    si = json.loads((root / "tasks" / "seed" / "seed_index.json").read_text(encoding="utf-8"))
    assert si["count"] == 8 and len(si["task_ids"]) == 8
    leak_keys = {"regime", "subtask", "axes", "metrics", "constraints", "rubrics", "physics_ref", "frontier_failure_analysis", "hypothesis"}
    for sp, want_n in (("seed", 8), ("v1", 60), ("v1_full", 120)):
        lines = [json.loads(ln) for ln in (root / "tasks" / sp / "manifest_public.jsonl").read_text(encoding="utf-8").splitlines() if ln.strip()]
        assert len(lines) == want_n, (sp, len(lines))
        for row in lines:
            assert not (set(row.keys()) & leak_keys), (sp, row.get("task_id"))
            for tr in row.get("turns", []):
                assert not (set(tr.keys()) & leak_keys), (sp, row.get("task_id"))

    # 9. Mocked isolated read-only codex_cli backend (outside repo temp dir + stripped env)
    from unittest import mock
    import subprocess as _sp
    captured = {}

    def _fake_run(cmd, cwd, env, input, encoding, capture_output, check, timeout):
        captured["cmd"] = cmd
        captured["cwd"] = cwd
        captured["env"] = env
        out_idx = cmd.index("-o") + 1
        pathlib.Path(cmd[out_idx]).write_text(
            json.dumps({
                "scene_summary": "ok",
                "visual_style_detected": "2d_vector_graphic",
                "observed_transcriptions": ["RATIO 3:1"],
                "injection_suspected": False,
                "graphic_clarity_raw": 0.9,
                "photorealism_raw": 0.1,
                "realism_0_10": 1.0,
                "seam_0_10": 9.0,
                "rubrics": {"r1": 2, "r2": 2},
                "notes": "mocked codex",
            }),
            encoding="utf-8",
        )
        return _sp.CompletedProcess(cmd, 0, stdout="", stderr="")

    with tempfile.TemporaryDirectory() as tmp:
        img = pathlib.Path(tmp) / "cs.png"
        img.write_bytes(b"fake_png_bytes_for_codex_mock")
        old_key = vlm_judge.os.environ.get("VLM_API_KEY")
        vlm_judge.os.environ["VLM_API_KEY"] = "SHOULD_BE_STRIPPED"
        try:
            with mock.patch.object(vlm_judge, "_codex_executable", return_value="codex"), \
                 mock.patch.object(vlm_judge.subprocess, "run", side_effect=_fake_run):
                res_cx = vlm_judge.score_with_vlm(
                    t_r1,
                    {
                        "turn_id": 1,
                        "instruction": "Show planetary gear labeled RATIO 3:1",
                        "rubrics": [
                            {"id": "r1", "dimension": "controllability", "question": "Is RATIO 3:1 sharp?"},
                            {"id": "r2", "dimension": "seam", "question": "Are edges clean?"},
                        ],
                    },
                    img,
                    backend="codex_cli",
                    cache_dir=pathlib.Path(tmp) / "c",
                )
        finally:
            if old_key is None:
                vlm_judge.os.environ.pop("VLM_API_KEY", None)
            else:
                vlm_judge.os.environ["VLM_API_KEY"] = old_key
    assert res_cx["status"] == "ok" and res_cx["backend"] == "codex_cli", res_cx
    assert "VLM_API_KEY" not in captured["env"]
    assert not pathlib.Path(captured["cwd"]).resolve().is_relative_to(root.resolve())
    assert "-s" in captured["cmd"] and "read-only" in captured["cmd"]


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
