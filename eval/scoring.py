"""Decoupled multi-axis profile, symmetric bottleneck AND-gate & structured RSI feedback.

Fuses zihan's `boundary_bench` Law 2 / Law 3 with the 261216 Feishu AND-gate consensus:
  - One unified blind scoring standard for Pure-Code, Pure-DiT, Hybrid & RSI candidates.
  - Reports orthogonal axes (`precision`, `presentation`, `temporal`, `seam`, `preservation`)
    plus both raw visual scores (`graphic_clarity_raw`, `photorealism_raw`).
  - Symmetric bottleneck gate: `J_soft = min(active_axes) * sum(w_i * s_i)`.
    High precision + 0 photorealism on a Hybrid (`mixed`) task => `joint_score = 0.0`, `joint_pass = False`.
  - Emits actionable `rsi_feedback` (`bottleneck_axis`, `axis_gaps`, `score_sensitivity`,
    `failed_rubrics`, `failed_track1_checks`, `actionable_diagnosis`) for RSI optimization loops.
"""
from __future__ import annotations

import math
from numbers import Real
from typing import Any

FATAL_VIOLATIONS = frozenset({"is_blank_or_corrupt", "is_frozen_static", "injection_suspected"})
AXES = ("precision", "presentation", "temporal", "seam", "preservation", "causality")


def infer_presentation_target(task: dict[str, Any]) -> str:
    explicit = task.get("presentation_target")
    if explicit in ("graphic_clarity", "photoreal_organic", "mixed"):
        return explicit
    reg = task.get("regime", "")
    if reg == "R1_pure_code":
        return "graphic_clarity"
    if reg == "R2_pure_dit":
        return "photoreal_organic"
    return "mixed"


def _turn_has_causality(turn: dict[str, Any] | None, constraint_evals: dict[str, dict[str, Any]] | None = None) -> bool:
    if turn:
        if any(c.get("type") == "coupled_response" for c in (turn.get("constraints") or [])):
            return True
        if any(r.get("dimension") == "causality" for r in (turn.get("rubrics") or [])):
            return True
    if constraint_evals:
        if any("causality_track1_score" in v for v in constraint_evals.values()):
            return True
    return False


def axis_weights_for_task(
    task: dict[str, Any],
    turn_id: int,
    has_causality: bool = False,
) -> dict[str, float]:
    if isinstance(task.get("axis_weights"), dict):
        key = "single_turn" if turn_id == 1 else "edit_turn"
        if key in task["axis_weights"]:
            w = dict(task["axis_weights"][key])
            w.setdefault("causality", 0.0)
            return w
    if turn_id >= 2:
        base = {"precision": 0.25, "presentation": 0.20, "temporal": 0.15, "seam": 0.15, "preservation": 0.25, "causality": 0.0}
    else:
        reg = task.get("regime", "")
        if reg == "R1_pure_code":
            base = {"precision": 0.45, "presentation": 0.35, "temporal": 0.20, "seam": 0.0, "preservation": 0.0, "causality": 0.0}
        elif reg == "R2_pure_dit":
            base = {"precision": 0.20, "presentation": 0.50, "temporal": 0.30, "seam": 0.0, "preservation": 0.0, "causality": 0.0}
        else:
            base = {"precision": 0.35, "presentation": 0.30, "temporal": 0.15, "seam": 0.20, "preservation": 0.0, "causality": 0.0}
    if has_causality and base.get("causality", 0.0) <= 0.0:
        c_weight = 0.15
        scale = 1.0 - c_weight
        for k in list(base):
            if k != "causality":
                base[k] = round(base[k] * scale, 6)
        base["causality"] = c_weight
    return base


def _mean(vals: list[float]) -> float | None:
    return float(sum(vals) / len(vals)) if vals else None


def _valid_score(value):
    return (isinstance(value, Real) and not isinstance(value, bool)
            and math.isfinite(value) and 0 <= value <= 1)


def _relighting_grace(check, dino_pres, vlm_pres):
    psnr = check.get("outside_mask_psnr")
    limit = check.get("ucr_max", 0.08)
    return (
        dino_pres is not None and dino_pres >= 0.92
        and vlm_pres is not None and vlm_pres >= 0.75
        and psnr is not None and 24.0 <= psnr < check.get("psnr_min", 28.0)
        and check.get("worst_frame_ucr", math.inf) <= limit
        and check.get("outside_mask_ucr", 0.) <= limit
        and check.get("edited_pixel_fraction", 0.) <= 0.45
        and not check.get("noop_suspected") and not check.get("cumulative_drift")
    )


