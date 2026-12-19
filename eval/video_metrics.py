"""Standard video quality, identity & temporal metrics (OpenCV/NumPy always-on + optional CLIP & DINOv2).

Always-on (zero download, `mode="fast"` or `"full"`):
  - Temporal anomaly flags (`is_blank_or_corrupt`, `is_frozen_static`, `has_abrupt_jump`)
  - Flicker L1, motion smoothness, dynamic pixel fraction, spatial autocorr, chroma richness
  - Dense Farneback optical-flow dynamic degree & smoothness
  - Laplacian sharpness

Pretrained semantic/identity metrics (optional, `mode="full"` or `"auto"` when deps are installed):
  - CLIP text-video alignment & adjacent-frame temporal consistency
  - DINOv2 subject consistency, first-frame consistency & multi-turn consistency
"""
from __future__ import annotations

import importlib.util
import math
from typing import Any

import numpy as np

try:
    import cv2  # type: ignore
except ImportError:  # pragma: no cover
    cv2 = None

_CLIP_CACHE: dict[str, Any] = {}
_DINO_CACHE: dict[str, Any] = {}


def _to_u8(frames: np.ndarray) -> np.ndarray:
    arr = np.asarray(frames)
    if arr.dtype == np.uint8:
        return arr
    return np.clip(arr * 255.0 + 0.5, 0, 255).astype(np.uint8)


def _sample_indices(n_frames: int, k: int = 8) -> list[int]:
    if n_frames <= 0:
        return []
    if n_frames <= k:
        return list(range(n_frames))
    return [int(x) for x in np.unique(np.linspace(0, n_frames - 1, k).round().astype(int))]


def eval_temporal_anomalies(frames: np.ndarray, motion_required: bool = True) -> dict[str, Any]:
    """All-frame anti-reward-hacking temporal diagnostics (adapted from zihan's boundary_bench)."""
    u8 = _to_u8(frames)
    n = len(u8)
    if n == 0:
        return {
            "blank_frame_ratio": 1.0,
            "blank_frames": [],
            "frozen_frame_ratio": 1.0,
            "max_static_run": 0,
            "temporal_flicker_l1": 0.0,
            "motion_smoothness": 0.0,
            "max_jump_ratio": 0.0,
            "worst_transition": 0,
            "dynamic_pixel_fraction": 0.0,
            "spatial_autocorr": 0.0,
            "chroma_richness": 0.0,
            "is_blank_or_corrupt": True,
            "is_frozen_static": True,
            "has_abrupt_jump": False,
        }

    blank: list[int] = []
    diffs: list[float] = []
    changes: list[float] = []
    corr: list[float] = []
    colors: list[float] = []
    prev = None
    run = longest = 0

    for i, frame in enumerate(u8):
        a = frame.astype(np.int16)
        gray = a[::3, ::3].mean(axis=2)
        if gray.std() < 1.5 and int(np.max(np.ptp(a.reshape(-1, 3), axis=0))) < 12:
            blank.append(i)
        colors.append(float(np.ptp(a[::4, ::4], axis=2).mean() / 255.0))
        denom = 2.0 * float(gray.var()) + 1.0
        corr.append(float(1.0 - float(np.mean(np.diff(gray, axis=1) ** 2)) / denom))
        if prev is not None:
            delta = np.abs(a - prev)
            diffs.append(float(delta.mean() / 255.0))
            chg = float(np.mean(np.max(delta, axis=2) > 10))
            changes.append(chg)
            run = run + 1 if chg < 0.0002 else 0
            longest = max(longest, run)
        prev = a

    d = np.array(diffs or [0.0], dtype=np.float64)
    frozen = float(np.mean(np.asarray(changes or [0.0]) < 0.0002))
    flicker = float(np.abs(np.diff(d)).mean()) if len(d) > 1 else 0.0
    jump = float(d.max() / (float(np.median(d)) + 0.001))
    smooth = float(1.0 / (1.0 + flicker / (0.001 + float(d.mean()))))
    max_len = max(1, len(d))

    return {
        "blank_frame_ratio": round(len(blank) / n, 4),
        "blank_frames": blank[:20],
        "frozen_frame_ratio": round(frozen, 4),
        "max_static_run": int(longest),
        "temporal_flicker_l1": round(flicker, 5),
        "motion_smoothness": round(smooth, 4),
        "max_jump_ratio": round(jump, 4),
        "worst_transition": int(d.argmax() + 1) if len(diffs) else 0,
        "dynamic_pixel_fraction": round(float(np.mean(changes or [0.0])), 4),
        "spatial_autocorr": round(float(np.mean(corr)), 4),
        "chroma_richness": round(float(np.mean(colors)), 4),
        "is_blank_or_corrupt": bool(blank),
        "is_frozen_static": bool(motion_required and (frozen >= 0.93 or longest >= 0.88 * max_len)),
        "has_abrupt_jump": bool(float(d.max()) > 0.13 and jump > 6.0),
    }


