#!/usr/bin/env python3
"""MiniMax-H3 GGUF (stable-diffusion.cpp) runner and HTTP microservice for CodeDiT-Bench.

Wraps `sd-cli` with verified kemove RTX 3090 settings:
  - Targets GPU 1 (CUDA_VISIBLE_DEVICES=1) by default with headroom & thermal guard
  - Runs Qwen3-VL-32B text encoder on CPU (--backend te=cpu) and DiT/VAE via
    --offload-to-cpu --mmap --max-vram 12 --diffusion-fa --vae-tiling --temporal-tiling
  - Converts output .avi -> H.264 .mp4 + contact-sheet PNG via eval/video_io.py
  - Emits schema-valid submission.json (including infra_meta and compute_proxy)
"""

from __future__ import annotations

import argparse
import base64
import json
import mimetypes
import os
import re
import shutil
import subprocess
import sys
import threading
import time
from dataclasses import asdict, dataclass, field
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

BENCH_ROOT = Path(__file__).resolve().parent.parent
if str(BENCH_ROOT) not in sys.path:
    sys.path.insert(0, str(BENCH_ROOT))


@dataclass
class RunnerConfig:
    sd_cli_bin: str = "~/tools/stable-diffusion.cpp/build/bin/sd-cli"
    diffusion_model: str = "~/models/MiniMax-H3-GGUF/minimax_h3_fl2va_pruned-Q4_K.gguf"
    ref2va_diffusion_model: str = "~/models/MiniMax-H3-GGUF/minimax_h3_ref2va_pruned-Q4_K.gguf"
    text_encoder: str = "~/models/MiniMax-H3-GGUF/qwen3vl_32b_minimax_h3-Q4_K_M.gguf"
    vae_model: str = "~/models/MiniMax-H3-GGUF/vae/minimax_h3_video_vae_fp16.safetensors"
    audio_vae_model: str = "~/models/MiniMax-H3-GGUF/vae/minimax_h3_audio_vae_fp32.safetensors"
    cuda_lib_dir: str = "/usr/local/cuda-12.9/lib64"
    gpu_id: int = 1
    max_vram_gb: int = 12
    max_ram_gb: int = 20
    min_free_vram_mib: int = 10000
    min_avail_ram_mb: int = 24000
    max_gpu_temp_c: int = 80
    system_name: str = "MiniMax-H3-FL2VA-Q4_K"
    model_id: str = "minimax_h3_fl2va_pruned-Q4_K"
    phase2_python: str = "/home/badcode/minimax-h3/.venv/bin/python"
    phase2_script: str = str(BENCH_ROOT / "infra" / "h3_phase2_worker.py")
    phase2_py_extra: str = "/home/badcode/coded_it_bench/comfy_h3/py_extra"
    phase2_comfy_dir: str = "/home/badcode/coded_it_bench/comfy_h3/ComfyUI"


@dataclass
class GenerationRequest:
    prompt: str
    out_dir: Path
    task_id: str = "R3d_02"
    workflow: str = "D"
    turn_id: int = 1
    width: int = 640
    height: int = 384
    frames: int = 33
    fps: int = 24
    steps: int = 12
    seed: int = 42
    init_img: str | None = None
    end_img: str | None = None
    ref_images: list[str] = field(default_factory=list)
    ref_video: str | None = None
    ref_audio: str | None = None
    use_ref2va: bool = False
    with_audio: bool = True
    contact_sheet: bool = True
    dry_run: bool = False
    extra_args: list[str] = field(default_factory=list)


def expand_path(raw: str) -> str:
    return os.path.expanduser(raw)


def query_gpu_stats(gpu_id: int) -> dict[str, int]:
    """Query single-GPU VRAM used/free (MiB), temperature (C), and utilization (%)."""
    cmd = [
        "nvidia-smi",
        f"--id={gpu_id}",
        "--query-gpu=memory.used,memory.free,temperature.gpu,utilization.gpu",
        "--format=csv,noheader,nounits",
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=True, timeout=10)
    parts = [int(p.strip()) for p in res.stdout.strip().splitlines()[0].split(",")]
    return {
        "vram_used_mib": parts[0],
        "vram_free_mib": parts[1],
        "temp_c": parts[2],
        "util_pct": parts[3],
    }


def query_ram_mb() -> tuple[int, int, int]:
    """Return (used_mb, total_mb, avail_mb) from /proc/meminfo if available."""
    meminfo = Path("/proc/meminfo")
    if not meminfo.exists():
        return (0, 0, 0)
    vals: dict[str, int] = {}
    for line in meminfo.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^(\w+):\s+(\d+)\s+kB", line)
        if m:
            vals[m.group(1)] = int(m.group(2)) // 1024
    total = vals.get("MemTotal", 0)
    avail = vals.get("MemAvailable", 0)
    used = max(0, total - avail)
    return (used, total, avail)


