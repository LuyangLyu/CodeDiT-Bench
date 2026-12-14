"""Target-conditioned OCR verification (TextVBench / VTR-Bench style).

Supports `rapidocr_onnxruntime` (fast, default when installed) or `easyocr`.
If no OCR backend is installed, reports `status='skipped_no_ocr_backend'` cleanly.
"""
import importlib.util
import re

import numpy as np

_BACKEND = None
_READER = None


def _norm_text(s):
    return re.sub(r"\s+", " ", str(s).strip().lower())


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


def _extract_frame_texts(backend, reader, img_u8):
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
                boxes.append((yc, xc, bh, txt))
        boxes.sort(key=lambda b: (b[0], b[1]))
        # Group tokens on the same horizontal line into full reading-order lines
        lines = []
        for yc, xc, bh, txt in boxes:
            if lines and abs(yc - lines[-1]["yc"]) <= max(14.0, 0.7 * max(bh, lines[-1]["bh"])):
                lines[-1]["items"].append((xc, txt))
            else:
                lines.append({"yc": yc, "bh": bh, "items": [(xc, txt)]})
        out = []
        for ln in lines:
            ordered = [t for _, t in sorted(ln["items"], key=lambda kv: kv[0])]
            joined_line = " ".join(ordered)
            out.append(joined_line)
            if len(ordered) > 1:
                out.extend(ordered)
        return out
    return [str(t).strip() for (_, t, conf) in reader.readtext(img_u8) if conf >= 0.25 and str(t).strip()]


def eval_text_targets(frames, target_strings, cer_max=0.05, n_sample_frames=8):
    """Check whether each required string appears cleanly in sampled frames."""
    if not has_ocr_backend():
        return {
            "status": "skipped_no_ocr_backend",
            "targets": list(target_strings),
            "passed": None,
        }
    backend, reader = _get_reader()
    n = len(frames)
    idxs = np.unique(np.linspace(0, n - 1, min(n_sample_frames, n), dtype=int))
    recognized_per_frame = []
    for fi in idxs:
        img = np.clip(frames[int(fi)] * 255.0 + 0.5, 0, 255).astype(np.uint8)
        texts = _extract_frame_texts(backend, reader, img)
        recognized_per_frame.append((int(fi), " ".join(texts), texts))

    per_target = {}
    cers = []
    exact_hits = 0
    for target in target_strings:
        t_clean = _norm_text(target)
        best_cer = 1.0
        best_match = ""
        best_frame = -1
        for fi, joined, items in recognized_per_frame:
            candidates = items + [joined]
            for cand in candidates:
                c_norm = _norm_text(cand)
                if not c_norm:
                    continue
                if t_clean in c_norm:
                    c_val = 0.0
                else:
                    c_val = _cer(t_clean, c_norm)
                if c_val < best_cer:
                    best_cer = c_val
                    best_match = cand
                    best_frame = fi
        if best_cer <= cer_max:
            exact_hits += 1
        cers.append(best_cer)
        per_target[target] = {
            "best_cer": round(float(best_cer), 4),
            "best_match": best_match,
            "best_frame": best_frame,
        }

    mean_cer = float(np.mean(cers)) if cers else 0.0
    return {
        "status": "ok",
        "backend": backend,
        "mean_cer": round(mean_cer, 4),
        "target_hit_rate": round(exact_hits / max(1, len(target_strings)), 4),
        "per_target": per_target,
        "passed": bool(mean_cer <= cer_max and exact_hits == len(target_strings)),
    }
