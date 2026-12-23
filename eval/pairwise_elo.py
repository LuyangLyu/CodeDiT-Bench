"""Position-swapped blind Pairwise Arena + order-invariant Bradley-Terry MLE Elo ranking.

Supports 3 decoupled comparison axes:
  - ctrl:    Fine-grained controllability, OCR/logic, physics & multi-turn preservation
  - real:    Photorealistic texture, lighting, dynamics (inspected via 1:1 ROI crops)
  - overall: End-to-end fitness & cross-layer coherence for the task

Usage:
  python -m eval.pairwise_elo --tasks tasks/v1 --systems PureDiT=sub_d Hybrid=sub_h --out reports/arena
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import itertools
import json
import math
import os
import re
import urllib.request
from pathlib import Path
from typing import Any

import numpy as np

from . import roi_crops, video_io
from .vlm_judge import _load_local_dotenv

AXES = ("ctrl", "real", "overall")


def resolve_swapped_vote(vote_ab: str, vote_ba: str) -> tuple[str, bool]:
    """Eliminate position bias from forward (A, B) and swapped (B, A) blind judgements.

    Returns (winner, position_consistent) where winner in {'a', 'b', 'tie'}.
    - ('A', 'B') -> 'a' (system A preferred in both positions)
    - ('B', 'A') -> 'b' (system B preferred in both positions)
    - ('Tie', 'Tie') -> ('tie', True)
    - contradictory / partial tie -> ('tie', False)
    """
    a = str(vote_ab).strip()
    b = str(vote_ba).strip()
    if a == "A" and b == "B":
        return ("a", True)
    if a == "B" and b == "A":
        return ("b", True)
    if a == "Tie" and b == "Tie":
        return ("tie", True)
    return ("tie", False)


def _fit_bt_theta(systems: list[str], matches: list[dict[str, Any]], n_iter: int = 200, eps: float = 1e-4) -> dict[str, float]:
    """Minorization-Maximization MLE for Bradley-Terry strengths with tiny virtual-draw smoothing."""
    idx = {s: i for i, s in enumerate(systems)}
    n = len(systems)
    if n == 0:
        return {}
    wins = np.zeros((n, n), dtype=np.float64)
    comps = np.zeros((n, n), dtype=np.float64)

    for m in matches:
        ia, ib = idx.get(m["system_a"]), idx.get(m["system_b"])
        if ia is None or ib is None or ia == ib:
            continue
        w = m["winner"]
        comps[ia, ib] += 1.0
        comps[ib, ia] += 1.0
        if w == "a":
            wins[ia, ib] += 1.0
        elif w == "b":
            wins[ib, ia] += 1.0
        else:
            wins[ia, ib] += 0.5
            wins[ib, ia] += 0.5

    # Tiny symmetric virtual-draw prior prevents divergence when a system is 100%-undefeated
    for i in range(n):
        for j in range(i + 1, n):
            if comps[i, j] > 0:
                wins[i, j] += eps
                wins[j, i] += eps
                comps[i, j] += 2 * eps
                comps[j, i] += 2 * eps

    theta = np.ones(n, dtype=np.float64)
    for _ in range(n_iter):
        next_theta = theta.copy()
        for i in range(n):
            wi = float(wins[i].sum())
            denom = 0.0
            for j in range(n):
                if i != j and comps[i, j] > 0:
                    denom += comps[i, j] / (theta[i] + theta[j])
            if denom > 0 and wi > 0:
                next_theta[i] = wi / denom
        # Normalize geometric mean to 1.0 across active systems
        active = comps.sum(axis=1) > 0
        if active.any():
            gm = math.exp(float(np.mean(np.log(np.maximum(next_theta[active], 1e-12)))))
            next_theta /= gm
        theta = next_theta
    return {s: float(theta[i]) for i, s in enumerate(systems)}


def fit_bradley_terry_elo(
    matches: list[dict[str, Any]],
    systems: list[str] | None = None,
    anchor: float = 1000.0,
    scale: float = 400.0,
    n_bootstrap: int = 1000,
    seed: int = 42,
) -> dict[str, Any]:
    """Compute order-invariant Bradley-Terry Elo scores, 95% bootstrap CIs, and win matrix."""
    if systems is None:
        systems = sorted({m["system_a"] for m in matches} | {m["system_b"] for m in matches})
    if not systems:
        return {"rankings": [], "pairwise_win_rates": {}, "n_matches": 0}

    theta = _fit_bt_theta(systems, matches)
    elos = {s: anchor + scale * math.log10(max(theta[s], 1e-12)) for s in systems}

    boot_elos: dict[str, list[float]] = {s: [] for s in systems}
    if matches and n_bootstrap > 0:
        rng = np.random.default_rng(seed)
        m_arr = len(matches)
        for _ in range(n_bootstrap):
            sample_idx = rng.integers(0, m_arr, size=m_arr)
            sample = [matches[int(i)] for i in sample_idx]
            th_b = _fit_bt_theta(systems, sample)
            for s in systems:
                boot_elos[s].append(anchor + scale * math.log10(max(th_b[s], 1e-12)))

    stats: dict[str, dict[str, int]] = {s: {"wins": 0, "ties": 0, "losses": 0, "matches": 0} for s in systems}
    pair_counts: dict[str, dict[str, list[float]]] = {s: {} for s in systems}
    for m in matches:
        sa, sb, w = m["system_a"], m["system_b"], m["winner"]
        stats[sa]["matches"] += 1
        stats[sb]["matches"] += 1
        pair_counts[sa].setdefault(sb, [0.0, 0.0])
        pair_counts[sb].setdefault(sa, [0.0, 0.0])
        pair_counts[sa][sb][1] += 1.0
        pair_counts[sb][sa][1] += 1.0
        if w == "a":
            stats[sa]["wins"] += 1
            stats[sb]["losses"] += 1
            pair_counts[sa][sb][0] += 1.0
        elif w == "b":
            stats[sb]["wins"] += 1
            stats[sa]["losses"] += 1
            pair_counts[sb][sa][0] += 1.0
        else:
            stats[sa]["ties"] += 1
            stats[sb]["ties"] += 1
            pair_counts[sa][sb][0] += 0.5
            pair_counts[sb][sa][0] += 0.5

    rankings = []
    for s in systems:
        st = stats[s]
        bvals = boot_elos[s]
        ci_low = float(np.percentile(bvals, 2.5)) if bvals else elos[s]
        ci_high = float(np.percentile(bvals, 97.5)) if bvals else elos[s]
        wr = (st["wins"] + 0.5 * st["ties"]) / max(1, st["matches"])
        rankings.append({
            "system": s,
            "elo": round(elos[s], 1),
            "ci_low": round(ci_low, 1),
            "ci_high": round(ci_high, 1),
            "matches": st["matches"],
            "wins": st["wins"],
            "ties": st["ties"],
            "losses": st["losses"],
            "win_rate": round(wr, 4),
        })
    rankings.sort(key=lambda r: (-r["elo"], -r["win_rate"], r["system"]))

    win_matrix: dict[str, dict[str, float | None]] = {sa: {} for sa in systems}
    for sa in systems:
        for sb in systems:
            if sa == sb:
                win_matrix[sa][sb] = None
            elif sb in pair_counts[sa]:
                pts, tot = pair_counts[sa][sb]
                win_matrix[sa][sb] = round(pts / max(1.0, tot), 4)
            else:
                win_matrix[sa][sb] = None

    return {"rankings": rankings, "pairwise_win_rates": win_matrix, "n_matches": len(matches)}


def build_pairwise_prompt(
    task: dict[str, Any],
    turn: dict[str, Any],
    evidence_left: list[str] | None = None,
    evidence_right: list[str] | None = None,
) -> str:
    rubric_lines = "\n".join(f"- [{r['id']}] ({r['dimension']}): {r['question']}" for r in turn.get("rubrics", []))
    ev_block = ""
    if evidence_left or evidence_right:
        ev_block = (
            "\nObjective Track-1 Measurements (verified by deterministic scripts):\n"
            f"- Video A: {', '.join(evidence_left or ['N/A'])}\n"
            f"- Video B: {', '.join(evidence_right or ['N/A'])}\n"
        )
    return (
        f"You are a blind side-by-side video judge for task {task['task_id']} (Turn {turn['turn_id']}).\n"
        f"Generation instruction: {turn['instruction']}\n"
        f"{ev_block}\n"
        "Inspect the attached side-by-side comparison plate carefully (top: aligned keyframes; bottom: 1:1 native ROI crops).\n"
        "Check Track-1 accuracy alongside motion. When native videos are attached, inspect both for "
        "floating/static overlays decoupled from moving backgrounds, flicker, shimmer, micro-jitter, "
        "lighting continuity, and subject identity drift. Do not infer unseen motion from stills.\n"
        "Decide independently on THREE axes ('A', 'B', or 'Tie'):\n"
        "1. `ctrl_winner`: Which video better obeys exact text/digits/timelines, physics, geometry, and unmasked preservation?\n"
        "2. `real_winner`: Focusing on the 1:1 ROI crops of organic/photoreal areas (fire, steam, fluids, lighting, skin, surfaces), which looks more photorealistic and physically coherent?\n"
        "3. `overall_winner`: Balancing task accuracy, visual realism, and seamless integration (no sticker effect), which video is better overall?\n"
        "Respond ONLY with valid JSON:\n"
        '{"ctrl_winner": "A|B|Tie", "real_winner": "A|B|Tie", "overall_winner": "A|B|Tie", "reason": "1-2 sentences"}\n\n'
        f"Reference Rubrics:\n{rubric_lines}\n"
    )


def _strip_json_fences(raw_txt: str) -> dict[str, Any]:
    txt = str(raw_txt).strip()
    if txt.startswith("```"):
        txt = txt.split("\n", 1)[-1].rsplit("```", 1)[0].strip()
    for m in re.finditer(r"\{", txt):
        try:
            obj, _ = json.JSONDecoder().raw_decode(txt[m.start() :])
            if isinstance(obj, dict) and (
                "ctrl_winner" in obj or "real_winner" in obj or "overall_winner" in obj
            ):
                return obj
        except ValueError:
            continue
    return json.loads(txt)


MAX_INLINE_VIDEO_BYTES = 18 * 1024 * 1024


def _can_send_video(send_video, video_left, video_right):
    return bool(
        send_video
        and video_left is not None
        and video_right is not None
        and video_left.exists()
        and video_right.exists()
        and video_left.stat().st_size <= MAX_INLINE_VIDEO_BYTES
        and video_right.stat().st_size <= MAX_INLINE_VIDEO_BYTES
    )


def build_pairwise_payload_parts(
    plate_path: Path,
    prompt: str,
    backend: str,
    video_left: Path | None = None,
    video_right: Path | None = None,
    send_video: bool = False,
) -> list[dict[str, Any]]:
    """Build multimodal request parts (1:1 ROI comparison plate + optional dual native MP4s)."""
    img_b64 = base64.b64encode(plate_path.read_bytes()).decode("ascii")
    has_dual_video = _can_send_video(send_video, video_left, video_right)
    full_prompt = prompt
    if has_dual_video:
        full_prompt += (
            "\nAttached media order: (1) Native Video A MP4 (motion/flicker/audio check), "
            "(2) Native Video B MP4, and (3) Side-by-side 1:1 ROI Zoom Comparison Plate PNG.\n"
        )

    if backend == "gemini":
        parts: list[dict[str, Any]] = [{"text": full_prompt}]
        if has_dual_video and video_left is not None and video_right is not None:
            parts.append({"inline_data": {"mime_type": "video/mp4", "data": base64.b64encode(video_left.read_bytes()).decode("ascii")}})
            parts.append({"inline_data": {"mime_type": "video/mp4", "data": base64.b64encode(video_right.read_bytes()).decode("ascii")}})
        parts.append({"inline_data": {"mime_type": "image/png", "data": img_b64}})
        return parts

    if backend == "openai_compat":
        content: list[dict[str, Any]] = [
            {"type": "text", "text": full_prompt},
            {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{img_b64}"}},
        ]
        if has_dual_video and video_left is not None and video_right is not None:
            va_b64 = base64.b64encode(video_left.read_bytes()).decode("ascii")
            vb_b64 = base64.b64encode(video_right.read_bytes()).decode("ascii")
            content.append({"type": "video_url", "video_url": {"url": f"data:video/mp4;base64,{va_b64}"}})
            content.append({"type": "video_url", "video_url": {"url": f"data:video/mp4;base64,{vb_b64}"}})
        return content

    raise ValueError(f"Unsupported backend for VLM call: {backend}")


def _pairwise_cache_path(
    cache_dir: Path,
    backend: str,
    model: str,
    prompt: str,
    plate_path: Path,
    video_left: Path | None = None,
    video_right: Path | None = None,
    send_video: bool = False,
) -> Path:
    sig: dict[str, Any] = {
        "v": "pairwise_v1.1",
        "backend": backend,
        "model": model,
        "prompt": prompt,
        "plate_sha256": hashlib.sha256(plate_path.read_bytes()).hexdigest(),
        "send_video": bool(send_video),
    }
    if send_video and video_left is not None and video_right is not None:
        if video_left.exists() and video_right.exists():
            sig["video_left_sha256"] = hashlib.sha256(video_left.read_bytes()).hexdigest()
            sig["video_right_sha256"] = hashlib.sha256(video_right.read_bytes()).hexdigest()
    digest = hashlib.sha256(json.dumps(sig, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()
    return cache_dir / f"{digest}.json"


def _call_judge(
    plate_path: Path,
    prompt: str,
    backend: str,
    video_left: Path | None = None,
    video_right: Path | None = None,
    send_video: bool = False,
    model_override: str | None = None,
    cache_dir: Path | None = None,
) -> dict[str, Any]:
    _load_local_dotenv()
    default_models = {
        "gemini": "gemini-4-carbon",
        "openai_compat": "gpt-6.3-astra",
    }
    if backend not in default_models:
        raise ValueError(f"Unsupported backend for VLM call: {backend}")
    model = model_override or os.environ.get("VLM_MODEL", default_models[backend])

    cdir = Path(cache_dir or os.environ.get("PAIRWISE_CACHE_DIR", "cache/pairwise_elo"))
    cpath = _pairwise_cache_path(
        cdir,
        backend,
        model,
        prompt,
        plate_path,
        video_left=video_left,
        video_right=video_right,
        send_video=send_video,
    )
    if cpath.exists():
        return json.loads(cpath.read_text(encoding="utf-8"))

    if backend == "gemini":
        key = os.environ.get("GEMINI_API_KEY", "")
        if not key:
            raise RuntimeError("GEMINI_API_KEY is not set")
        parts = build_pairwise_payload_parts(
            plate_path, prompt, backend, video_left=video_left, video_right=video_right, send_video=send_video
        )
        payload = {"contents": [{"parts": parts}], "generationConfig": {"temperature": 0.0}}
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={key}"
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json", "User-Agent": "CodeDiT-Bench/3.1"},
        )
        with urllib.request.urlopen(req, timeout=180) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        parsed = _strip_json_fences(data["candidates"][0]["content"]["parts"][0]["text"])
    else:
        base = os.environ.get("VLM_API_BASE", "").rstrip("/")
        key = os.environ.get("VLM_API_KEY", "")
        if not base or not key:
            raise RuntimeError("VLM_API_BASE and VLM_API_KEY must be set")
        content = build_pairwise_payload_parts(
            plate_path, prompt, backend, video_left=video_left, video_right=video_right, send_video=send_video
        )
        payload = {"model": model, "temperature": 0.0, "messages": [{"role": "user", "content": content}]}
        req = urllib.request.Request(
            f"{base}/chat/completions",
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {key}",
                "User-Agent": "CodeDiT-Bench/3.1",
            },
        )
        with urllib.request.urlopen(req, timeout=180) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        parsed = _strip_json_fences(data["choices"][0]["message"]["content"])

    cdir.mkdir(parents=True, exist_ok=True)
    cpath.write_text(json.dumps(parsed, indent=2, ensure_ascii=False), encoding="utf-8")
    return parsed


def _load_submissions_map(sub_dir: Path) -> dict[tuple[str, int], dict[str, Any]]:
    out: dict[tuple[str, int], dict[str, Any]] = {}
    for jf in sorted(sub_dir.glob("*.json")):
        rec = json.loads(jf.read_text(encoding="utf-8"))
        vp = Path(rec["video_path"])
        if not vp.is_absolute():
            vp = sub_dir / vp
        rec["_abs_video"] = vp
        out[(rec["task_id"], int(rec["turn_id"]))] = rec
    return out


def _evidence_summary(eval_entry: dict[str, Any] | None) -> list[str]:
    if not eval_entry:
        return []
    out: list[str] = []
    if eval_entry.get("track1_pass_rate") is not None:
        out.append(f"Track1={eval_entry['track1_pass_rate']:.0%}")
    for cid, cv in sorted(eval_entry.get("constraints", {}).items()):
        if "mean_cer" in cv:
            out.append(f"{cid}:OCR_CER={cv['mean_cer']},hit={cv.get('target_hit_rate', 0):.0%}")
        elif "outside_mask_psnr" in cv:
            out.append(f"{cid}:PSNR={cv['outside_mask_psnr']}dB,UCR={cv['outside_mask_ucr']}")
        elif "gt_shape_rmse_norm" in cv:
            out.append(f"{cid}:RMSE={cv['gt_shape_rmse_norm']}")
        elif "rel_err" in cv:
            out.append(f"{cid}:phys_err={cv['rel_err']}")
    return out


def run_pairwise_arena(
    tasks_dir: str | Path,
    systems: dict[str, Path],
    out_dir: str | Path,
    backend: str = "none",
    report_dirs: dict[str, Path] | None = None,
    import_votes_path: Path | None = None,
    roi_overrides: dict[str, dict[str, list[float]]] | None = None,
    send_video: bool | None = None,
    model_override: str | None = None,
    cache_dir: Path | None = None,
) -> dict[str, Any]:
    tasks_dir, out_dir = Path(tasks_dir), Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    plates_dir = out_dir / "plates"
    plates_dir.mkdir(exist_ok=True)

    tasks = {
        json.loads(p.read_text(encoding="utf-8"))["task_id"]: json.loads(p.read_text(encoding="utf-8"))
        for p in sorted(tasks_dir.glob("R*.json"))
    }
    subs = {sid: _load_submissions_map(sdir) for sid, sdir in systems.items()}

    eval_maps: dict[str, dict[tuple[str, int], dict[str, Any]]] = {}
    if report_dirs:
        for sid, rdir in report_dirs.items():
            rf = rdir / "results.json" if rdir.is_dir() else rdir
            if rf.exists():
                rep = json.loads(rf.read_text(encoding="utf-8"))
                eval_maps[sid] = {(x["task_id"], int(x["turn_id"])): x for x in rep.get("results", [])}

    imported_votes: dict[str, dict[str, Any]] = {}
    if import_votes_path and import_votes_path.exists():
        raw_imp = json.loads(import_votes_path.read_text(encoding="utf-8"))
        if isinstance(raw_imp, dict) and "matches" in raw_imp:
            for item in raw_imp["matches"]:
                imported_votes[item["pair_key"]] = item
        elif isinstance(raw_imp, dict):
            imported_votes = raw_imp

    sys_names = list(systems.keys())
    use_video = (os.environ.get("VLM_SEND_VIDEO") == "1") if send_video is None else bool(send_video)
    pair_specs: list[dict[str, Any]] = []
    matches_by_axis: dict[str, list[dict[str, Any]]] = {ax: [] for ax in AXES}
    video_cache: dict[tuple[str, str, int], np.ndarray] = {}

    def _get_frames(sid: str, tid: str, turn_id: int) -> np.ndarray:
        ck = (sid, tid, turn_id)
        if ck not in video_cache:
            video_cache[ck], _ = video_io.load_video(subs[sid][(tid, turn_id)]["_abs_video"])
        return video_cache[ck]

    for sa, sb in itertools.combinations(sys_names, 2):
        common_keys = sorted(set(subs[sa].keys()) & set(subs[sb].keys()))
        for tid, turn_id in common_keys:
            if tid not in tasks:
                continue
            task = tasks[tid]
            turn = next(tr for tr in task["turns"] if tr["turn_id"] == turn_id)
            fa = _get_frames(sa, tid, turn_id)
            fb = _get_frames(sb, tid, turn_id)

            eva = _evidence_summary(eval_maps.get(sa, {}).get((tid, turn_id)))
            evb = _evidence_summary(eval_maps.get(sb, {}).get((tid, turn_id)))
            roi_box = (roi_overrides or {}).get(f"{tid}_t{turn_id}") or (roi_overrides or {}).get(tid)

            pair_key = f"{tid}_t{turn_id}__{sa}__vs__{sb}"
            plate_ab = plates_dir / f"{pair_key}__AB.png"
            plate_ba = plates_dir / f"{pair_key}__BA.png"

            ev_lines_ab = (
                [f"Track-1 A: {' | '.join(eva) or 'N/A'}", f"Track-1 B: {' | '.join(evb) or 'N/A'}"]
                if (eva or evb)
                else None
            )
            ev_lines_ba = (
                [f"Track-1 A: {' | '.join(evb) or 'N/A'}", f"Track-1 B: {' | '.join(eva) or 'N/A'}"]
                if (eva or evb)
                else None
            )

            roi_crops.save_pairwise_plate(
                fa,
                fb,
                plate_ab,
                label_a="Candidate A (Blind)",
                label_b="Candidate B (Blind)",
                roi_boxes=roi_box,
                title=f"{tid} Turn {turn_id} ({task['subtask']}) — Blind Pairwise AB",
                evidence_lines=ev_lines_ab,
            )
            roi_crops.save_pairwise_plate(
                fb,
                fa,
                plate_ba,
                label_a="Candidate A (Blind)",
                label_b="Candidate B (Blind)",
                roi_boxes=roi_box,
                title=f"{tid} Turn {turn_id} ({task['subtask']}) — Blind Pairwise BA (Swapped)",
                evidence_lines=ev_lines_ba,
            )

            prompt_ab = build_pairwise_prompt(task, turn, eva, evb)
            prompt_ba = build_pairwise_prompt(task, turn, evb, eva)

            entry: dict[str, Any] = {
                "pair_key": pair_key,
                "task_id": tid,
                "turn_id": turn_id,
                "regime": task["regime"],
                "subtask": task["subtask"],
                "system_a": sa,
                "system_b": sb,
                "plate_ab": str(plate_ab),
                "plate_ba": str(plate_ba),
                "evidence_a": eva,
                "evidence_b": evb,
                "status": "pending_judgement",
            }

            va_path = Path(subs[sa][(tid, turn_id)]["_abs_video"])
            vb_path = Path(subs[sb][(tid, turn_id)]["_abs_video"])
            entry["send_video_requested"] = use_video
            entry["media_mode"] = "static_plate"
            if backend in ("gemini", "openai_compat"):
                if _can_send_video(use_video, va_path, vb_path):
                    entry["media_mode"] = "native_dual_video"
                j_ab = _call_judge(
                    plate_ab,
                    prompt_ab,
                    backend,
                    video_left=va_path,
                    video_right=vb_path,
                    send_video=use_video,
                    model_override=model_override,
                    cache_dir=cache_dir,
                )
                j_ba = _call_judge(
                    plate_ba,
                    prompt_ba,
                    backend,
                    video_left=vb_path,
                    video_right=va_path,
                    send_video=use_video,
                    model_override=model_override,
                    cache_dir=cache_dir,
                )
                entry["vote_ab"] = j_ab
                entry["vote_ba"] = j_ba
                entry["status"] = "ok"
                resolved: dict[str, Any] = {}
                for ax in AXES:
                    w_res, consistent = resolve_swapped_vote(j_ab.get(f"{ax}_winner", "Tie"), j_ba.get(f"{ax}_winner", "Tie"))
                    resolved[ax] = {"winner": w_res, "position_consistent": consistent}
                    matches_by_axis[ax].append({
                        "system_a": sa,
                        "system_b": sb,
                        "winner": w_res,
                        "regime": task["regime"],
                        "task_id": tid,
                        "turn_id": turn_id,
                    })
                entry["resolved"] = resolved
            elif backend == "file_import" and pair_key in imported_votes:
                imp = imported_votes[pair_key]
                entry["status"] = "ok"
                resolved = {}
                for ax in AXES:
                    if "vote_ab" in imp and "vote_ba" in imp:
                        w_res, consistent = resolve_swapped_vote(
                            imp["vote_ab"].get(f"{ax}_winner", "Tie"),
                            imp["vote_ba"].get(f"{ax}_winner", "Tie"),
                        )
                    else:
                        raw_w = str(imp.get(f"{ax}_winner", "Tie")).strip()
                        w_res = "a" if raw_w in ("a", "A", sa) else ("b" if raw_w in ("b", "B", sb) else "tie")
                        consistent = True
                    resolved[ax] = {"winner": w_res, "position_consistent": consistent}
                    matches_by_axis[ax].append({
                        "system_a": sa,
                        "system_b": sb,
                        "winner": w_res,
                        "regime": task["regime"],
                        "task_id": tid,
                        "turn_id": turn_id,
                    })
                entry["resolved"] = resolved

            pair_specs.append(entry)

    elo_summary: dict[str, Any] = {}
    for ax in AXES:
        m_all = matches_by_axis[ax]
        elo_summary[ax] = {
            "overall": fit_bradley_terry_elo(m_all, systems=sys_names) if m_all else {"rankings": [], "n_matches": 0},
            "by_regime": {},
        }
        for reg in sorted({m["regime"] for m in m_all}):
            sub_m = [m for m in m_all if m["regime"] == reg]
            elo_summary[ax]["by_regime"][reg] = fit_bradley_terry_elo(sub_m, systems=sys_names)

    # Report native coverage for the whole run only if every pair used both clips.
    native_count = sum(p["media_mode"] == "native_dual_video" for p in pair_specs)
    media_mode = "native_dual_video" if pair_specs and native_count == len(pair_specs) else "static_plate"
    out_payload = {
        "send_video_requested": use_video,
        "media_mode": media_mode,
        "schema_version": "1.0",
        "backend": backend,
        "systems": sys_names,
        "n_pairs": len(pair_specs),
        "elo_summary": elo_summary,
        "pairs": pair_specs,
    }
    (out_dir / "arena_results.json").write_text(json.dumps(out_payload, indent=2, ensure_ascii=False), encoding="utf-8")

    md_lines = [
        "# CodeDiT-Bench Pairwise Arena & Bradley-Terry Elo Summary",
        "",
        f"- Media mode: `{media_mode}` ({native_count}/{len(pair_specs)} native pairs, requested={use_video})",
        f"- Systems: `{', '.join(sys_names)}` | Pairs prepared: **{len(pair_specs)}** | Backend: `{backend}`",
        "",
    ]
    for ax, title_ax in [("ctrl", "Controllability (`Ctrl-Elo`)"), ("real", "Visual Realism (`Real-Elo`)"), ("overall", "Overall (`Overall-Elo`)")]:
        ranks = elo_summary[ax]["overall"].get("rankings", [])
        md_lines.append(f"## {title_ax}")
        md_lines.append("")
        if ranks:
            md_lines.extend(["| System | BT-Elo | 95% CI | W-T-L | Win Rate |", "|---|---:|---:|---:|---:|"])
            for r in ranks:
                md_lines.append(
                    f"| `{r['system']}` | **{r['elo']:.1f}** | [{r['ci_low']:.1f}, {r['ci_high']:.1f}] | "
                    f"{r['wins']}-{r['ties']}-{r['losses']} | {r['win_rate']:.1%} |"
                )
        else:
            md_lines.append("*Pending votes (run with `--backend openai_compat`, `gemini`, or `file_import`).*")
        md_lines.append("")

    (out_dir / "arena_summary.md").write_text("\n".join(md_lines), encoding="utf-8")
    return out_payload


def _parse_kv(items: list[str]) -> dict[str, Path]:
    out: dict[str, Path] = {}
    for it in items:
        if "=" not in it:
            raise ValueError(f"Expected NAME=PATH, got '{it}'")
        k, v = it.split("=", 1)
        out[k.strip()] = Path(v.strip())
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description="CodeDiT-Bench Position-Swapped Blind Pairwise Arena & BT-Elo")
    ap.add_argument("--tasks", type=Path, default=Path("tasks/v1"))
    ap.add_argument("--systems", nargs="+", required=True, help="Pairs of SYS_ID=SUBMISSIONS_DIR")
    ap.add_argument("--reports", nargs="*", default=[], help="Optional SYS_ID=REPORT_DIR for Track-1 evidence")
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--backend", default="none", choices=["none", "openai_compat", "gemini", "file_import"])
    ap.add_argument("--model", default=None, help="Judge model override (default: gpt-6.3-astra / gemini-4-carbon)")
    ap.add_argument("--import-votes", type=Path, default=None)
    ap.add_argument("--send-video", action="store_true", help="Attach both native MP4 clips alongside the 1:1 ROI plate")
    args = ap.parse_args()

    sys_map = _parse_kv(args.systems)
    rep_map = _parse_kv(args.reports) if args.reports else None
    res = run_pairwise_arena(
        args.tasks,
        sys_map,
        args.out,
        backend=args.backend,
        report_dirs=rep_map,
        import_votes_path=args.import_votes,
        send_video=True if args.send_video else None,
        model_override=args.model,
    )
    print(f"Prepared/scored {res['n_pairs']} pairs -> {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