def preflight_gpu_check(cfg: RunnerConfig) -> dict[str, int]:
    """Ensure target GPU and host RAM have sufficient headroom and thermal margin."""
    stats = query_gpu_stats(cfg.gpu_id)
    if stats["vram_free_mib"] < cfg.min_free_vram_mib:
        raise RuntimeError(
            f"GPU {cfg.gpu_id} free VRAM {stats['vram_free_mib']} MiB < guard {cfg.min_free_vram_mib} MiB"
        )
    if stats["temp_c"] > cfg.max_gpu_temp_c:
        raise RuntimeError(
            f"GPU {cfg.gpu_id} temperature {stats['temp_c']}C > guard {cfg.max_gpu_temp_c}C"
        )
    ram_used, ram_total, ram_avail = query_ram_mb()
    if ram_total > 0:
        stats["ram_used_mb"] = ram_used
        stats["ram_avail_mb"] = ram_avail
        if ram_avail < cfg.min_avail_ram_mb:
            raise RuntimeError(
                f"Host available RAM {ram_avail} MB < guard {cfg.min_avail_ram_mb} MB"
            )
    return stats


class GpuTelemetrySampler:
    """Background 2-second sampler tracking peak VRAM, temperature, and host RAM."""

    def __init__(self, gpu_id: int, log_path: Path, interval_s: float = 2.0) -> None:
        self.gpu_id = gpu_id
        self.log_path = log_path
        self.interval_s = interval_s
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None
        self.summary: dict[str, int] = {
            "samples": 0,
            "max_vram_used_mib": 0,
            "min_vram_free_mib": 10**9,
            "max_temp_c": 0,
            "max_ram_used_mb": 0,
            "min_ram_avail_mb": 10**9,
        }

    def __enter__(self) -> "GpuTelemetrySampler":
        self.log_path.parent.mkdir(parents=True, exist_ok=True)
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()
        return self

    def _run(self) -> None:
        with self.log_path.open("w", encoding="utf-8") as fh:
            while not self._stop.is_set():
                try:
                    gpu = query_gpu_stats(self.gpu_id)
                    ram_used, ram_total, ram_avail = query_ram_mb()
                    self.summary["samples"] += 1
                    self.summary["max_vram_used_mib"] = max(
                        self.summary["max_vram_used_mib"], gpu["vram_used_mib"]
                    )
                    self.summary["min_vram_free_mib"] = min(
                        self.summary["min_vram_free_mib"], gpu["vram_free_mib"]
                    )
                    self.summary["max_temp_c"] = max(
                        self.summary["max_temp_c"], gpu["temp_c"]
                    )
                    if ram_total > 0:
                        self.summary["max_ram_used_mb"] = max(
                            self.summary["max_ram_used_mb"], ram_used
                        )
                        self.summary["min_ram_avail_mb"] = min(
                            self.summary["min_ram_avail_mb"], ram_avail
                        )
                    ts = time.strftime("%H:%M:%S")
                    fh.write(
                        f"{ts} | GPU{self.gpu_id}: {gpu['vram_used_mib']} MiB used, "
                        f"{gpu['vram_free_mib']} MiB free, {gpu['temp_c']}C, {gpu['util_pct']}% | "
                        f"RAM: {ram_used}/{ram_total}MB avail={ram_avail}MB\n"
                    )
                    fh.flush()
                except Exception as exc:
                    fh.write(f"telemetry_error: {exc}\n")
                    fh.flush()
                self._stop.wait(self.interval_s)

    def __exit__(self, *_: Any) -> None:
        self._stop.set()
        if self._thread is not None:
            self._thread.join(timeout=5.0)
        if self.summary["samples"] == 0:
            self.summary["min_vram_free_mib"] = 0
            self.summary["min_ram_avail_mb"] = 0


def _is_ref2va(req: GenerationRequest) -> bool:
    return bool(req.use_ref2va or req.ref_images or req.ref_video or req.ref_audio)


