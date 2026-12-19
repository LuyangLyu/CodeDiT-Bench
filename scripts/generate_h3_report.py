#!/usr/bin/env python3
"""Deterministic Markdown report generator for MiniMax-H3 CodeDiT-Bench runs.

Strictly derives every metric, count, and file link from real `results.json`
(`schema/eval_report.schema.json`), optional hardware telemetry JSON/JSONL,
and task metadata (`tasks/v1`). Zero speculative or fabricated numbers.
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parent.parent

REGIME_LABELS = {
    "R1_pure_code": "R1_pure_code（Pure-Code 优势）",
    "R2_pure_dit": "R2_pure_dit（Pure-DiT 优势）",
    "R3_hybrid": "R3_hybrid（Code+DiT 混合边界）",
}

SUBTASK_ORDER = [
    "R1a_stem_derivation",
    "R1b_data_infographic",
    "R1c_ui_motion_graphics",
    "R1d_cad_kinematics",
    "R2a_human_acting",
    "R2b_organic_fluid_nature",
    "R2c_cinematic_vfx",
    "R3a_weak_layer",
    "R3b_keyframe_interp",
    "R3c_local_coupled_edit",
    "R3d_global_3d_physics",
]


def _fmt(val: Any, digits: int = 4, pct: bool = False, fallback: str = "N/A") -> str:
    if val is None:
        return fallback
    if isinstance(val, bool):
        return "✓" if val else "✗"
    if isinstance(val, (int, float)):
        return f"{val * 100:.1f}%" if pct else f"{val:.{digits}f}".rstrip("0").rstrip(".") if digits == 4 else f"{val:.{digits}f}"
    return str(val)


def _fmt_rate(val: float | None) -> str:
    return f"{val * 100:.1f}%" if val is not None else "Pending / N/A"


def _load_telemetry(path: Path | None) -> list[dict[str, Any]]:
    if path is None or not path.exists():
        return []
    raw = path.read_text(encoding="utf-8").strip()
    if not raw:
        return []
    if path.suffix == ".jsonl" or raw.startswith("{"):
        rows: list[dict[str, Any]] = []
        for line in raw.splitlines():
            line = line.strip()
            if line:
                rows.append(json.loads(line))
        return rows
    data = json.loads(raw)
    return data if isinstance(data, list) else []


def _load_tasks(tasks_dir: Path) -> dict[str, dict[str, Any]]:
    tasks: dict[str, dict[str, Any]] = {}
    for p in sorted(tasks_dir.glob("R*.json")):
        obj = json.loads(p.read_text(encoding="utf-8"))
        tasks[obj["task_id"]] = obj
    return tasks


def _link_target(p: Path, out_path: Path, relative: bool = True) -> str:
    if relative:
        try:
            return os.path.relpath(p.resolve(), out_path.resolve().parent).replace("\\", "/")
        except ValueError:
            pass
    return "file:///" + str(p.resolve()).replace("\\", "/")


def _mean(vals: list[float]) -> float | None:
    return float(np.mean(vals)) if vals else None


def _constraint_summary_line(val: dict[str, Any]) -> str:
    parts = [f"status={val.get('status')}"]
    for k in (
        "mean_cer",
        "target_hit_rate",
        "detection_rate",
        "gt_shape_rmse_norm",
        "apex_range_ratio_meas",
        "apex_range_ratio_gt",
        "acceleration_meas",
        "acceleration_gt",
        "period_meas",
        "period_gt",
        "rebound_ratio_meas",
        "rebound_ratio_gt",
        "rel_err",
        "outside_mask_psnr",
        "outside_mask_ucr",
        "cumulative_psnr",
        "cumulative_ucr",
        "cum_outside_psnr",
        "cum_outside_ucr",
    ):
        if k in val and val[k] is not None:
            parts.append(f"{k}={val[k]}")
    return ", ".join(parts)


def generate_report(
    results_path: Path,
    telemetry_path: Path | None,
    tasks_dir: Path,
    contacts_dir: Path | None,
    out_path: Path,
) -> str:
    rep = json.loads(results_path.read_text(encoding="utf-8"))
    tasks = _load_tasks(tasks_dir)
    tel_rows = _load_telemetry(telemetry_path)
    cp_path = tasks_dir / "contrast_pairs.json"
    contrast_pairs = json.loads(cp_path.read_text(encoding="utf-8")).get("pairs", []) if cp_path.exists() else []

    results = rep.get("results", [])
    n_records = len(results)
    unique_tasks = sorted({r["task_id"] for r in results})
    total_split_tasks = len(tasks)
    total_split_turns = sum(len(t.get("turns", [])) for t in tasks.values())

    # Video metadata summary
    resolutions = sorted({f"{r['video_meta']['width']}×{r['video_meta']['height']}" for r in results if r.get("video_meta")})
    frame_counts = sorted({r["video_meta"]["frames"] for r in results if r.get("video_meta")})
    fps_vals = sorted({r["video_meta"]["fps"] for r in results if r.get("video_meta")})

    # VLM status breakdown
    vlm_ok = sum(1 for r in results if r.get("vlm_judge", {}).get("status") == "ok")
    vlm_pending = n_records - vlm_ok

    # Signal stats grouped by regime & subtask
    by_regime: dict[str, list[dict[str, Any]]] = {}
    by_subtask: dict[str, list[dict[str, Any]]] = {}
    by_task_turn1: dict[str, dict[str, Any]] = {}
    for r in results:
        by_regime.setdefault(r["regime"], []).append(r)
        by_subtask.setdefault(r["subtask"], []).append(r)
        if r["turn_id"] == 1:
            by_task_turn1[r["task_id"]] = r

    lines: list[str] = [
        f"# Pure-DiT（{rep.get('system_id', 'MiniMax-H3')}）CodeDiT-Bench 实测评测报告",
        "",
        "> **证据来源说明**：本报告由 `scripts/generate_h3_report.py` 严格依据真实评测输出 `"
        f"{results_path.name}` 生成。所有通过率、误差与硬件指标均来自真实推理与评测 JSON；"
        "未启用 VLM Judge 的条目明确标为 `Pending`。",
        "",
        "---",
        "",
        "## 1. 评测范围与运行规格汇总",
        "",
        "| 项目 | 实测值 |",
        "|---|---|",
        f"| **评测系统 ID** | `{rep.get('system_id', 'MiniMax-H3')}` |",
        f"| **目标题库目录** | `{tasks_dir.name}`（题库共 {total_split_tasks} 题 / {total_split_turns} 轮） |",
        f"| **实际完成覆盖** | **{len(unique_tasks)} / {total_split_tasks} 题**（共 **{n_records}** 条视频记录） |",
        f"| **视频规格（实测）** | 分辨率 `{' / '.join(resolutions) or 'N/A'}` · 帧数 `{frame_counts}` · 帧率 `{fps_vals}` |",
        f"| **Track-2 VLM 状态** | 已评分 `{vlm_ok}` 条 · Pending `{vlm_pending}` 条 |",
        f"| **结果源文件** | [{results_path.name}]({_link_target(results_path, out_path)}) |",
        "",
    ]

    if tel_rows:
        walls = [float(x["wall_seconds"]) for x in tel_rows if "wall_seconds" in x]
        vrams = [float(x["telemetry"]["max_vram_used_mib"]) for x in tel_rows if x.get("telemetry", {}).get("max_vram_used_mib")]
        temps = [float(x["telemetry"]["max_temp_c"]) for x in tel_rows if x.get("telemetry", {}).get("max_temp_c")]
        rams = [float(x["telemetry"]["max_ram_used_mb"]) for x in tel_rows if x.get("telemetry", {}).get("max_ram_used_mb")]
        lines.extend([
            "## 2. 硬件遥测统计（实测记录）",
            "",
            "| 统计项 | 样本数 | 均值 | 峰值 / 总计 |",
            "|---|---:|---:|---:|",
            f"| 单条生成耗时 (s) | {len(walls)} | {_fmt(_mean(walls), 2)} | 合计 {sum(walls)/3600:.2f} h (max {_fmt(max(walls) if walls else None, 2)}s) |",
            f"| GPU 峰值显存 (MiB) | {len(vrams)} | {_fmt(_mean(vrams), 0)} | {_fmt(max(vrams) if vrams else None, 0)} |",
            f"| GPU 峰值温度 (°C) | {len(temps)} | {_fmt(_mean(temps), 1)} | {_fmt(max(temps) if temps else None, 0)} |",
            f"| 主机 RAM 占用 (MB) | {len(rams)} | {_fmt(_mean(rams), 0)} | {_fmt(max(rams) if rams else None, 0)} |",
            "",
        ])

    # Regime summary
    lines.extend([
        "## 3. 分范式与分子类定量成绩矩阵",
        "",
        "### 3.1 三大范式对比 (`regime_summary`)",
        "",
        "| 范式 | 视频数 | Track-1 有效题数 | Track-1 平均通过率 | Accuracy-Aware 分 | Joint Pass 率 | 时序闪烁 L1 (↓) | 运动平滑度 (↑) | 动态像素比 |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ])
    for reg_key, reg_val in sorted(rep.get("regime_summary", {}).items()):
        items = by_regime.get(reg_key, [])
        fl = _mean([x["signal_diagnostics"]["temporal_flicker_l1"] for x in items if "signal_diagnostics" in x])
        ms = _mean([x["signal_diagnostics"]["motion_smoothness"] for x in items if "signal_diagnostics" in x])
        dp = _mean([x["signal_diagnostics"]["dynamic_pixel_fraction"] for x in items if "signal_diagnostics" in x])
        lines.append(
            f"| {REGIME_LABELS.get(reg_key, reg_key)} | {reg_val['n_records']} | {reg_val['n_track1_scored']} | "
            f"{_fmt_rate(reg_val.get('mean_track1_pass_rate'))} | {_fmt(reg_val.get('mean_accuracy_aware_score'), 4, fallback='Pending')} | "
            f"{_fmt_rate(reg_val.get('joint_pass_rate'))} | {_fmt(fl, 4)} | {_fmt(ms, 4)} | {_fmt(dp, 4)} |"
        )

    lines.extend([
        "",
        "### 3.2 11 个正交子类明细 (`subtask_summary`)",
        "",
        "| 子类 | 视频数 | Track-1 有效数 | Track-1 通过率 | 时序闪烁 L1 (↓) | 运动平滑度 (↑) | 动态像素比 |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ])
    sub_sum = rep.get("subtask_summary", {})
    ordered_subs = [s for s in SUBTASK_ORDER if s in sub_sum] + [s for s in sorted(sub_sum) if s not in SUBTASK_ORDER]
    for sk in ordered_subs:
        sv = sub_sum[sk]
        items = by_subtask.get(sk, [])
        fl = _mean([x["signal_diagnostics"]["temporal_flicker_l1"] for x in items if "signal_diagnostics" in x])
        ms = _mean([x["signal_diagnostics"]["motion_smoothness"] for x in items if "signal_diagnostics" in x])
        dp = _mean([x["signal_diagnostics"]["dynamic_pixel_fraction"] for x in items if "signal_diagnostics" in x])
        lines.append(
            f"| `{sk}` | {sv['n_records']} | {sv['n_track1_scored']} | "
            f"{_fmt_rate(sv.get('mean_track1_pass_rate'))} | {_fmt(fl, 4)} | {_fmt(ms, 4)} | {_fmt(dp, 4)} |"
        )

    # Track-1 Verifier Breakdown
    ocr_rows: list[str] = []
    phys_rows: list[str] = []
    pres_rows: list[str] = []
    ocr_cers: list[float] = []
    ocr_passes: list[bool] = []
    phys_passes: list[bool] = []
    pres_passes: list[bool] = []

    for r in results:
        tid = r["task_id"]
        turn_id = r["turn_id"]
        t_obj = tasks.get(tid, {})
        has_phys = "physics_ref" in t_obj
        for cid, cval in sorted(r.get("constraints", {}).items()):
            st = cval.get("status", "")
            if "mean_cer" in cval or st == "skipped_no_ocr_backend":
                passed = cval.get("passed")
                if isinstance(passed, bool):
                    ocr_passes.append(passed)
                if cval.get("mean_cer") is not None:
                    ocr_cers.append(float(cval["mean_cer"]))
                ocr_rows.append(
                    f"| `{tid}` (t{turn_id}) | `{cid}` | `{st}` | {_fmt(cval.get('mean_cer'), 4)} | "
                    f"{_fmt(cval.get('target_hit_rate'), 2, pct=True)} | {_fmt(passed)} |"
                )
            elif "outside_mask_psnr" in cval or "cumulative_psnr" in cval or "cum_outside_psnr" in cval:
                passed = cval.get("passed")
                if isinstance(passed, bool):
                    pres_passes.append(passed)
                cum_p = cval.get("cumulative_psnr") if cval.get("cumulative_psnr") is not None else cval.get("cum_outside_psnr")
                cum_u = cval.get("cumulative_ucr") if cval.get("cumulative_ucr") is not None else cval.get("cum_outside_ucr")
                pres_rows.append(
                    f"| `{tid}` (t{turn_id}) | `{cid}` | {_fmt(cval.get('outside_mask_psnr'), 2)} dB | "
                    f"{_fmt(cval.get('outside_mask_ucr'), 4)} | {_fmt(cum_p, 2)} dB | "
                    f"{_fmt(cum_u, 4)} | {_fmt(passed)} |"
                )
            elif has_phys and cid == "c1":
                passed = cval.get("passed")
                if isinstance(passed, bool):
                    phys_passes.append(passed)
                phys_rows.append(
                    f"| `{tid}` (`{t_obj['physics_ref']['model']}`) | `{cid}` | `{_constraint_summary_line(cval)}` | {_fmt(passed)} |"
                )

    lines.extend([
        "",
        "## 4. Track-1 客观确定性验证器分类拆解",
        "",
        f"### 4.1 文本与公式 OCR（`rapidocr_onnxruntime`，有效评测 {len(ocr_passes)} 项，"
        f"通过率 {_fmt_rate(_mean([float(x) for x in ocr_passes]))}，平均 CER {_fmt(_mean(ocr_cers), 4)}）",
        "",
    ])
    if ocr_rows:
        lines.extend([
            "| Task (Turn) | Constraint | 状态 | Mean CER (↓) | 目标命中率 | 通过 |",
            "|---|---|---|---:|---:|:---:|",
            *ocr_rows,
            "",
        ])
    else:
        lines.append("*暂无 OCR 约束评测记录。*\n")

    lines.extend([
        f"### 4.2 定量物理解析 / RK4 真值验证（共 {len(phys_rows)} 项，"
        f"通过率 {_fmt_rate(_mean([float(x) for x in phys_passes]))}）",
        "",
    ])
    if phys_rows:
        lines.extend([
            "| Task (物理模型) | Constraint | 实测与真值对比 | 通过 |",
            "|---|---|---|:---:|",
            *phys_rows,
            "",
        ])
    else:
        lines.append("*暂无物理真值评测记录。*\n")

    lines.extend([
        f"### 4.3 多轮局部防漂移（Turn 1→2 及 Turn 1→3 累积，共 {len(pres_rows)} 项，"
        f"通过率 {_fmt_rate(_mean([float(x) for x in pres_passes]))}）",
        "",
    ])
    if pres_rows:
        lines.extend([
            "| Task (Turn) | Constraint | 相邻 PSNR | 相邻 UCR | Turn1→3 累积 PSNR | Turn1→3 累积 UCR | 通过 |",
            "|---|---|---:|---:|---:|---:|:---:|",
            *pres_rows,
            "",
        ])
    else:
        lines.append("*暂无多轮局部编辑评测记录（如仅跑 Turn 1 时此项为空）。*\n")

    if contrast_pairs:
        lines.extend([
            "## 5. 极小对比反例表现（Contrast Flip Pairs）",
            "",
            "| Pair ID | Task A (Track-1 / Flicker) | Task B (Track-1 / Flicker) | 翻转轴 |",
            "|---|---|---|---|",
        ])
        for cp in contrast_pairs:
            ra = by_task_turn1.get(cp["task_a"])
            rb = by_task_turn1.get(cp["task_b"])
            sa = (
                f"`{cp['task_a']}` (T1={_fmt_rate(ra.get('track1_pass_rate'))}, "
                f"FL={_fmt(ra['signal_diagnostics']['temporal_flicker_l1'], 4)})"
                if ra
                else f"`{cp['task_a']}` (未跑)"
            )
            sb = (
                f"`{cp['task_b']}` (T1={_fmt_rate(rb.get('track1_pass_rate'))}, "
                f"FL={_fmt(rb['signal_diagnostics']['temporal_flicker_l1'], 4)})"
                if rb
                else f"`{cp['task_b']}` (未跑)"
            )
            lines.append(f"| `{cp['pair_id']}` | {sa} | {sb} | {cp['flip_axis']} |")
        lines.append("")

    # Visual contact sheet showcase (pick up to 2 per regime)
    if contacts_dir is not None and contacts_dir.exists():
        lines.extend(["## 6. 关键帧接触表抽样可视化", ""])
        shown = 0
        for r in results:
            tid = r["task_id"]
            turn_id = r["turn_id"]
            wf = r.get("workflow", "D")
            sheet = contacts_dir / f"{tid}_t{turn_id}_{wf}.png"
            if not sheet.exists():
                continue
            if shown >= 12 and tid not in ("R1_01", "R2_01", "R3a_02", "R3b_05", "R3c_01", "R3d_02"):
                continue
            shown += 1
            t1_str = _fmt_rate(r.get("track1_pass_rate"))
            lines.extend([
                f"### `{tid}` (Turn {turn_id}, `{r['subtask']}`, Track-1: `{t1_str}`)",
                f"![{tid} 接触表]({_link_target(sheet, out_path)})",
                "",
            ])

    text = "\n".join(lines).rstrip() + "\n"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(text, encoding="utf-8")
    return text


def main() -> int:
    ap = argparse.ArgumentParser(description="Generate H3 evaluation report strictly from results.json")
    ap.add_argument("--results", type=Path, required=True)
    ap.add_argument("--telemetry", type=Path, default=None)
    ap.add_argument("--tasks-dir", type=Path, default=ROOT / "tasks" / "v1")
    ap.add_argument("--contacts-dir", type=Path, default=None)
    ap.add_argument("--out", type=Path, default=ROOT / "docs" / "H3_BENCH_EVAL_REPORT.md")
    args = ap.parse_args()

    contacts_dir = args.contacts_dir
    if contacts_dir is None:
        candidate = args.results.parent / "contacts"
        contacts_dir = candidate if candidate.exists() else None

    generate_report(args.results, args.telemetry, args.tasks_dir, contacts_dir, args.out)
    print(f"Wrote {args.out} ({args.out.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
