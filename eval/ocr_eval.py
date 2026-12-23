"""Target-conditioned OCR verification (TextVBench / VTR-Bench style).

Supports `rapidocr_onnxruntime` (fast, default when installed) or `easyocr`.
If no OCR backend is installed, reports `status='skipped_no_ocr_backend'` cleanly.
"""
from copy import deepcopy
import importlib.util
import re

import numpy as np

_BACKEND = None
_READER = None


def _norm_text(s):
    txt = re.sub(r"\s+", " ", str(s).strip().lower())
    # OCR engines routinely omit spaces around math/delimiter symbols and between value+unit
    txt = re.sub(r"\s*([=|:+\-*/(),])\s*", r"\1", txt)
    txt = re.sub(r"(\d)\s+([a-z]+)\b", r"\1\2", txt)
    return txt


def _cer(ref, hyp):
    """Character Error Rate via Levenshtein edit distance."""
    a, b = list(ref), list(hyp)
    dp = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        prev, dp[0] = dp[0], i
        for j, cb in enumerate(b, 1):
            cur = dp[j]
            dp[j] = prev if ca == cb else 1 + min(prev, dp[j], dp[j - 1])
            prev = cur
    return dp[-1] / max(1, len(a))


def _ocr_sample_indices(n_frames, fps=24.0, n_sample_frames=None):
    if n_frames <= 0:
        return []
    if n_sample_frames is not None:
        k = min(int(n_sample_frames), n_frames)
    else:
        duration = n_frames / max(float(fps), 1e-6)
        k = min(n_frames, max(16, min(24, int(round(duration * 3.0)))))
    return [int(x) for x in np.unique(np.linspace(0, n_frames - 1, k).round().astype(int))]


def _substring_cer(ref, hyp):
    """Free hypothesis prefix (zero first row) and suffix (minimum last row)."""
    if ref in hyp:
        return 0.0
    dp = [0] * (len(hyp) + 1)
    for i, a in enumerate(ref, 1):
        prev, dp[0] = dp[0], i
        for j, b in enumerate(hyp, 1):
            prev, dp[j] = dp[j], min(prev + (a != b), dp[j] + 1, dp[j - 1] + 1)
    return min(dp) / max(1, len(ref))


def has_ocr_backend():
    return (
        importlib.util.find_spec("rapidocr_onnxruntime") is not None
        or importlib.util.find_spec("easyocr") is not None
    )


def _get_reader():
    global _BACKEND, _READER
    if _READER is None:
        if importlib.util.find_spec("rapidocr_onnxruntime") is not None:
            from rapidocr_onnxruntime import RapidOCR  # type: ignore

            _BACKEND = "rapidocr_onnxruntime"
            _READER = RapidOCR()
        elif importlib.util.find_spec("easyocr") is not None:
            import easyocr  # type: ignore

            _BACKEND = "easyocr"
            _READER = easyocr.Reader(["en"], gpu=False, verbose=False)
        else:
            raise ImportError("No OCR backend installed (rapidocr_onnxruntime or easyocr)")
    return _BACKEND, _READER


def _extract_frame_items(backend, reader, img_u8) -> list[tuple[str, float]]:
    if backend == "rapidocr_onnxruntime":
        res, _ = reader(img_u8)
        if not res:
            return []
        boxes = []
        for item in res:
            pts, txt = item[0], str(item[1]).strip()
            conf = float(item[2]) if len(item) > 2 else 1.0
            if conf >= 0.40 and txt:
                ys = [p[1] for p in pts]
                xs = [p[0] for p in pts]
                yc = sum(ys) / len(ys)
                xc = sum(xs) / len(xs)
                bh = max(ys) - min(ys)
                boxes.append((yc, xc, bh, txt, conf))
        boxes.sort(key=lambda b: (b[0], b[1]))
        # Group tokens on the same horizontal line into full reading-order lines
        lines = []
        for yc, xc, bh, txt, conf in boxes:
            if lines and abs(yc - lines[-1]["yc"]) <= max(14.0, 0.7 * max(bh, lines[-1]["bh"])):
                lines[-1]["items"].append((xc, txt, conf))
            else:
                lines.append({"yc": yc, "bh": bh, "items": [(xc, txt, conf)]})
        out = []
        for ln in lines:
            ordered = [(t, c) for _, t, c in sorted(ln["items"], key=lambda kv: kv[0])]
            out.append((" ".join(t for t, _ in ordered), min(c for _, c in ordered)))
            if len(ordered) > 1:
                out.extend(ordered)
        return out
    return [(str(t).strip(), float(conf)) for (_, t, conf) in reader.readtext(img_u8) if conf >= 0.25 and str(t).strip()]