def build_sdcpp_cmd(
    cfg: RunnerConfig,
    req: GenerationRequest,
    prompt_file: Path,
    avi_output: Path,
) -> list[str]:
    """Assemble verified MiniMax-H3 `sd-cli` command line."""
    is_ref2va = _is_ref2va(req)
    if is_ref2va and (req.init_img or req.end_img):
        raise ValueError("MiniMax-H3 Ref2VA cannot be combined with init_img or end_img")
    model_path = cfg.ref2va_diffusion_model if is_ref2va else cfg.diffusion_model
    cmd = [
        expand_path(cfg.sd_cli_bin),
        "-M",
        "vid_gen",
        "--diffusion-model",
        expand_path(model_path),
        "--vae",
        expand_path(cfg.vae_model),
        "--llm",
        expand_path(cfg.text_encoder),
        "--prompt-file",
        str(prompt_file),
        "--cfg-scale",
        "1.0",
        "-W",
        str(req.width),
        "-H",
        str(req.height),
        "--fps",
        str(req.fps),
        "--video-frames",
        str(req.frames),
        "--steps",
        str(req.steps),
        "--sampling-method",
        "euler",
        "--scheduler",
        "discrete",
        "--seed",
        str(req.seed),
        "--rng",
        "cpu",
        "--backend",
        "te=cpu",
        "--offload-to-cpu",
        "--mmap",
        "--max-vram",
        str(cfg.max_vram_gb),
        "--max-ram",
        str(cfg.max_ram_gb),
        "--diffusion-fa",
        "--vae-tiling",
        "--temporal-tiling",
        "-o",
        str(avi_output),
        "-v",
    ]
    if req.with_audio and cfg.audio_vae_model:
        cmd.extend(["--audio-vae", expand_path(cfg.audio_vae_model)])
    if req.init_img:
        cmd.extend(["-i", expand_path(req.init_img)])
    if req.end_img:
        cmd.extend(["--end-img", expand_path(req.end_img)])
    for rimg in req.ref_images:
        cmd.extend(["-r", expand_path(rimg)])
    if req.ref_video:
        cmd.extend(["--ref-video", expand_path(req.ref_video)])
    if req.ref_audio:
        cmd.extend(["--ref-audio", expand_path(req.ref_audio)])
    cmd.extend(req.extra_args)
    return cmd


def build_submission_payload(
    cfg: RunnerConfig,
    req: GenerationRequest,
    video_path: Path,
    video_meta: dict[str, Any],
    wall_seconds: float,
) -> dict[str, Any]:
    """Construct a submission payload conforming strictly to schema/submission.schema.json."""
    frames_out = int(video_meta.get("frames", req.frames))
    return {
        "task_id": req.task_id,
        "workflow": req.workflow,
        "system": cfg.system_name,
        "seed": req.seed,
        "turn_id": req.turn_id,
        "video_path": str(video_path),
        "video_meta": {
            "width": int(video_meta.get("width", req.width)),
            "height": int(video_meta.get("height", req.height)),
            "frames": frames_out,
            "fps": float(video_meta.get("fps", req.fps)),
        },
        "compute_proxy": {
            "dit_calls": 1,
            "dit_frames_generated": frames_out,
            "dit_pixel_fraction": 1.0,
        },
        "infra_meta": {
            "model": "minimax_h3_ref2va_pruned-Q4_K" if _is_ref2va(req) else cfg.model_id,
            "gpu_seconds": round(wall_seconds, 2),
            "wall_seconds": round(wall_seconds, 2),
        },
    }


def _build_env(cfg: RunnerConfig) -> dict[str, str]:
    env = os.environ.copy()
    env["CUDA_VISIBLE_DEVICES"] = str(cfg.gpu_id)
    prev_ld = env.get("LD_LIBRARY_PATH", "")
    env["LD_LIBRARY_PATH"] = f"{cfg.cuda_lib_dir}:{prev_ld}" if prev_ld else cfg.cuda_lib_dir
    return env


def run_generation(cfg: RunnerConfig, req: GenerationRequest) -> dict[str, Any]:
    """Run MiniMax-H3 video generation (or dry-run) and write MP4, contact sheet, and submission.json."""
    out_dir = req.out_dir
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = f"{req.task_id}_turn{req.turn_id}_seed{req.seed}"
    prompt_file = out_dir / f"{stem}_prompt.txt"
    avi_path = out_dir / f"{stem}.avi"
    mp4_path = out_dir / f"{stem}.mp4"
    sheet_path = out_dir / f"{stem}_sheet.png"
    log_path = out_dir / f"{stem}_sdcli.log"
    mon_path = out_dir / f"{stem}_gpu_mon.log"
    sub_path = out_dir / "submission.json"

    prompt_file.write_text(req.prompt, encoding="utf-8")
    cmd = build_sdcpp_cmd(cfg, req, prompt_file, avi_path)

    if req.dry_run:
        video_meta = {
            "width": req.width,
            "height": req.height,
            "frames": req.frames,
            "fps": float(req.fps),
        }
        submission = build_submission_payload(cfg, req, mp4_path, video_meta, wall_seconds=0.0)
        sub_path.write_text(json.dumps(submission, indent=2, ensure_ascii=False), encoding="utf-8")
        return {
            "status": "dry_run",
            "command": cmd,
            "submission_path": str(sub_path),
            "submission": submission,
        }

    preflight = preflight_gpu_check(cfg)
    t0 = time.monotonic()
    with GpuTelemetrySampler(cfg.gpu_id, mon_path) as sampler:
        proc = subprocess.run(
            cmd,
            env=_build_env(cfg),
            capture_output=True,
            text=True,
        )
    wall_s = time.monotonic() - t0
    log_path.write_text(proc.stdout + "\n--- STDERR ---\n" + proc.stderr, encoding="utf-8")
    if proc.returncode != 0:
        raise RuntimeError(f"sd-cli exited {proc.returncode}; see {log_path}")

    from eval.video_io import load_video, save_contact_sheet, save_video

    arr, meta = load_video(avi_path)
    save_video(arr, mp4_path, fps=float(meta.get("fps", req.fps)))
    if req.contact_sheet:
        save_contact_sheet(
            arr,
            sheet_path,
            n_cols=6,
            thumb_width=320,
            title=f"{req.task_id} ({cfg.system_name}, {arr.shape[0]}f, {req.width}x{req.height}, {req.steps}steps)",
        )

    submission = build_submission_payload(cfg, req, mp4_path, meta, wall_seconds=wall_s)
    sub_path.write_text(json.dumps(submission, indent=2, ensure_ascii=False), encoding="utf-8")
    return {
        "status": "ok",
        "wall_seconds": round(wall_s, 2),
        "preflight": preflight,
        "telemetry": sampler.summary,
        "video_stats": {
            "shape": list(arr.shape),
            "mean": round(float(arr.mean()), 4),
            "std": round(float(arr.std()), 4),
        },
        "artifacts": {
            "avi": str(avi_path),
            "mp4": str(mp4_path),
            "contact_sheet": str(sheet_path) if req.contact_sheet else None,
            "sdcli_log": str(log_path),
            "gpu_mon_log": str(mon_path),
            "submission": str(sub_path),
        },
        "submission": submission,
    }


