#!/usr/bin/env python3
"""Parameterized Phase 2 worker (ControlNet & Masked Video Inpainting) for MiniMax-H3 on ComfyUI."""

from __future__ import annotations

import argparse
import asyncio
import json
import sys
import time
from pathlib import Path
from typing import Any

import cv2
import imageio.v2 as imageio
import numpy as np
from PIL import Image, ImageDraw


def _unwrap(out: Any) -> Any:
    if hasattr(out, "result"):
        res = out.result
        return res[0] if isinstance(res, (tuple, list)) else res
    return out[0] if isinstance(out, (tuple, list)) else out


def _unwrap_pair(out: Any) -> tuple[Any, ...]:
    if hasattr(out, "result"):
        return tuple(out.result)
    return tuple(out)


def _load_video_array(mp4_path: Path, n_frames: int, width: int, height: int) -> np.ndarray:
    reader = imageio.get_reader(str(mp4_path), format="ffmpeg")
    raw: list[np.ndarray] = []
    for frame in reader:
        rgb = frame[:, :, :3] if frame.ndim == 3 else np.stack([frame] * 3, axis=-1)
        raw.append(cv2.resize(rgb, (width, height), interpolation=cv2.INTER_AREA))
        if len(raw) >= n_frames:
            break
    reader.close()
    if not raw:
        raise ValueError(f"Empty video read from {mp4_path}")
    while len(raw) < n_frames:
        raw.append(raw[-1].copy())
    return np.stack(raw, axis=0).astype(np.float32) / 255.0


def _make_canny_array(frames_f32: np.ndarray) -> np.ndarray:
    arr = (frames_f32 * 255.0).clip(0, 255).astype(np.uint8)
    out = []
    for f in arr:
        gray = cv2.cvtColor(f, cv2.COLOR_RGB2GRAY)
        edges = cv2.Canny(gray, 80, 180)
        rgb = np.stack([edges, edges, edges], axis=-1).astype(np.float32) / 255.0
        out.append(rgb)
    return np.stack(out, axis=0)


def _load_mask_array(
    n_frames: int,
    width: int,
    height: int,
    mask_video: Path | None = None,
    mask_image: Path | None = None,
    mask_box: str | None = None,
) -> np.ndarray:
    if mask_video is not None:
        arr = _load_video_array(mask_video, n_frames, width, height)
        lum = 0.299 * arr[..., 0] + 0.587 * arr[..., 1] + 0.114 * arr[..., 2]
        return np.clip(lum, 0.0, 1.0).astype(np.float32)
    if mask_image is not None:
        im = Image.open(mask_image).convert("L").resize((width, height), Image.Resampling.BILINEAR)
        m2d = np.asarray(im, dtype=np.float32) / 255.0
        return np.broadcast_to(m2d[None, :, :], (n_frames, height, width)).copy()
    if mask_box is not None:
        parts = [float(x.strip()) for x in mask_box.split(",")]
        if len(parts) != 4:
            raise ValueError("--mask-box must have 4 comma-separated floats: x0,y0,x1,y1")
        x0, y0, x1, y1 = [max(0.0, min(1.0, v)) for v in parts]
        px0, px1 = int(round(x0 * width)), int(round(x1 * width))
        py0, py1 = int(round(y0 * height)), int(round(y1 * height))
        m = np.zeros((n_frames, height, width), dtype=np.float32)
        m[:, py0:py1, px0:px1] = 1.0
        return m
    raise ValueError("Inpaint mode requires --mask-video, --mask-image, or --mask-box")


def _save_mp4_and_sheet(
    arr_f32: np.ndarray,
    mp4_path: Path,
    sheet_path: Path | None,
    title: str,
    fps: int = 24,
) -> None:
    arr_u8 = (arr_f32.clip(0.0, 1.0) * 255.0 + 0.5).astype(np.uint8)
    writer = imageio.get_writer(str(mp4_path), fps=fps, codec="libx264", quality=8, macro_block_size=1)
    for f in arr_u8:
        writer.append_data(f)
    writer.close()

    if sheet_path is None:
        return
    t_total = arr_u8.shape[0]
    idxs = [int(round(i * (t_total - 1) / 5)) for i in range(6)]
    tw = 320
    th = int(round(arr_u8.shape[1] * (tw / arr_u8.shape[2])))
    pad = 8
    header = 34
    canvas = Image.new("RGB", (6 * tw + 7 * pad, th + header + 2 * pad), (22, 24, 29))
    draw = ImageDraw.Draw(canvas)
    draw.text((pad, 9), title, fill=(230, 235, 245))
    for k, idx in enumerate(idxs):
        im = Image.fromarray(arr_u8[idx]).resize((tw, th), Image.Resampling.BILINEAR)
        x = pad + k * (tw + pad)
        y = header + pad
        canvas.paste(im, (x, y))
        draw.text((x + 6, y + 6), f"f={idx}", fill=(255, 220, 90))
    canvas.save(str(sheet_path))