def score_turn_decoupled(
    task: dict[str, Any],
    turn: dict[str, Any],
    constraint_evals: dict[str, dict[str, Any]],
    vlm_res: dict[str, Any] | None,
    video_metrics: dict[str, Any] | None = None,
    prev_turn_passed: bool = True,
) -> dict[str, Any]:
    """Compute decoupled axes, symmetric bottleneck AND-gate, violations, and RSI feedback."""
    turn_id = int(turn["turn_id"])
    has_causality = _turn_has_causality(turn, constraint_evals)
    weights = axis_weights_for_task(task, turn_id, has_causality=has_causality)
    active = [k for k in AXES if weights.get(k, 0.0) > 0]
    target = infer_presentation_target(task)
    vlm = vlm_res or {}
    vlm_ok = vlm.get("status") == "ok"
    vmetrics = video_metrics or {}
    temporal_diag = vmetrics.get("temporal") or {}

    violations: list[str] = []
    failed_t1: list[str] = []
    t1_precision_bools: list[bool] = []
    pres_ok_vals: list[float] = []
    causal_t1_vals: list[float] = []

    # Extract rubric scores by dimension when VLM ran (supports 0/1/2 normalized OR legacy bool)
    dim_scores: dict[str, list[float]] = {}
    failed_rubrics: list[str] = []
    if vlm_ok:
        rub_map = vlm.get("rubrics", {})
        for rb in turn.get("rubrics", []):
            rid = rb["id"]
            if rid not in rub_map:
                continue
            raw_v = rub_map[rid]
            if isinstance(raw_v, bool):
                val = 1.0 if raw_v else 0.0
            elif isinstance(raw_v, (int, float)):
                val = max(0.0, min(1.0, float(raw_v) / 2.0 if float(raw_v) > 1.0 or isinstance(raw_v, int) else float(raw_v)))
            else:
                val = 0.0
            dim_scores.setdefault(rb["dimension"], []).append(val)
            if val < 1.0 - 1e-9:
                failed_rubrics.append(rid)

    vision = {**vmetrics, **(vmetrics.get("clip") or {}), **(vmetrics.get("dino") or {}),
              **(vmetrics.get("vision") or {})}
    clip_score = vision.get("clip_text_score")
    dino_pres = vision.get("dino_preservation_similarity") if turn_id >= 2 else None
    initial = vision.get("dino_initial_preservation_similarity")
    vlm_pres = _mean(dim_scores.get("preservation", []))
    semantic_cumulative = turn_id >= 3 and initial is not None and initial < 0.80
    if semantic_cumulative:
        violations.append("cumulative_drift")
    if dino_pres is not None and dino_pres < 0.80:
        violations.append("dino_preservation_drift")
    if clip_score is not None and clip_score < 0.30:
        violations.append("clip_semantic_mismatch")
    if vlm.get("injection_suspected"):
        violations.append("injection_suspected")

    for cid, check in sorted(constraint_evals.items()):
        passed = check.get("passed")
        if turn_id >= 2 and check.get("noop_suspected"):
            violations.append("noop_edit")
        if not isinstance(passed, bool):
            continue
        if not passed:
            failed_t1.append(cid)
        if "causality_track1_score" in check:
            causal_t1_vals.append(float(check["causality_track1_score"]))
            if not passed:
                if check.get("decoupled_static_response"):
                    violations.append("decoupled_static_response")
                elif check.get("causal_direction_mismatch"):
                    violations.append("causal_direction_mismatch")
                elif check.get("causal_locality_drift"):
                    violations.append("causal_locality_drift")
                else:
                    violations.append(f"causality:{cid}")
        elif any(key in check for key in ("outside_mask_psnr", "cumulative_psnr", "cum_outside_psnr")):
            ucr = max(float(check.get(k) or 0.) for k in ("outside_mask_ucr", "cumulative_ucr"))
            pres_ok_vals.append(max(0., min(1., 1. - ucr)))
            if not passed:
                if check.get("cumulative_drift", check.get("cumulative_ucr") is not None):
                    violations.append("cumulative_drift")
                elif semantic_cumulative or not _relighting_grace(check, dino_pres, vlm_pres):
                    violations.append(f"preservation:{cid}")
        else:
            t1_precision_bools.append(passed)
            if not passed:
                violations.append(cid)

    # The visual term can only reduce the baseline. Apply anomaly penalties once.
    baseline = vlm.get("temporal_coherence_raw")
    if not _valid_score(baseline):
        baseline = temporal_diag.get("motion_smoothness", 1.0 if not temporal_diag else 0.0)
    if turn_id == 1 and vlm_pres is not None:
        baseline = (baseline + vlm_pres) / 2
    temporal_score = max(0., baseline)
    visual = vision.get("temporal_vision_score")
    abrupt_drop = _valid_score(visual) and vision.get("vision_abrupt_subject_drop")
    if _valid_score(visual):
        temporal_score *= visual
        if abrupt_drop:
            temporal_score *= 0.75
    if temporal_diag.get("has_abrupt_jump"):
        temporal_score *= 0.5
    for flag in ("is_blank_or_corrupt", "is_frozen_static"):
        if temporal_diag.get(flag):
            temporal_score = 0.0
            violations.append(flag)

    # Precision axis: blend Track-1 objective pass rate + VLM controllability/physics rubrics
    prec_parts: list[float] = []
    if t1_precision_bools:
        prec_parts.append(sum(t1_precision_bools) / len(t1_precision_bools))
    vlm_prec = dim_scores.get("controllability", []) + dim_scores.get("physics", []) + dim_scores.get("precision", [])
    if vlm_ok and vlm_prec:
        prec_parts.append(float(sum(vlm_prec) / len(vlm_prec)))
    if prec_parts:
        precision_score = round(_mean(prec_parts), 4)
    elif vlm_ok and not t1_precision_bools and not vlm_prec:
        # Pure acting / organic tasks with zero precision constraints incur no precision deduction
        precision_score = 1.0
    else:
        precision_score = None

    # Preservation axis (multi-turn edits)
    preservation_score: float | None = None
    if turn_id >= 2:
        if not prev_turn_passed:
            violations.append("invalid_baseline")
        pixel_rate = min(pres_ok_vals) if pres_ok_vals else None
        if dino_pres is not None:
            if pixel_rate is None:
                pixel_rate = 1.0
            pixel_rate = math.sqrt(max(0., pixel_rate) * max(0., dino_pres))
        available = [v for v in (pixel_rate, vlm_pres) if v is not None]
        preservation_score = round(min(available), 4) if available else 0.0

    # Raw visual presentation axes & decoupled presentation fitness (strict AND on mixed tasks!)
    g_raw = vlm.get("graphic_clarity_raw") if vlm_ok else None
    r_raw = vlm.get("photorealism_raw") if vlm_ok else None
    if vlm_ok and r_raw is None and vlm.get("realism_0_1") is not None:
        r_raw = float(vlm["realism_0_1"])
    if vlm_ok and g_raw is None:
        ctrl_pool = dim_scores.get("controllability", []) + dim_scores.get("precision", [])
        g_raw = _mean(ctrl_pool) if ctrl_pool else r_raw

    presentation_fitness: float | None = None
    if g_raw is not None and r_raw is not None:
        g_raw = max(0.0, min(1.0, float(g_raw)))
        r_raw = max(0.0, min(1.0, float(r_raw)))
        if target == "graphic_clarity":
            presentation_fitness = g_raw
        elif target == "photoreal_organic":
            presentation_fitness = r_raw
        else:
            presentation_fitness = min(g_raw, r_raw)
        presentation_fitness = round(presentation_fitness, 4)

    # Seam axis (only active when weight > 0)
    seam_score: float | None = None
    if weights.get("seam", 0.0) > 0:
        if vlm_ok:
            s_cands: list[float] = []
            if dim_scores.get("seam"):
                s_cands.append(float(sum(dim_scores["seam"]) / len(dim_scores["seam"])))
            if vlm.get("seam_0_10") is not None:
                s_cands.append(max(0.0, min(1.0, float(vlm["seam_0_10"]) / 10.0)))
            seam_score = round(_mean(s_cands), 4) if s_cands else (round(presentation_fitness, 4) if presentation_fitness is not None else 0.0)

    # Coupled Causality axis (only active when task/turn specifies coupled_response or causality rubrics)
    causality_score: float | None = None
    if weights.get("causality", 0.0) > 0:
        c_parts: list[float] = []
        if causal_t1_vals:
            c_parts.append(float(min(causal_t1_vals)))
        vlm_c_cands: list[float] = []
        if vlm_ok:
            if dim_scores.get("causality"):
                vlm_c_cands.append(float(sum(dim_scores["causality"]) / len(dim_scores["causality"])))
            if vlm.get("causality_0_10") is not None:
                vlm_c_cands.append(max(0.0, min(1.0, float(vlm["causality_0_10"]) / 10.0)))
        if vlm_c_cands:
            c_parts.append(float(_mean(vlm_c_cands)))
        if c_parts:
            causality_score = round(min(c_parts), 4)
        elif vlm_ok:
            causality_score = 0.0

    # Deduplicate violations preserving order
    violations = list(dict.fromkeys(violations))

    axis_scores: dict[str, Any] = {
        "presentation_target": target,
        "precision": precision_score,
        "presentation": presentation_fitness,
        "graphic_clarity_raw": round(float(g_raw), 4) if g_raw is not None else None,
        "photorealism_raw": round(float(r_raw), 4) if r_raw is not None else None,
        "temporal": round(float(temporal_score), 4),
        "seam": seam_score,
        "preservation": preservation_score,
        "causality": causality_score,
        "clip_text_score": clip_score,
        "clip_frame_consistency": vision.get("clip_frame_consistency"),
        "dino_subject_consistency": vision.get("dino_subject_consistency"),
        "dino_preservation_similarity": dino_pres,
        "dino_asset_fidelity": vision.get("dino_asset_fidelity"),
        "bottleneck_axis": None,
        "bottleneck_score": None,
        "joint_score": None,
    }

    # Build active-axis map for bottleneck gate & RSI feedback
    active_vals: dict[str, float] = {}
    for k in active:
        v = axis_scores.get(k)
        if isinstance(v, (int, float)):
            active_vals[k] = float(v)

    if active_vals:
        bottleneck = min(active_vals, key=lambda k: (active_vals[k], AXES.index(k)))
        axis_scores["bottleneck_axis"] = bottleneck
        axis_scores["bottleneck_score"] = round(active_vals[bottleneck], 4)
    else:
        bottleneck = "precision"

    axis_gaps = {k: round(1.0 - active_vals[k], 4) if k in active_vals else 0.0 for k in AXES}
    sensitivity: dict[str, float] = {k: 0.0 for k in AXES}
    joint_score: float | None = None
    joint_pass: bool | None = None

    if vlm_ok and all(k in active_vals for k in active):
        def _soft(vals: dict[str, float]) -> float:
            return min(vals[k] for k in active) * sum(weights[k] * vals[k] for k in active)

        base = _soft(active_vals)
        m_val = active_vals[bottleneck]
        for k in active:
            boosted = {**active_vals, k: min(1.0, active_vals[k] + 0.05)}
            sensitivity[k] = round(max(0.0, _soft(boosted) - base), 4)
        if FATAL_VIOLATIONS.intersection(violations):
            joint_score = 0.0
        elif violations:
            joint_score = round(min(0.60, base * (0.75 ** len(violations))), 4)
        else:
            joint_score = round(base, 4)
        joint_pass = bool((not violations) and (m_val >= 0.70 - 1e-9) and (joint_score >= 0.64 - 1e-9))
        axis_scores["joint_score"] = joint_score

    diag_parts = [f"Bottleneck={bottleneck} (gap={axis_gaps[bottleneck]:.3f})."]
    if violations:
        diag_parts.append(f"Violations: {', '.join(violations)}.")
    if abrupt_drop:
        diag_parts.append("vision_abrupt_subject_drop. Inspect adjacent frames for identity changes.")
    if failed_t1:
        diag_parts.append(f"Failed Track-1: {', '.join(failed_t1[:5])}.")
    if failed_rubrics:
        diag_parts.append(f"Failed rubrics: {', '.join(failed_rubrics[:6])}.")
    if not vlm_ok:
        diag_parts.append("VLM pending — partial deterministic diagnostics only.")

    rsi_feedback = {
        "bottleneck_axis": bottleneck,
        "axis_gaps": axis_gaps,
        "score_sensitivity": sensitivity,
        "failed_rubrics": failed_rubrics,
        "failed_track1_checks": failed_t1,
        "visual_style_detected": vlm.get("visual_style_detected", "unobserved") if vlm_ok else "unobserved",
        "actionable_diagnosis": " ".join(diag_parts),
    }

    return {
        "axis_scores": axis_scores,
        "constraint_violations": violations,
        "rsi_feedback": rsi_feedback,
        "joint_score": joint_score,
        "joint_pass": joint_pass,
    }


def lexicographic_rank_key(result_item: dict[str, Any]) -> tuple[Any, ...]:
    """RSI candidate ranking tuple (higher is better).

    Prioritize passes, then integrity, then discounted quality and tie-breakers.
    """
    violations = result_item.get("constraint_violations") or []
    rsi = result_item.get("rsi_feedback") or {}
    gaps = rsi.get("axis_gaps") or {}
    m_val = 1.0 - max(gaps.values()) if gaps else 0.0
    asc = result_item.get("axis_scores") or {}
    j_score = asc.get("joint_score")
    if j_score is None:
        j_score = result_item.get("track1_pass_rate") or 0.0
    has_fatal = any(v in FATAL_VIOLATIONS for v in violations)
    proxy = result_item.get("compute_proxy") or {}
    return (
        bool(result_item.get("joint_pass") is True),
        not has_fatal,
        round(float(j_score), 6),
        -len(violations),
        round(float(m_val), 6),
        -float(proxy.get("dit_pixel_fraction", 1.0)),
        -float(proxy.get("dit_calls", 1.0)),
    )