def load_task_prompt(task_json: Path, turn_id: int) -> tuple[str, str, int, int, int]:
    """Extract (task_id, instruction, width, height, fps) from a benchmark task JSON."""
    data = json.loads(task_json.read_text(encoding="utf-8"))
    turns = data.get("turns", [])
    turn = next((t for t in turns if t.get("turn_id") == turn_id), None)
    if turn is None:
        raise ValueError(f"Turn {turn_id} not found in {task_json}")
    vid = data.get("video", {})
    res = vid.get("resolution", [640, 384])
    return (
        data["task_id"],
        turn["instruction"],
        int(res[0]),
        int(res[1]),
        int(vid.get("fps", 24)),
    )


def _add_common_cfg_args(parser: argparse.ArgumentParser) -> None:
    d = RunnerConfig()
    parser.add_argument("--sd-cli-bin", default=d.sd_cli_bin)
    parser.add_argument("--diffusion-model", default=d.diffusion_model)
    parser.add_argument("--ref2va-diffusion-model", default=d.ref2va_diffusion_model)
    parser.add_argument("--text-encoder", default=d.text_encoder)
    parser.add_argument("--vae-model", default=d.vae_model)
    parser.add_argument("--audio-vae-model", default=d.audio_vae_model)
    parser.add_argument("--cuda-lib-dir", default=d.cuda_lib_dir)
    parser.add_argument("--gpu-id", type=int, default=d.gpu_id)
    parser.add_argument("--max-vram-gb", type=int, default=d.max_vram_gb)
    parser.add_argument("--max-ram-gb", type=int, default=d.max_ram_gb)
    parser.add_argument("--min-free-vram-mib", type=int, default=d.min_free_vram_mib)
    parser.add_argument("--min-avail-ram-mb", type=int, default=d.min_avail_ram_mb)
    parser.add_argument("--max-gpu-temp", type=int, default=d.max_gpu_temp_c)
    parser.add_argument("--system-name", default=d.system_name)
    parser.add_argument("--model-id", default=d.model_id)
    parser.add_argument("--phase2-python", default=d.phase2_python)
    parser.add_argument("--phase2-script", default=d.phase2_script)
    parser.add_argument("--phase2-py-extra", default=d.phase2_py_extra)
    parser.add_argument("--phase2-comfy-dir", default=d.phase2_comfy_dir)


def _cfg_from_args(args: argparse.Namespace) -> RunnerConfig:
    return RunnerConfig(
        sd_cli_bin=args.sd_cli_bin,
        diffusion_model=args.diffusion_model,
        ref2va_diffusion_model=args.ref2va_diffusion_model,
        text_encoder=args.text_encoder,
        vae_model=args.vae_model,
        audio_vae_model=args.audio_vae_model,
        cuda_lib_dir=args.cuda_lib_dir,
        gpu_id=args.gpu_id,
        max_vram_gb=args.max_vram_gb,
        max_ram_gb=args.max_ram_gb,
        min_free_vram_mib=args.min_free_vram_mib,
        min_avail_ram_mb=args.min_avail_ram_mb,
        max_gpu_temp_c=args.max_gpu_temp,
        system_name=args.system_name,
        model_id=args.model_id,
        phase2_python=args.phase2_python,
        phase2_script=args.phase2_script,
        phase2_py_extra=args.phase2_py_extra,
        phase2_comfy_dir=args.phase2_comfy_dir,
    )