def _compute_unmasked_metrics(gen_f32: np.ndarray, src_f32: np.ndarray, mask_f32: np.ndarray) -> dict[str, float]:
    keep = mask_f32 < 0.5
    if not np.any(keep):
        return {}
    diff = gen_f32[keep].astype(np.float64) - src_f32[keep].astype(np.float64)
    mse = float(np.mean(diff ** 2))
    mae = float(np.mean(np.abs(diff)))
    psnr = float(10.0 * np.log10(1.0 / max(mse, 1e-12)))
    return {"unmasked_psnr_db": round(psnr, 3), "unmasked_mae": round(mae, 5)}


def _build_submission(args: argparse.Namespace, mp4_path: Path, wall_seconds: float, dit_pixel_fraction: float) -> dict[str, Any]:
    return {
        "task_id": args.task_id,
        "workflow": args.workflow,
        "system": "MiniMax-H3-Fun-ControlNet-2.0",
        "seed": args.seed,
        "turn_id": args.turn_id,
        "video_path": str(mp4_path),
        "video_meta": {
            "width": int(args.width),
            "height": int(args.height),
            "frames": int(args.frames),
            "fps": float(args.fps),
        },
        "compute_proxy": {
            "dit_calls": 1,
            "dit_frames_generated": int(args.frames),
            "dit_pixel_fraction": round(float(max(0.0, min(1.0, dit_pixel_fraction))), 4),
        },
        "infra_meta": {
            "model": "minimax_h3_fl2va_pruned-Q4_K+controlnet_union_2.0_pruned_bf16",
            "gpu_seconds": round(wall_seconds, 2),
            "wall_seconds": round(wall_seconds, 2),
        },
    }


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="MiniMax-H3 Phase 2 ComfyUI ControlNet & Inpaint worker")
    p.add_argument("--mode", required=True, choices=["controlnet", "inpaint"])
    p.add_argument("--prompt", required=True)
    p.add_argument("--out-dir", type=Path, required=True)
    p.add_argument("--comfy-dir", type=Path, default=Path("/home/badcode/coded_it_bench/comfy_h3/ComfyUI"))
    p.add_argument("--task-id", default="R3c_01")
    p.add_argument("--workflow", default=None, choices=["C", "D", "H1", "H2", "H3", "H4", "H5", "H6"])
    p.add_argument("--turn-id", type=int, default=1)
    p.add_argument("--width", type=int, default=640)
    p.add_argument("--height", type=int, default=384)
    p.add_argument("--frames", type=int, default=39)
    p.add_argument("--fps", type=int, default=24)
    p.add_argument("--steps", type=int, default=16)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--strength", type=float, default=1.0)
    p.add_argument("--start-percent", type=float, default=0.0)
    p.add_argument("--end-percent", type=float, default=1.0)
    p.add_argument("--control-video", type=Path, default=None)
    p.add_argument("--control-preprocess", default="none", choices=["none", "canny"])
    p.add_argument("--source-video", type=Path, default=None)
    p.add_argument("--mask-video", type=Path, default=None)
    p.add_argument("--mask-image", type=Path, default=None)
    p.add_argument("--mask-box", default=None)
    p.add_argument("--no-contact-sheet", action="store_true")
    p.add_argument("--dry-run", action="store_true")
    args = p.parse_args()
    if args.workflow is None:
        args.workflow = "H5" if args.mode == "inpaint" else "H6"
    return args