def _extract_frame_texts(backend, reader, img_u8) -> list[str]:
    return [text for text, _ in _extract_frame_items(backend, reader, img_u8)]


def eval_text_targets(frames, target_strings, cer_max=0.05, n_sample_frames=None, fps=24.0,
                      low_conf_threshold=0.85):
    """Check whether each required string appears cleanly in sampled frames."""
    if not has_ocr_backend():
        return {
            "status": "skipped_no_ocr_backend",
            "targets": list(target_strings),
            "passed": None,
        }
    backend, reader = _get_reader()
    idxs = _ocr_sample_indices(len(frames), fps=fps, n_sample_frames=n_sample_frames)
    recognized_per_frame = []
    for fi in idxs:
        img = np.clip(frames[int(fi)] * 255.0 + 0.5, 0, 255).astype(np.uint8)
        items = _extract_frame_items(backend, reader, img)
        if len(items) > 1:
            items.append((" ".join(t for t, _ in items), min(c for _, c in items)))
        recognized_per_frame.extend((fi, t, _norm_text(t), c) for t, c in items)

    per_target = {}
    cers = []
    exact_hits = 0

    def _best_sub_match(sub_target):
        ref = _norm_text(sub_target)
        best = (1.0, "", -1, 0.0)
        for fi, text, normalized, conf in recognized_per_frame:
            error = _substring_cer(ref, normalized)
            if (error, -conf) < (best[0], -best[3]):
                best = (error, text, fi, conf)
        return best

    for target in target_strings:
        best_cer, best_match, best_frame, confidence = _best_sub_match(target)
        if " | " in target and best_cer > cer_max:
            parts = [_best_sub_match(p) for p in target.split("|") if p.strip()]
            if len(parts) >= 2 and max(r[0] for r in parts) < best_cer:
                best_cer = max(r[0] for r in parts)
                best_match = " | ".join(r[1] for r in parts)
                best_frame = parts[0][2]
                confidence = min(r[3] for r in parts if r[0] == best_cer)
        if best_cer <= cer_max:
            exact_hits += 1
        cers.append(best_cer)
        per_target[target] = {
            "best_cer": round(float(best_cer), 4),
            "best_match": best_match,
            "best_frame": best_frame,
            "best_confidence": confidence,
            "low_confidence": confidence < low_conf_threshold,
        }

    mean_cer = float(np.mean(cers)) if cers else 0.0
    return {
        "status": "ok",
        "backend": backend,
        "sample_indices": idxs,
        "n_sampled_frames": len(idxs),
        "mean_cer": round(mean_cer, 4),
        "target_hit_rate": round(exact_hits / max(1, len(target_strings)), 4),
        "per_target": per_target,
        "low_confidence_targets": [t for t, r in per_target.items() if r["low_confidence"]],
        "passed": bool(mean_cer <= cer_max and exact_hits == len(target_strings)),
    }