def _decode_b64_file(b64_str: str, dst: Path) -> str:
    raw = b64_str.split(",", 1)[-1] if b64_str.startswith("data:") else b64_str
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_bytes(base64.b64decode(raw))
    return str(dst)


def _attach_top_level_meta(payload: dict[str, Any]) -> dict[str, Any]:
    sub = payload.get("submission") or {}
    vmeta = sub.get("video_meta") or {}
    imeta = sub.get("infra_meta") or {}
    urls = payload.get("artifact_urls") or {}
    wall_s = float(payload.get("wall_seconds", imeta.get("wall_seconds", 0.0)))
    payload["output_path_or_url"] = urls.get("mp4") or sub.get("video_path") or ""
    payload["gpu_seconds"] = round(float(imeta.get("gpu_seconds", wall_s)), 2)
    payload["wall_seconds"] = round(wall_s, 2)
    payload["width"] = int(vmeta.get("width", 0))
    payload["height"] = int(vmeta.get("height", 0))
    payload["frames"] = int(vmeta.get("frames", 0))
    payload["model"] = str(imeta.get("model", ""))
    return payload


def _resolve_optional_media(
    data: dict[str, Any],
    run_dir: Path,
    path_keys: tuple[str, ...],
    b64_keys: tuple[str, ...],
    dst_name: str,
) -> str | None:
    for k in path_keys:
        if data.get(k):
            return str(data[k])
    for k in b64_keys:
        if data.get(k):
            return _decode_b64_file(str(data[k]), run_dir / dst_name)
    return None


def _build_phase2_env(cfg: RunnerConfig) -> dict[str, str]:
    env = os.environ.copy()
    env["CUDA_VISIBLE_DEVICES"] = str(cfg.gpu_id)
    prev_pp = env.get("PYTHONPATH", "")
    extra = expand_path(cfg.phase2_py_extra)
    env["PYTHONPATH"] = f"{extra}:{prev_pp}" if prev_pp else extra
    return env