def eval_optical_flow_and_sharpness(frames: np.ndarray, max_pairs: int = 16) -> dict[str, Any]:
    """Compute OpenCV Farneback optical-flow dynamic degree/smoothness and Laplacian sharpness."""
    u8 = _to_u8(frames)
    n, h, w, _ = u8.shape
    if cv2 is None:
        return {"status": "skipped_missing_cv2"}

    # Downscale to max 320px wide for fast deterministic optical flow
    scale = min(1.0, 320.0 / max(1, w))
    tw, th = max(32, int(round(w * scale))), max(32, int(round(h * scale)))
    diag = math.hypot(tw, th)

    idxs_sharp = _sample_indices(n, k=min(8, n))
    sharp_vals: list[float] = []
    for fi in idxs_sharp:
        gray_full = cv2.cvtColor(u8[fi], cv2.COLOR_RGB2GRAY)
        sharp_vals.append(float(cv2.Laplacian(gray_full, cv2.CV_64F).var()))

    if n < 2:
        return {
            "status": "ok",
            "flow_dynamic_degree": 0.0,
            "flow_motion_smoothness": 1.0,
            "laplacian_sharpness": round(float(np.mean(sharp_vals)), 2),
        }

    step = max(1, (n - 1) // max(1, max_pairs))
    pair_starts = list(range(0, n - 1, step))[:max_pairs]
    mags: list[float] = []
    for i in pair_starts:
        g0 = cv2.resize(cv2.cvtColor(u8[i], cv2.COLOR_RGB2GRAY), (tw, th), interpolation=cv2.INTER_AREA)
        g1 = cv2.resize(cv2.cvtColor(u8[i + 1], cv2.COLOR_RGB2GRAY), (tw, th), interpolation=cv2.INTER_AREA)
        flow = cv2.calcOpticalFlowFarneback(g0, g1, None, 0.5, 3, 15, 3, 5, 1.2, 0)
        mag = np.sqrt(flow[..., 0] ** 2 + flow[..., 1] ** 2)
        mags.append(float(mag.mean() / max(diag, 1e-6)))

    arr_m = np.asarray(mags, dtype=np.float64)
    mean_mag = float(arr_m.mean()) if arr_m.size else 0.0
    if arr_m.size >= 2:
        accel = float(np.abs(np.diff(arr_m)).mean())
        flow_smooth = float(1.0 / (1.0 + accel / (0.002 + mean_mag)))
    else:
        flow_smooth = 1.0

    return {
        "status": "ok",
        "flow_dynamic_degree": round(mean_mag, 5),
        "flow_motion_smoothness": round(flow_smooth, 4),
        "laplacian_sharpness": round(float(np.mean(sharp_vals)), 2),
    }


def _has_clip_deps() -> str | None:
    if importlib.util.find_spec("torch") is None:
        return None
    if importlib.util.find_spec("transformers") is not None:
        return "transformers"
    if importlib.util.find_spec("open_clip") is not None:
        return "open_clip"
    return None


def _has_dino_deps() -> str | None:
    if importlib.util.find_spec("torch") is None:
        return None
    if importlib.util.find_spec("transformers") is not None:
        return "transformers"
    if importlib.util.find_spec("timm") is not None:
        return "timm"
    return None


def _cos_adj_mean(feats: np.ndarray) -> float:
    if len(feats) < 2:
        return 1.0
    norms = np.linalg.norm(feats, axis=1, keepdims=True)
    f = feats / np.maximum(norms, 1e-12)
    return float(np.mean(np.sum(f[:-1] * f[1:], axis=1)))


def eval_clip_metrics(
    frames: np.ndarray,
    prompt: str = "",
    model_name: str = "openai/clip-vit-base-patch32",
    n_frames: int = 8,
    device: str | None = None,
) -> dict[str, Any]:
    """Compute CLIP text-video alignment & adjacent-frame temporal consistency."""
    backend = _has_clip_deps()
    if backend is None:
        return {
            "status": "skipped_missing_dependency",
            "hint": "pip install torch transformers (or open-clip-torch)",
            "clip_text_video_sim": None,
            "clip_temporal_consistency": None,
        }
    import torch  # type: ignore
    from PIL import Image

    dev = device or ("cuda" if torch.cuda.is_available() else "cpu")
    u8 = _to_u8(frames)
    idxs = _sample_indices(len(u8), k=n_frames)
    imgs = [Image.fromarray(u8[i]) for i in idxs]

    try:
        key = f"{backend}:{model_name}:{dev}"
        if backend == "transformers":
            if key not in _CLIP_CACHE:
                from transformers import CLIPModel, CLIPProcessor  # type: ignore

                proc = CLIPProcessor.from_pretrained(model_name)
                mdl = CLIPModel.from_pretrained(model_name).to(dev).eval()
                _CLIP_CACHE[key] = (proc, mdl)
            proc, mdl = _CLIP_CACHE[key]
            with torch.inference_mode():
                img_in = proc(images=imgs, return_tensors="pt").to(dev)
                img_f = mdl.get_image_features(**img_in)
                img_f = img_f / img_f.norm(dim=-1, keepdim=True).clamp(min=1e-12)
                img_np = img_f.detach().cpu().numpy()
                txt_sim = None
                if prompt and prompt.strip():
                    txt_in = proc(text=[prompt.strip()], return_tensors="pt", truncation=True, max_length=77).to(dev)
                    txt_f = mdl.get_text_features(**txt_in)
                    txt_f = txt_f / txt_f.norm(dim=-1, keepdim=True).clamp(min=1e-12)
                    txt_sim = float((img_f @ txt_f.T).mean().item())
        else:
            import open_clip  # type: ignore

            if key not in _CLIP_CACHE:
                mdl, _, preproc = open_clip.create_model_and_transforms("ViT-B-32", pretrained="openai", device=dev)
                tok = open_clip.get_tokenizer("ViT-B-32")
                mdl.eval()
                _CLIP_CACHE[key] = (preproc, tok, mdl)
            preproc, tok, mdl = _CLIP_CACHE[key]
            with torch.inference_mode():
                batch = torch.stack([preproc(im) for im in imgs]).to(dev)
                img_f = mdl.encode_image(batch)
                img_f = img_f / img_f.norm(dim=-1, keepdim=True).clamp(min=1e-12)
                img_np = img_f.detach().cpu().numpy()
                txt_sim = None
                if prompt and prompt.strip():
                    t_tok = tok([prompt.strip()]).to(dev)
                    txt_f = mdl.encode_text(t_tok)
                    txt_f = txt_f / txt_f.norm(dim=-1, keepdim=True).clamp(min=1e-12)
                    txt_sim = float((img_f @ txt_f.T).mean().item())
        return {
            "status": "ok",
            "backend": backend,
            "model": model_name,
            "clip_text_video_sim": round(txt_sim, 4) if txt_sim is not None else None,
            "clip_temporal_consistency": round(_cos_adj_mean(img_np), 4),
        }
    except Exception as exc:
        return {
            "status": "skipped_load_error",
            "error": str(exc)[:240],
            "clip_text_video_sim": None,
            "clip_temporal_consistency": None,
        }


def eval_dino_metrics(
    frames: np.ndarray,
    prev_frames: np.ndarray | None = None,
    model_name: str = "facebook/dinov2-small",
    n_frames: int = 8,
    device: str | None = None,
) -> dict[str, Any]:
    """Compute DINOv2 subject consistency, first-frame consistency & multi-turn consistency."""
    backend = _has_dino_deps()
    if backend is None:
        return {
            "status": "skipped_missing_dependency",
            "hint": "pip install torch transformers (or timm)",
            "dino_subject_consistency": None,
            "dino_first_frame_consistency": None,
            "dino_turn_consistency": None,
        }
    import torch  # type: ignore
    from PIL import Image

    dev = device or ("cuda" if torch.cuda.is_available() else "cpu")
    u8 = _to_u8(frames)
    idxs = _sample_indices(len(u8), k=n_frames)

    def _embed(seq_u8: np.ndarray, sample_ids: list[int]) -> np.ndarray:
        imgs = [Image.fromarray(seq_u8[i]) for i in sample_ids]
        key = f"{backend}:{model_name}:{dev}"
        if backend == "transformers":
            if key not in _DINO_CACHE:
                from transformers import AutoImageProcessor, AutoModel  # type: ignore

                proc = AutoImageProcessor.from_pretrained(model_name)
                mdl = AutoModel.from_pretrained(model_name).to(dev).eval()
                _DINO_CACHE[key] = (proc, mdl)
            proc, mdl = _DINO_CACHE[key]
            with torch.inference_mode():
                inp = proc(images=imgs, return_tensors="pt").to(dev)
                out = mdl(**inp)
                cls = out.last_hidden_state[:, 0, :]
                cls = cls / cls.norm(dim=-1, keepdim=True).clamp(min=1e-12)
                return cls.detach().cpu().numpy()
        import timm  # type: ignore

        if key not in _DINO_CACHE:
            mdl = timm.create_model("vit_small_patch14_dinov2.lvd142m", pretrained=True, num_classes=0).to(dev).eval()
            cfg = timm.data.resolve_model_data_config(mdl)
            tf = timm.data.create_transform(**cfg, is_training=False)
            _DINO_CACHE[key] = (tf, mdl)
        tf, mdl = _DINO_CACHE[key]
        with torch.inference_mode():
            batch = torch.stack([tf(im) for im in imgs]).to(dev)
            cls = mdl(batch)
            cls = cls / cls.norm(dim=-1, keepdim=True).clamp(min=1e-12)
            return cls.detach().cpu().numpy()

    try:
        feats = _embed(u8, idxs)
        first_sim = float(np.mean(feats @ feats[0])) if len(feats) >= 1 else 1.0
        turn_sim = None
        if prev_frames is not None and len(prev_frames) > 0:
            p_u8 = _to_u8(prev_frames)
            p_idxs = _sample_indices(len(p_u8), k=len(idxs))
            p_feats = _embed(p_u8, p_idxs)
            m = min(len(feats), len(p_feats))
            if m > 0:
                turn_sim = float(np.mean(np.sum(feats[:m] * p_feats[:m], axis=1)))
        return {
            "status": "ok",
            "backend": backend,
            "model": model_name,
            "dino_subject_consistency": round(_cos_adj_mean(feats), 4),
            "dino_first_frame_consistency": round(first_sim, 4),
            "dino_turn_consistency": round(turn_sim, 4) if turn_sim is not None else None,
        }
    except Exception as exc:
        return {
            "status": "skipped_load_error",
            "error": str(exc)[:240],
            "dino_subject_consistency": None,
            "dino_first_frame_consistency": None,
            "dino_turn_consistency": None,
        }


def eval_video_metrics(
    frames: np.ndarray,
    prompt: str = "",
    prev_frames: np.ndarray | None = None,
    motion_required: bool = True,
    mode: str = "fast",
    device: str | None = None,
) -> dict[str, Any]:
    """Run unified video quality suite (`fast`: zero-download; `full`/`auto`: + CLIP & DINOv2)."""
    temporal = eval_temporal_anomalies(frames, motion_required=motion_required)
    flow_sharp = eval_optical_flow_and_sharpness(frames)
    if mode == "fast":
        clip_res = {
            "status": "skipped_fast_mode",
            "clip_text_video_sim": None,
            "clip_temporal_consistency": None,
        }
        dino_res = {
            "status": "skipped_fast_mode",
            "dino_subject_consistency": None,
            "dino_first_frame_consistency": None,
            "dino_turn_consistency": None,
        }
    else:
        clip_res = eval_clip_metrics(frames, prompt=prompt, device=device)
        dino_res = eval_dino_metrics(frames, prev_frames=prev_frames, device=device)

    return {
        "mode": mode,
        "temporal": temporal,
        "flow_sharpness": flow_sharp,
        "clip": clip_res,
        "dino": dino_res,
    }