def eval_text_order(frames, events, cer_max=0.08, n_sample_frames=None, fps=24.0):
    """Verify ordered text milestones (e.g. '00:00', '00:02', ...) appear monotonically in time."""
    if not has_ocr_backend():
        return {
            "status": "skipped_no_ocr_backend",
            "events": list(events),
            "passed": None,
        }
    backend, reader = _get_reader()
    idxs = _ocr_sample_indices(len(frames), fps=fps, n_sample_frames=n_sample_frames)
    recognized_per_frame = []
    for fi in idxs:
        img = np.clip(frames[int(fi)] * 255.0 + 0.5, 0, 255).astype(np.uint8)
        texts = _extract_frame_texts(backend, reader, img)
        recognized_per_frame.append((int(fi), " ".join(texts), texts))

    per_event = {}
    found_frames = []
    for ev in events:
        ev_clean = _norm_text(ev)
        best_cer = 1.0
        best_match = ""
        first_frame = None
        best_frame = -1
        for fi, joined, items in recognized_per_frame:
            best_in_frame = 1.0
            match_in_frame = ""
            for cand in items + [joined]:
                c_norm = _norm_text(cand)
                if not c_norm:
                    continue
                c_val = _substring_cer(ev_clean, c_norm)
                if c_val < best_in_frame:
                    best_in_frame = c_val
                    match_in_frame = cand
            if best_in_frame < best_cer:
                best_cer = best_in_frame
                best_match = match_in_frame
                best_frame = fi
            if first_frame is None and best_in_frame <= cer_max:
                first_frame = fi
        per_event[ev] = {
            "best_cer": round(float(best_cer), 4),
            "best_match": best_match,
            "best_frame": best_frame,
            "first_frame": first_frame,
        }
        if first_frame is not None:
            found_frames.append(first_frame)

    found_rate = len(found_frames) / max(1, len(events))
    if len(found_frames) >= 2:
        mono_pairs = sum(1 for i in range(len(found_frames) - 1) if found_frames[i] <= found_frames[i + 1])
        order_acc = mono_pairs / (len(found_frames) - 1)
    elif len(found_frames) == 1 and len(events) == 1:
        order_acc = 1.0
    else:
        order_acc = 0.0

    passed = bool(found_rate >= 0.8 and order_acc == 1.0)
    return {
        "status": "ok",
        "backend": backend,
        "sample_indices": idxs,
        "n_sampled_frames": len(idxs),
        "found_rate": round(float(found_rate), 4),
        "order_acc": round(float(order_acc), 4),
        "per_event": per_event,
        "passed": passed,
    }


def cross_verify_ocr_with_vlm(ocr_res, target_strings, vlm_res, cer_max=0.05,
                              low_conf_threshold=0.85, contradiction_cer_max=0.45):
    """Use blind transcriptions only for uncertain or largely missed local reads."""
    out = deepcopy(ocr_res)
    if out.get("status") != "ok" or out.get("passed") is not False:
        return out
    raw = (vlm_res or {}).get("observed_transcriptions") or []
    if not isinstance(raw, list):
        return out
    observed = [_norm_text(t) for t in raw if isinstance(t, str) and t.strip()]
    if not observed or not target_strings:
        return out

    def error(target):
        ref = _norm_text(target)
        return min(_substring_cer(ref, text) for text in observed)

    verified = []
    errors = []
    for target in target_strings:
        local = out.setdefault("per_target", {}).setdefault(target, {"best_cer": 1.0})
        cer = local["best_cer"]
        if cer > cer_max and (local.get("best_confidence", 0.0) < low_conf_threshold
                              or cer > contradiction_cer_max):
            vlm_cer = error(target)
            if " | " in target:
                parts = [error(p) for p in target.split("|") if p.strip()]
                if len(parts) >= 2:
                    vlm_cer = min(vlm_cer, max(parts))
            if vlm_cer <= cer_max:
                local.update(local_best_cer=cer, vlm_cross_verified=True,
                             vlm_cer=vlm_cer, best_cer=vlm_cer)
                verified.append(target)
        errors.append(local["best_cer"])
    hits = sum(e <= cer_max for e in errors)
    out.update(local_passed=ocr_res["passed"], local_mean_cer=ocr_res.get("mean_cer"),
               vlm_cross_verified_targets=verified, mean_cer=round(sum(errors) / len(errors), 4),
               target_hit_rate=round(hits / len(errors), 4), passed=hits == len(errors))
    return out