def run_phase2_generation(cfg: RunnerConfig, mode: str, data: dict[str, Any], out_dir: Path) -> dict[str, Any]:
    """Run Phase 2 ComfyUI ControlNet / Inpainting worker subprocess on the configured GPU."""
    out_dir.mkdir(parents=True, exist_ok=True)
    task_id = str(data.get("task_id", "R3c_01"))
    if not re.match(r"^R(1|2|3[a-d])_[0-9]{2}$", task_id):
        task_id = "R3c_01"
    prompt = str(data["prompt"])
    turn_id = int(data.get("turn_id", 1))
    seed = int(data.get("seed", 42))
    width = int(data.get("width", 640))
    height = int(data.get("height", 384))
    frames = int(data.get("frames", 39))
    fps = int(data.get("fps", 24))
    steps = int(data.get("steps", 16))
    default_wf = "H5" if mode == "inpaint" else "H6"
    workflow = str(data.get("workflow", default_wf))
    dry_run = bool(data.get("dry_run", False))
    contact_sheet = bool(data.get("contact_sheet", True))

    control_video = _resolve_optional_media(
        data,
        out_dir,
        ("control_video", "canny_video", "depth_video", "gray_video"),
        ("control_video_b64", "canny_video_b64", "depth_video_b64", "gray_video_b64"),
        "control_video.mp4",
    )
    source_video = _resolve_optional_media(
        data,
        out_dir,
        ("source_video", "crop_video"),
        ("source_video_b64", "crop_video_b64"),
        "source_video.mp4",
    )
    mask_video = _resolve_optional_media(data, out_dir, ("mask_video",), ("mask_video_b64",), "mask_video.mp4")
    mask_image = _resolve_optional_media(data, out_dir, ("mask_image",), ("mask_image_b64",), "mask_image.png")
    raw_box = data.get("mask_box")
    mask_box: str | None = None
    if isinstance(raw_box, (list, tuple)):
        mask_box = ",".join(str(x) for x in raw_box)
    elif isinstance(raw_box, str) and raw_box.strip():
        mask_box = raw_box.strip()

    if mode == "controlnet" and not control_video:
        raise ValueError("controlnet/proxy_render requires control_video (or canny_video/depth_video/gray_video)")
    if mode == "inpaint":
        if not source_video:
            raise ValueError("inpaint requires source_video (or crop_video / *_b64)")
        if not (mask_video or mask_image or mask_box):
            raise ValueError("inpaint requires mask_video, mask_image, or mask_box")

    cmd = [
        expand_path(cfg.phase2_python),
        expand_path(cfg.phase2_script),
        "--mode",
        mode,
        "--prompt",
        prompt,
        "--out-dir",
        str(out_dir),
        "--comfy-dir",
        expand_path(cfg.phase2_comfy_dir),
        "--task-id",
        task_id,
        "--workflow",
        workflow,
        "--turn-id",
        str(turn_id),
        "--width",
        str(width),
        "--height",
        str(height),
        "--frames",
        str(frames),
        "--fps",
        str(fps),
        "--steps",
        str(steps),
        "--seed",
        str(seed),
        "--strength",
        str(float(data.get("strength", 1.0))),
        "--start-percent",
        str(float(data.get("start_percent", 0.0))),
        "--end-percent",
        str(float(data.get("end_percent", 1.0))),
        "--control-preprocess",
        str(data.get("control_preprocess", "none")),
    ]
    if control_video:
        cmd.extend(["--control-video", expand_path(control_video)])
    if source_video:
        cmd.extend(["--source-video", expand_path(source_video)])
    if mask_video:
        cmd.extend(["--mask-video", expand_path(mask_video)])
    if mask_image:
        cmd.extend(["--mask-image", expand_path(mask_image)])
    if mask_box:
        cmd.extend(["--mask-box", mask_box])
    if not contact_sheet:
        cmd.append("--no-contact-sheet")
    if dry_run:
        cmd.append("--dry-run")

    stem = f"{task_id}_turn{turn_id}_seed{seed}"
    log_path = out_dir / f"{stem}_phase2.log"
    mon_path = out_dir / f"{stem}_gpu_mon.log"

    if dry_run:
        proc = subprocess.run(cmd, env=_build_phase2_env(cfg), capture_output=True, text=True)
        if proc.returncode != 0:
            raise RuntimeError(f"phase2 dry-run failed ({proc.returncode}): {proc.stderr or proc.stdout}")
        parsed = _extract_phase2_result(proc.stdout)
        parsed["command"] = cmd
        return _attach_top_level_meta(parsed)

    preflight = preflight_gpu_check(cfg)
    t0 = time.monotonic()
    with GpuTelemetrySampler(cfg.gpu_id, mon_path) as sampler:
        proc = subprocess.run(cmd, env=_build_phase2_env(cfg), capture_output=True, text=True)
    wall_s = time.monotonic() - t0
    log_path.write_text(proc.stdout + "\n--- STDERR ---\n" + proc.stderr, encoding="utf-8")
    if proc.returncode != 0:
        raise RuntimeError(f"phase2 worker exited {proc.returncode}; see {log_path}")

    parsed = _extract_phase2_result(proc.stdout)
    parsed["wall_seconds"] = round(wall_s, 2)
    parsed["preflight"] = preflight
    parsed["telemetry"] = sampler.summary
    artifacts = parsed.setdefault("artifacts", {})
    artifacts["phase2_log"] = str(log_path)
    artifacts["gpu_mon_log"] = str(mon_path)
    return _attach_top_level_meta(parsed)


def _extract_phase2_result(stdout: str) -> dict[str, Any]:
    for line in reversed(stdout.splitlines()):
        if line.startswith("PHASE2_RESULT_JSON:"):
            return json.loads(line[len("PHASE2_RESULT_JSON:") :])
    raise RuntimeError("Missing PHASE2_RESULT_JSON output from h3_phase2_worker.py")