def main() -> int:
    args = parse_args()
    if args.mode == "controlnet" and args.control_video is None:
        raise ValueError("--mode controlnet requires --control-video")
    if args.mode == "inpaint":
        if args.source_video is None:
            raise ValueError("--mode inpaint requires --source-video")
        if args.mask_video is None and args.mask_image is None and not args.mask_box:
            raise ValueError("--mode inpaint requires --mask-video, --mask-image, or --mask-box")

    args.out_dir.mkdir(parents=True, exist_ok=True)
    stem = f"{args.task_id}_turn{args.turn_id}_seed{args.seed}"
    mp4_path = args.out_dir / f"{stem}.mp4"
    sheet_path = None if args.no_contact_sheet else (args.out_dir / f"{stem}_sheet.png")
    sub_path = args.out_dir / "submission.json"

    if args.dry_run:
        sub = _build_submission(args, mp4_path, wall_seconds=0.0, dit_pixel_fraction=1.0)
        sub_path.write_text(json.dumps(sub, indent=2, ensure_ascii=False), encoding="utf-8")
        out = {
            "status": "dry_run",
            "mode": args.mode,
            "wall_seconds": 0.0,
            "submission": sub,
            "artifacts": {"mp4": str(mp4_path), "contact_sheet": str(sheet_path) if sheet_path else None, "submission": str(sub_path)},
        }
        print("PHASE2_RESULT_JSON:" + json.dumps(out, ensure_ascii=False), flush=True)
        return 0

    import torch  # noqa: E402

    sys.path.insert(0, str(args.comfy_dir))
    import comfy.model_management as mm  # noqa: E402
    import nodes  # noqa: E402

    t0 = time.monotonic()
    asyncio.run(nodes.init_extra_nodes())
    m = nodes.NODE_CLASS_MAPPINGS

    model = _unwrap(m["UnetLoaderGGUF"]().load_unet("minimax_h3_fl2va_pruned-Q4_K.gguf"))
    clip = _unwrap(m["CLIPLoader"]().load_clip("qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors", type="minimax"))
    vae = _unwrap(m["VAELoader"]().load_vae("minimax_h3_video_vae_fp16.safetensors"))
    patch = _unwrap(m["ModelPatchLoader"]().load_model_patch("minimax_h3_fun_controlnet_union_2.0_pruned_bf16.safetensors"))
    model = _unwrap(m["MiniMaxH3SigmaShift"].execute(model, shift_video=12.0, shift_audio=3.0))

    control_tensor = None
    source_tensor = None
    mask_tensor = None
    src_np = None
    mask_np = None

    if args.control_video is not None:
        ctrl_np = _load_video_array(args.control_video, args.frames, args.width, args.height)
        if args.control_preprocess == "canny":
            ctrl_np = _make_canny_array(ctrl_np)
        control_tensor = torch.from_numpy(ctrl_np)

    if args.mode == "inpaint":
        src_np = _load_video_array(args.source_video, args.frames, args.width, args.height)
        mask_np = _load_mask_array(
            args.frames,
            args.width,
            args.height,
            mask_video=args.mask_video,
            mask_image=args.mask_image,
            mask_box=args.mask_box,
        )
        source_tensor = torch.from_numpy(src_np)
        mask_tensor = torch.from_numpy(mask_np)

    with torch.inference_mode():
        cond, lat = _unwrap_pair(
            m["MiniMaxH3ImageToVideo"].execute(
                clip=clip,
                vae=vae,
                prompt=args.prompt,
                width=args.width,
                height=args.height,
                length=args.frames,
            )
        )
        apply_kwargs: dict[str, Any] = {
            "model": model,
            "model_patch": patch,
            "vae": vae,
            "strength": float(args.strength),
            "start_percent": float(args.start_percent),
            "end_percent": float(args.end_percent),
        }
        if control_tensor is not None:
            apply_kwargs["control_video"] = control_tensor
        if source_tensor is not None and mask_tensor is not None:
            apply_kwargs["source_video"] = source_tensor
            apply_kwargs["mask"] = mask_tensor

        patched = _unwrap(m["MiniMaxH3FunControlNetApply"].execute(**apply_kwargs))
        noise = _unwrap(m["RandomNoise"].execute(int(args.seed)))
        guider = _unwrap(m["BasicGuider"].execute(patched, cond))
        sampler = _unwrap(m["KSamplerSelect"].execute("euler"))
        sigmas = _unwrap(m["BasicScheduler"].execute(patched, "simple", int(args.steps), 1.0))
        out_lat, _ = _unwrap_pair(m["SamplerCustomAdvanced"].execute(noise, guider, sampler, sigmas, lat))
        frames_t = _unwrap(m["VAEDecode"]().decode(vae, out_lat))

    arr_f32 = frames_t.detach().cpu().numpy()
    title = f"{args.task_id} ({args.mode}, {arr_f32.shape[0]}f, {args.width}x{args.height}, {args.steps}steps)"
    _save_mp4_and_sheet(arr_f32, mp4_path, sheet_path, title, fps=args.fps)

    wall_s = time.monotonic() - t0
    pixel_frac = float(mask_np.mean()) if mask_np is not None else 1.0
    sub = _build_submission(args, mp4_path, wall_seconds=wall_s, dit_pixel_fraction=pixel_frac)
    sub_path.write_text(json.dumps(sub, indent=2, ensure_ascii=False), encoding="utf-8")

    metrics = _compute_unmasked_metrics(arr_f32, src_np, mask_np) if (src_np is not None and mask_np is not None) else {}
    mm.soft_empty_cache()
    torch.cuda.empty_cache()

    out = {
        "status": "ok",
        "mode": args.mode,
        "wall_seconds": round(wall_s, 2),
        "video_stats": {
            "shape": list(arr_f32.shape),
            "mean": round(float(arr_f32.mean()), 4),
            "std": round(float(arr_f32.std()), 4),
        },
        "metrics": metrics,
        "artifacts": {
            "mp4": str(mp4_path),
            "contact_sheet": str(sheet_path) if sheet_path else None,
            "submission": str(sub_path),
        },
        "submission": sub,
    }
    print("PHASE2_RESULT_JSON:" + json.dumps(out, ensure_ascii=False), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