def serve_http(cfg: RunnerConfig, host: str, port: int, base_out_dir: Path, api_key: str | None = None) -> None:
    """Start a serialized single-GPU HTTP service for MiniMax-H3 T2V, I2V, FL2V, and Ref2VA."""
    gpu_lock = threading.Lock()
    expected_key = api_key if api_key is not None else os.environ.get("H3_API_KEY", "").strip()
    base_resolved = base_out_dir.resolve()
    base_resolved.mkdir(parents=True, exist_ok=True)

    class Handler(BaseHTTPRequestHandler):
        def _send_json(self, code: int, payload: dict[str, Any]) -> None:
            body = json.dumps(payload, indent=2, ensure_ascii=False).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def _check_auth(self) -> bool:
            if not expected_key:
                return True
            hdr = self.headers.get("Authorization", "")
            if hdr == f"Bearer {expected_key}":
                return True
            self._send_json(401, {"error": "unauthorized: invalid or missing Bearer token"})
            return False

        def do_GET(self) -> None:
            if self.path == "/health":
                try:
                    gpu = query_gpu_stats(cfg.gpu_id)
                except Exception as exc:
                    gpu = {"error": str(exc)}
                phase2_ready = (
                    Path(expand_path(cfg.phase2_python)).exists()
                    and Path(expand_path(cfg.phase2_script)).exists()
                    and Path(expand_path(cfg.phase2_comfy_dir)).exists()
                )
                self._send_json(
                    200,
                    {
                        "status": "ok",
                        "gpu_id": cfg.gpu_id,
                        "auth_required": bool(expected_key),
                        "busy": gpu_lock.locked(),
                        "gpu": gpu,
                        "sd_cli_exists": Path(expand_path(cfg.sd_cli_bin)).exists(),
                        "diffusion_model_exists": Path(expand_path(cfg.diffusion_model)).exists(),
                        "ref2va_model_exists": Path(expand_path(cfg.ref2va_diffusion_model)).exists(),
                        "phase2_ready": phase2_ready,
                        "endpoints": [
                            "/health",
                            "/v1/video/t2v",
                            "/v1/video/i2v",
                            "/v1/video/fl2v",
                            "/v1/video/ref2va",
                            "/v1/video/controlnet",
                            "/v1/video/proxy_render",
                            "/v1/video/inpaint",
                            "/v1/artifacts/<run_id>/<filename>",
                        ],
                        "config": asdict(cfg),
                    },
                )
                return

            if self.path.startswith("/v1/artifacts/"):
                if not self._check_auth():
                    return
                rel = self.path[len("/v1/artifacts/") :].lstrip("/")
                target = (base_resolved / rel).resolve()
                if not str(target).startswith(str(base_resolved)) or not target.is_file():
                    self._send_json(404, {"error": "artifact not found"})
                    return
                ctype, _ = mimetypes.guess_type(str(target))
                data = target.read_bytes()
                self.send_response(200)
                self.send_header("Content-Type", ctype or "application/octet-stream")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)
                return

            self._send_json(404, {"error": "not found"})

        def do_POST(self) -> None:
            phase1_paths = ("/v1/video/t2v", "/v1/video/i2v", "/v1/video/fl2v", "/v1/video/ref2va")
            phase2_paths = ("/v1/video/controlnet", "/v1/video/proxy_render", "/v1/video/inpaint")
            if self.path not in phase1_paths + phase2_paths:
                self._send_json(404, {"error": "not found"})
                return
            if not self._check_auth():
                return
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(length) if length > 0 else b"{}"
            try:
                data = json.loads(raw.decode("utf-8"))
                task_id = str(data.get("task_id", "R3d_02"))
                if not re.match(r"^R(1|2|3[a-d])_[0-9]{2}$", task_id):
                    task_id = "R3d_02"
                prompt = str(data["prompt"])
                run_id = f"{task_id}_{int(time.time() * 1000)}"
                run_dir = base_resolved / run_id

                if self.path in phase2_paths:
                    mode = "inpaint" if self.path.endswith("inpaint") else "controlnet"
                    with gpu_lock:
                        result = run_phase2_generation(cfg, mode, data, run_dir)
                else:
                    init_img = data.get("init_img")
                    end_img = data.get("end_img")
                    if not init_img and data.get("init_img_b64"):
                        init_img = _decode_b64_file(str(data["init_img_b64"]), run_dir / "init_img.png")
                    if not end_img and data.get("end_img_b64"):
                        end_img = _decode_b64_file(str(data["end_img_b64"]), run_dir / "end_img.png")
                    ref_images = [str(x) for x in (data.get("ref_images") or []) if x]
                    for idx, b64_item in enumerate(data.get("ref_images_b64") or []):
                        if b64_item:
                            ref_images.append(_decode_b64_file(str(b64_item), run_dir / f"ref_img_{idx}.png"))
                    ref_video = data.get("ref_video")
                    ref_audio = data.get("ref_audio")
                    is_ref2va = (
                        self.path.endswith("ref2va")
                        or bool(data.get("use_ref2va"))
                        or bool(ref_images)
                        or bool(ref_video)
                        or bool(ref_audio)
                    )
                    if is_ref2va and (init_img or end_img):
                        raise ValueError("MiniMax-H3 Ref2VA cannot be combined with init_img or end_img")
                    default_wf = (
                        "H2"
                        if is_ref2va
                        else ("H3" if (self.path.endswith("fl2v") or end_img) else ("H1" if (self.path.endswith("i2v") or init_img) else "D"))
                    )
                    req = GenerationRequest(
                        prompt=prompt,
                        out_dir=run_dir,
                        task_id=task_id,
                        workflow=str(data.get("workflow", default_wf)),
                        turn_id=int(data.get("turn_id", 1)),
                        width=int(data.get("width", 864)),
                        height=int(data.get("height", 480)),
                        frames=int(data.get("frames", 56)),
                        fps=int(data.get("fps", 24)),
                        steps=int(data.get("steps", 20)),
                        seed=int(data.get("seed", 42)),
                        init_img=init_img,
                        end_img=end_img,
                        ref_images=ref_images,
                        ref_video=str(ref_video) if ref_video else None,
                        ref_audio=str(ref_audio) if ref_audio else None,
                        use_ref2va=is_ref2va,
                        with_audio=bool(data.get("with_audio", True)),
                        contact_sheet=bool(data.get("contact_sheet", True)),
                        dry_run=bool(data.get("dry_run", False)),
                    )
                    with gpu_lock:
                        result = run_generation(cfg, req)
                if result.get("artifacts"):
                    result["run_id"] = run_id
                    if result.get("status") != "dry_run":
                        result["artifact_urls"] = {
                            k: f"/v1/artifacts/{run_id}/{Path(v).name}"
                            for k, v in result["artifacts"].items()
                            if v
                        }
                _attach_top_level_meta(result)
                self._send_json(200, result)
            except KeyError as exc:
                self._send_json(400, {"error": f"missing required field: {exc}"})
            except ValueError as exc:
                self._send_json(400, {"error": str(exc)})
            except Exception as exc:
                self._send_json(500, {"error": str(exc)})

        def log_message(self, fmt: str, *args: Any) -> None:
            return

    server = ThreadingHTTPServer((host, port), Handler)
    auth_state = "enabled" if expected_key else "disabled"
    print(f"Serving MiniMax-H3 runner on http://{host}:{port} (GPU {cfg.gpu_id}, auth={auth_state})")
    server.serve_forever()


def main() -> int:
    parser = argparse.ArgumentParser(description="MiniMax-H3 sd.cpp runner for CodeDiT-Bench")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_gen = sub.add_parser("generate", help="Run a single T2V/I2V/FL2V/Ref2VA generation")
    _add_common_cfg_args(p_gen)
    p_gen.add_argument("--task-json", type=Path, help="Load instruction from benchmark task JSON")
    p_gen.add_argument("--task-id", default="R3d_02")
    p_gen.add_argument("--workflow", default="D", choices=["C", "D", "H1", "H2", "H3", "H4", "H5", "H6"])
    p_gen.add_argument("--turn-id", type=int, default=1)
    p_gen.add_argument("--prompt", help="Explicit prompt string (overrides --task-json)")
    p_gen.add_argument("--out-dir", type=Path, required=True)
    p_gen.add_argument("-W", "--width", type=int, default=640)
    p_gen.add_argument("-H", "--height", type=int, default=384)
    p_gen.add_argument("--frames", type=int, default=33)
    p_gen.add_argument("--fps", type=int, default=24)
    p_gen.add_argument("--steps", type=int, default=12)
    p_gen.add_argument("--seed", type=int, default=42)
    p_gen.add_argument("--init-img", default=None)
    p_gen.add_argument("--end-img", default=None)
    p_gen.add_argument("-r", "--ref-image", action="append", default=[], dest="ref_images")
    p_gen.add_argument("--ref-video", default=None)
    p_gen.add_argument("--ref-audio", default=None)
    p_gen.add_argument("--use-ref2va", action="store_true")
    p_gen.add_argument("--no-audio", action="store_true")
    p_gen.add_argument("--no-contact-sheet", action="store_true")
    p_gen.add_argument("--dry-run", action="store_true")

    p_srv = sub.add_parser(
        "serve",
        help="Start HTTP server exposing /health, /v1/video/{t2v,i2v,fl2v,ref2va}, /v1/artifacts",
    )
    _add_common_cfg_args(p_srv)
    p_srv.add_argument("--host", default="127.0.0.1")
    p_srv.add_argument("--port", type=int, default=18090)
    p_srv.add_argument("--out-dir", type=Path, default=Path("/tmp/h3_server_runs"))
    p_srv.add_argument("--api-key", default=None, help="Optional Bearer token (else env H3_API_KEY)")

    args = parser.parse_args()
    cfg = _cfg_from_args(args)

    if args.cmd == "serve":
        serve_http(cfg, args.host, args.port, args.out_dir, api_key=args.api_key)
        return 0

    task_id = args.task_id
    prompt = args.prompt
    if args.task_json is not None:
        loaded_tid, loaded_prompt, _, _, _ = load_task_prompt(args.task_json, args.turn_id)
        task_id = loaded_tid
        if not prompt:
            prompt = loaded_prompt
    if not prompt:
        parser.error("Either --prompt or --task-json must be provided")

    req = GenerationRequest(
        prompt=prompt,
        out_dir=args.out_dir,
        task_id=task_id,
        workflow=args.workflow,
        turn_id=args.turn_id,
        width=args.width,
        height=args.height,
        frames=args.frames,
        fps=args.fps,
        steps=args.steps,
        seed=args.seed,
        init_img=args.init_img,
        end_img=args.end_img,
        ref_images=args.ref_images,
        ref_video=args.ref_video,
        ref_audio=args.ref_audio,
        use_ref2va=args.use_ref2va,
        with_audio=not args.no_audio,
        contact_sheet=not args.no_contact_sheet,
        dry_run=args.dry_run,
    )
    res = run_generation(cfg, req)
    print(json.dumps(res, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
