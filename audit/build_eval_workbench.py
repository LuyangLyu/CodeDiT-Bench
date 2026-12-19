#!/usr/bin/env python3
"""Build a self-contained, external-browser-compatible Interactive Evaluation Workbench (`audit/eval_workbench.html`).

Combines:
  1. 4-Layer Scoring Architecture Overview + 2D Controllability x Realism Pareto Plot + Live BT-Elo Leaderboard
  2. Blind Position-Swapped Pairwise Arena (with 1:1 ROI zoom toggle, Track-1 Evidence Card, 3-axis voting & instant JS BT-MLE Elo)
  3. Full v1 Core 60-Task (76-Turn) MiniMax-H3 Pure-DiT Scoreboard (with real Turn 1->3 drift & atomic rubrics)
  4. Human Calibration JSON Export (`pairwise_human_votes.json` & `pointwise_human_rubrics.json`)
"""
from __future__ import annotations

import base64
import io
import json
import sys
from pathlib import Path
from typing import Any

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from eval import pairwise_elo  # noqa: E402


def _b64_img(path: Path, max_w: int = 1120, as_jpeg: bool = True) -> str:
    if not path.exists():
        return ""
    if not as_jpeg:
        return "data:image/png;base64," + base64.b64encode(path.read_bytes()).decode("ascii")
    im = Image.open(path).convert("RGB")
    if im.width > max_w:
        nh = max(2, int(round(im.height * (max_w / im.width))))
        im = im.resize((max_w, nh), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, format="JPEG", quality=86, optimize=True)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def _load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def _load_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    return [json.loads(ln) for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip()]


def build_workbench(out_html: Path) -> Path:
    tasks_dir = ROOT / "tasks" / "v1"
    tasks = {p.stem: _load_json(p) for p in sorted(tasks_dir.glob("R*.json"))}
    zh_all = _load_json(ROOT / "audit" / "zh_translations.json").get("tasks", {})

    h3_rep = _load_json(ROOT / "docs" / "h3_full_v1" / "results.json")
    h3_tel = _load_jsonl(ROOT / "docs" / "h3_full_v1" / "telemetry.jsonl")
    tel_map = {(r.get("task_id"), int(r.get("turn_id", 1))): r for r in h3_tel}

    # Embed 60-task records + contact sheets (compact JPEG thumbnails so HTML stays < 6 MB)
    contacts_dir = ROOT / "docs" / "h3_full_v1" / "contacts"
    v1_records: list[dict[str, Any]] = []
    for rec in h3_rep.get("results", []):
        tid, turn_id = rec["task_id"], int(rec["turn_id"])
        t_obj = tasks.get(tid, {})
        turn_obj = next((tr for tr in t_obj.get("turns", []) if int(tr["turn_id"]) == turn_id), {})
        zh_t = zh_all.get(tid, {})
        zh_turn = zh_t.get("turns", {}).get(str(turn_id), {})
        sheet_p = contacts_dir / f"{tid}_t{turn_id}_{rec.get('workflow', 'D')}.png"
        t_tel = tel_map.get((tid, turn_id), {})
        rubrics = [
            {
                "id": rb["id"],
                "dimension": rb["dimension"],
                "question": rb["question"],
                "question_zh": zh_turn.get("rubrics", {}).get(rb["id"], ""),
            }
            for rb in turn_obj.get("rubrics", [])
        ]
        v1_records.append({
            "key": f"{tid}_t{turn_id}",
            "task_id": tid,
            "turn_id": turn_id,
            "regime": rec["regime"],
            "subtask": rec["subtask"],
            "workflow": rec["workflow"],
            "title": t_obj.get("title", tid),
            "title_zh": zh_t.get("title", ""),
            "instruction": turn_obj.get("instruction", ""),
            "instruction_zh": zh_turn.get("instruction", ""),
            "track1_pass_rate": rec.get("track1_pass_rate"),
            "constraints": rec.get("constraints", {}),
            "signal": rec.get("signal_diagnostics", {}),
            "wall_s": t_tel.get("wall_seconds"),
            "vram_mib": t_tel.get("telemetry", {}).get("max_vram_used_mib"),
            "temp_c": t_tel.get("telemetry", {}).get("max_temp_c"),
            "rubrics": rubrics,
            "sheet_b64": _b64_img(sheet_p, max_w=960, as_jpeg=True),
        })

    # Collect Pairwise Arena items: (1) REAL MiniMax-H3 comparisons, (2) Synthetic Physics Diagnostic comparisons
    arena_items: list[dict[str, Any]] = []
    real_arena = _load_json(ROOT / "audit" / "real_samples_eval" / "arena" / "arena_results.json")
    for p in real_arena.get("pairs", []):
        tid, turn_id = p["task_id"], int(p["turn_id"])
        # Skip R3c_01 t1 since both systems intentionally share identical Turn 1 baseline mp4
        if tid == "R3c_01" and turn_id == 1:
            continue
        t_obj = tasks.get(tid, {})
        turn_obj = next((tr for tr in t_obj.get("turns", []) if int(tr["turn_id"]) == turn_id), {})
        zh_t = zh_all.get(tid, {})
        zh_turn = zh_t.get("turns", {}).get(str(turn_id), {})
        arena_items.append({
            "pair_key": p["pair_key"],
            "source_kind": "REAL MiniMax-H3",
            "is_synthetic": False,
            "task_id": tid,
            "turn_id": turn_id,
            "regime": p["regime"],
            "subtask": p["subtask"],
            "title": t_obj.get("title", tid),
            "title_zh": zh_t.get("title", ""),
            "instruction_zh": zh_turn.get("instruction", turn_obj.get("instruction", "")),
            "system_a": p["system_a"],
            "system_b": p["system_b"],
            "evidence_a": p.get("evidence_a", []),
            "evidence_b": p.get("evidence_b", []),
            "plate_ab_b64": _b64_img(Path(p["plate_ab"]), max_w=1140, as_jpeg=True),
            "plate_ba_b64": _b64_img(Path(p["plate_ba"]), max_w=1140, as_jpeg=True),
        })

    diag_arena = _load_json(ROOT / "audit" / "diag_validation" / "arena" / "arena_results.json")
    for p in diag_arena.get("pairs", []):
        tid, turn_id = p["task_id"], int(p["turn_id"])
        # Pick 3 crisp synthetic diagnostic showcases (R3d_02 projectile + R3c_05 Turn 3) to keep HTML light
        if (tid, turn_id) not in (("R3d_02", 1), ("R3c_05", 3)):
            continue
        t_obj = tasks.get(tid, {})
        turn_obj = next((tr for tr in t_obj.get("turns", []) if int(tr["turn_id"]) == turn_id), {})
        zh_t = zh_all.get(tid, {})
        zh_turn = zh_t.get("turns", {}).get(str(turn_id), {})
        arena_items.append({
            "pair_key": p["pair_key"],
            "source_kind": "Synthetic Physics Diagnostic",
            "is_synthetic": True,
            "task_id": tid,
            "turn_id": turn_id,
            "regime": p["regime"],
            "subtask": p["subtask"],
            "title": t_obj.get("title", tid),
            "title_zh": zh_t.get("title", ""),
            "instruction_zh": zh_turn.get("instruction", turn_obj.get("instruction", "")),
            "system_a": p["system_a"],
            "system_b": p["system_b"],
            "evidence_a": p.get("evidence_a", []),
            "evidence_b": p.get("evidence_b", []),
            "plate_ab_b64": _b64_img(Path(p["plate_ab"]), max_w=1140, as_jpeg=True),
            "plate_ba_b64": _b64_img(Path(p["plate_ba"]), max_w=1140, as_jpeg=True),
        })

    # Add standalone real ROI zoom showcases for R3a_01 (Espresso + HUD) and R1_01 (Fourier)
    roi_showcases = []
    for tid, wf, label in [
        ("R3a_01", "D", "R3a_01 (Espresso + HUD Temporal Order)"),
        ("R1_01", "D", "R1_01 (Fourier Formulas OCR)"),
        ("R2_01", "D", "R2_01 (Chef Wok Flames Pure-DiT)"),
    ]:
        rp = ROOT / "audit" / "real_samples_eval" / "reports" / "MiniMax_H3_PureDiT" / "contacts" / f"{tid}_t1_{wf}_roi.png"
        if rp.exists():
            roi_showcases.append({"task_id": tid, "label": label, "img_b64": _b64_img(rp, max_w=1080, as_jpeg=True)})

    # Summary stats strictly derived from real v1 results.json
    reg_sum = h3_rep.get("regime_summary", {})
    sub_sum = h3_rep.get("subtask_summary", {})
    calib_ids = [t["task_id"] for t in _load_json(ROOT / "audit" / "calibration_split_24tasks.json").get("tasks", [])]

    data_blob = json.dumps(
        {
            "regime_summary": reg_sum,
            "subtask_summary": sub_sum,
            "v1_records": v1_records,
            "arena_items": arena_items,
            "roi_showcases": roi_showcases,
            "calib_ids": calib_ids,
        },
        ensure_ascii=False,
    )

    html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>CodeDiT-Bench v2 · 评测与人类校准工作台</title>
<style>
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Microsoft YaHei", sans-serif;
    background: var(--background);
    color: var(--foreground);
    line-height: 1.5;
  }}
  .wrap {{ max-width: 1320px; margin: 0 auto; padding: 20px 24px 48px; }}
  .topbar {{
    display: flex; flex-wrap: wrap; gap: 14px; align-items: center; justify-content: space-between;
    padding-bottom: 16px; border-bottom: 1px solid var(--border); margin-bottom: 18px;
  }}
  .brand h1 {{ margin: 0; font-size: 22px; font-weight: 700; letter-spacing: -0.02em; }}
  .brand p {{ margin: 4px 0 0; font-size: 13px; color: var(--muted-foreground); }}
  .tabs {{ display: flex; flex-wrap: wrap; gap: 8px; }}
  .tab {{
    padding: 8px 14px; border-radius: 9px; border: 1px solid var(--border);
    background: var(--card); color: var(--foreground); cursor: pointer; font-size: 13px; font-weight: 600;
    transition: all 0.15s ease;
  }}
  .tab.active {{ background: var(--primary); color: var(--primary-foreground); border-color: var(--primary); }}
  .pane {{ display: none; }}
  .pane.active {{ display: block; }}
  .grid4 {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 12px; margin-bottom: 18px; }}
  .grid2 {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(460px, 1fr)); gap: 16px; margin-bottom: 18px; }}
  .card {{
    background: var(--card); border: 1px solid var(--border); border-radius: 12px; padding: 16px;
    box-shadow: 0 1px 3px rgba(0,0,0,0.06);
  }}
  .kpi-title {{ font-size: 12px; color: var(--muted-foreground); text-transform: uppercase; letter-spacing: 0.04em; }}
  .kpi-val {{ font-size: 26px; font-weight: 700; margin: 4px 0; }}
  .kpi-sub {{ font-size: 12px; color: var(--muted-foreground); }}
  .badge {{
    display: inline-block; padding: 2px 8px; border-radius: 999px; font-size: 11px; font-weight: 600;
    border: 1px solid var(--border); background: var(--secondary); color: var(--secondary-foreground);
  }}
  .badge.ok {{ background: rgba(16,185,129,0.14); color: var(--success); border-color: rgba(16,185,129,0.35); }}
  .badge.fail {{ background: rgba(239,68,68,0.14); color: var(--error); border-color: rgba(239,68,68,0.35); }}
  .badge.warn {{ background: rgba(245,158,11,0.14); color: var(--warning); border-color: rgba(245,158,11,0.35); }}
  .badge.primary {{ background: rgba(59,130,246,0.14); color: var(--primary); border-color: rgba(59,130,246,0.35); }}
  table {{ width: 100%; border-collapse: collapse; font-size: 13px; }}
  th, td {{ padding: 9px 10px; border-bottom: 1px solid var(--border); text-align: left; vertical-align: middle; }}
  th {{ font-size: 12px; color: var(--muted-foreground); font-weight: 600; }}
  tr:hover td {{ background: var(--accent); }}
  .btn {{
    padding: 7px 13px; border-radius: 8px; border: 1px solid var(--border); background: var(--secondary);
    color: var(--secondary-foreground); cursor: pointer; font-size: 12px; font-weight: 600;
  }}
  .btn.primary {{ background: var(--primary); color: var(--primary-foreground); border-color: var(--primary); }}
  .btn.chosen {{ outline: 2px solid var(--primary); background: var(--primary); color: var(--primary-foreground); }}
  .controls {{ display: flex; flex-wrap: wrap; gap: 10px; align-items: center; margin-bottom: 14px; }}
  input, select {{
    padding: 7px 11px; border-radius: 8px; border: 1px solid var(--border);
    background: var(--background); color: var(--foreground); font-size: 13px;
  }}
  .plate-img {{ width: 100%; border-radius: 10px; border: 1px solid var(--border); display: block; }}
  .vote-row {{ display: flex; flex-wrap: wrap; gap: 14px; align-items: center; margin-top: 12px; padding-top: 12px; border-top: 1px solid var(--border); }}
  .vote-group {{ display: flex; align-items: center; gap: 6px; }}
  .vote-label {{ font-size: 12px; font-weight: 600; color: var(--muted-foreground); min-width: 78px; }}
  .evidence-box {{
    margin-top: 10px; padding: 10px 12px; border-radius: 8px; background: var(--secondary);
    font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; font-size: 12px;
  }}
  .rubric-item {{
    display: flex; align-items: center; justify-content: space-between; gap: 10px;
    padding: 6px 0; border-bottom: 1px dashed var(--border); font-size: 13px;
  }}
  details > summary {{ cursor: pointer; font-weight: 600; font-size: 13px; color: var(--primary); }}
  svg.pareto {{ width: 100%; height: auto; max-height: 330px; display: block; }}
</style>
</head>
<body>
<script>
(function initTheme() {{
  const root = document.documentElement;
  const apply = (dark) => {{
    const p = dark ? {{
      "--background": "#0b0f17", "--card": "#131926", "--border": "#263044", "--foreground": "#eef2f8",
      "--muted-foreground": "#94a3b8", "--primary": "#38bdf8", "--primary-foreground": "#082032",
      "--secondary": "#1c2436", "--secondary-foreground": "#e2e8f0", "--accent": "rgba(56,189,248,0.08)",
      "--success": "#34d399", "--warning": "#fbbf24", "--error": "#f87171",
      "--chart-1": "#38bdf8", "--chart-2": "#fbbf24", "--chart-3": "#34d399", "--chart-4": "#a78bfa"
    }} : {{
      "--background": "#f8fafc", "--card": "#ffffff", "--border": "#e2e8f0", "--foreground": "#0f172a",
      "--muted-foreground": "#475569", "--primary": "#0284c7", "--primary-foreground": "#ffffff",
      "--secondary": "#f1f5f9", "--secondary-foreground": "#1e293b", "--accent": "rgba(2,132,199,0.06)",
      "--success": "#059669", "--warning": "#d97706", "--error": "#dc2626",
      "--chart-1": "#0284c7", "--chart-2": "#d97706", "--chart-3": "#059669", "--chart-4": "#7c3aed"
    }};
    Object.entries(p).forEach(([k, v]) => root.style.setProperty(k, v));
  }};
  if (!getComputedStyle(root).getPropertyValue("--primary").trim()) {{
    const mq = window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)");
    apply(mq ? mq.matches : true);
    if (mq && mq.addEventListener) mq.addEventListener("change", (e) => apply(e.matches));
  }}
}})();
</script>

<div class="wrap">
  <div class="topbar">
    <div class="brand">
      <h1>CodeDiT-Bench v2 · 评测工作台</h1>
      <p>Track-1 确定性裁决 × ROI 1:1 放大盲测 Pairwise Arena × Bradley-Terry Elo × 人类校准</p>
    </div>
    <div class="tabs">
      <button class="tab active" onclick="showTab('overview', this)">1. 总览与评分体系</button>
      <button class="tab" onclick="showTab('arena', this)">2. 盲测 Pairwise Arena</button>
      <button class="tab" onclick="showTab('v1', this)">3. v1 60 题实测成绩</button>
      <button class="tab" onclick="showTab('export', this)">4. 人类校准与导出</button>
    </div>
  </div>

  <!-- TAB 1: OVERVIEW -->
  <div id="tab-overview" class="pane active">
    <div class="grid4">
      <div class="card">
        <div class="kpi-title">实测 Pure-DiT 覆盖</div>
        <div class="kpi-val">60 / 60 题</div>
        <div class="kpi-sub">76 轮 · MiniMax-H3-FL2VA-Q4_K (server39 GPU 1)</div>
      </div>
      <div class="card">
        <div class="kpi-title">R1 纯代码优势区 (Track-1)</div>
        <div class="kpi-val" style="color:var(--warning)">27.3%</div>
        <div class="kpi-sub">OCR 52 项仅 17.3% · Mean CER 0.2906</div>
      </div>
      <div class="card">
        <div class="kpi-title">R3 混合边界区 (Track-1)</div>
        <div class="kpi-val" style="color:var(--error)">18.4%</div>
        <div class="kpi-sub">RK4 物理 0.0% · 多轮局部防漂移 56.2%</div>
      </div>
      <div class="card">
        <div class="kpi-title">盲测 Arena 实时投票</div>
        <div class="kpi-val" id="kpi-votes">0 / 0</div>
        <div class="kpi-sub">3 轴独立投票（可控 / 真实感 / 综合）</div>
      </div>
    </div>

    <div class="grid2">
      <div class="card">
        <h3 style="margin-top:0">四层双轨评分架构（已落地）</h3>
        <table>
          <thead><tr><th>层级</th><th>测量对象</th><th>核心防偏置机制</th></tr></thead>
          <tbody>
            <tr><td><span class="badge primary">Track-1</span></td><td>OCR 精确文字与时序、RK4 物理轨迹、Mask 外 PSNR/UCR + Turn 1→3 累积漂移</td><td>零裁判偏置程序硬算；效率只看 DiT Calls / Pixel Frac / Reuse</td></tr>
            <tr><td><span class="badge primary">Track-2A</span></td><td>5–6 条原子 Yes/No Rubric + 锚定 0–10 Realism / Seam</td><td>1:1 ROI 局部放大裁剪 + OmniEdit 准确性惩罚门控</td></tr>
            <tr><td><span class="badge ok">Track-2B</span></td><td>三轴盲测 Pairwise Arena（Ctrl / Real / Overall）</td><td>AB/BA 双序盲测消位置偏置 + 阶序无关 Bradley-Terry MLE Elo</td></tr>
            <tr><td><span class="badge warn">Track-3</span></td><td>24 题分层人类盲标复核</td><td>Krippendorff's α (≥0.80) + Human-vs-VLM Agreement</td></tr>
          </tbody>
        </table>
      </div>

      <div class="card">
        <h3 style="margin-top:0">2D 能力边界示意 & 实时 BT-Elo 榜</h3>
        <div id="bt-elo-box" style="margin-bottom:12px"></div>
        <svg class="pareto" viewBox="0 0 540 280" id="pareto-svg"></svg>
      </div>
    </div>

    <div class="card">
      <h3 style="margin-top:0">1:1 原图局部 ROI 放大特写抽样（真实 MiniMax-H3 输出）</h3>
      <p class="kpi-sub" style="margin-top:-6px">自动锁定高动态（火焰/流体）与高细节（文字/表盘）区域，解决 320px 缩略图丢细节导致 VLM 打同分的问题。</p>
      <div id="roi-showcase-list" class="grid2" style="margin-top:12px"></div>
    </div>
  </div>

  <!-- TAB 2: PAIRWISE ARENA -->
  <div id="tab-arena" class="pane">
    <div class="controls card">
      <button class="btn primary" id="btn-blind-toggle" onclick="toggleBlind()">当前：盲测隐藏模型名（点击揭晓）</button>
      <button class="btn" id="btn-order-toggle" onclick="toggleSwap()">切换 AB / BA 交换视图（当前 AB）</button>
      <span class="badge">注：严格区分「REAL MiniMax-H3」真实生成对比与「Synthetic Physics Diagnostic」物理对照夹具</span>
    </div>
    <div id="arena-list"></div>
  </div>

  <!-- TAB 3: V1 60-TASK SCOREBOARD -->
  <div id="tab-v1" class="pane">
    <div class="controls card">
      <input id="f-search" type="text" placeholder="搜索 task_id / 标题（如 R3c_01, 齿轮）..." oninput="renderV1Table()" style="min-width:260px" />
      <select id="f-regime" onchange="renderV1Table()">
        <option value="">全部范式 (Regime)</option>
        <option value="R1_pure_code">R1_pure_code</option>
        <option value="R2_pure_dit">R2_pure_dit</option>
        <option value="R3_hybrid">R3_hybrid</option>
      </select>
      <select id="f-status" onchange="renderV1Table()">
        <option value="">全部结果</option>
        <option value="pass">Track-1 通过 (&gt;=75%)</option>
        <option value="fail">Track-1 未过 (&lt;75%)</option>
        <option value="pending">仅 VLM 待评 (N/A)</option>
      </select>
      <label style="font-size:13px; display:flex; align-items:center; gap:5px; cursor:pointer">
        <input type="checkbox" id="f-calib" onchange="renderV1Table()" /> 仅看 24 题人类校准抽样
      </label>
    </div>
    <div class="card">
      <table>
        <thead>
          <tr>
            <th>任务 / 轮次</th>
            <th>子类</th>
            <th>题面摘要</th>
            <th>Track-1 通过率</th>
            <th>核心客观指标</th>
            <th>耗时 / 显存</th>
            <th>详情 & 标注</th>
          </tr>
        </thead>
        <tbody id="v1-tbody"></tbody>
      </table>
    </div>
  </div>

  <!-- TAB 4: CALIBRATION EXPORT -->
  <div id="tab-export" class="pane">
    <div class="grid2">
      <div class="card">
        <h3 style="margin-top:0">1. 导出盲测 Pairwise 投票（直接喂给 <code>eval/pairwise_elo.py</code>）</h3>
        <p class="kpi-sub">在第 2 页签完成对真实样例和物理对比题的 3 轴投票后，点击下方按钮导出标准 JSON，即可用命令行算出正式论文 BT-Elo 与置信区间：</p>
        <pre class="evidence-box">python -m eval.pairwise_elo --tasks tasks/v1 --systems ... --backend file_import --import-votes pairwise_human_votes.json --out reports/arena_human</pre>
        <button class="btn primary" onclick="downloadVotes()" style="margin-top:10px">下载 pairwise_human_votes.json</button>
      </div>
      <div class="card">
        <h3 style="margin-top:0">2. 导出 Pointwise 人类校准标注（喂给 <code>audit/human_calibration.py</code>）</h3>
        <p class="kpi-sub">在第 3 页签展开任意题目勾选原子 Rubric 及 0–10 Realism 打分后，可导出与 <code>eval/vlm_judge.py --backend file_import</code> 兼容的标注文件。</p>
        <input id="rater-id" type="text" value="rater_1" placeholder="标注员 ID（如 shijie / luyang）" style="margin-right:8px" />
        <button class="btn primary" onclick="downloadRubrics()">下载 pointwise_human_rubrics.json</button>
      </div>
    </div>
  </div>
</div>

<script id="bench-data" type="application/json">{data_blob}</script>
<script>
const DATA = JSON.parse(document.getElementById("bench-data").textContent);
let blindMode = true;
let showSwapped = false;
const pairVotes = JSON.parse(localStorage.getItem("cd_pair_votes_v2") || "{{}}");
const pointwiseVotes = JSON.parse(localStorage.getItem("cd_point_votes_v2") || "{{}}");

function showTab(id, el) {{
  document.querySelectorAll(".pane").forEach(p => p.classList.remove("active"));
  document.querySelectorAll(".tab").forEach(t => t.classList.remove("active"));
  document.getElementById("tab-" + id).classList.add("active");
  el.classList.add("active");
}}

function toggleBlind() {{
  blindMode = !blindMode;
  document.getElementById("btn-blind-toggle").textContent = blindMode
    ? "当前：盲测隐藏模型名（点击揭晓）"
    : "当前：已揭晓真实模型名（点击恢复盲测）";
  renderArena();
}}

function toggleSwap() {{
  showSwapped = !showSwapped;
  document.getElementById("btn-order-toggle").textContent = showSwapped
    ? "切换 AB / BA 交换视图（当前 BA 互换）"
    : "切换 AB / BA 交换视图（当前 AB）";
  renderArena();
}}

function fitBTElo(matches, systems) {{
  const n = systems.length;
  if (!n || !matches.length) return [];
  const idx = Object.fromEntries(systems.map((s, i) => [s, i]));
  const wins = Array.from({{length: n}}, () => Array(n).fill(0));
  const comps = Array.from({{length: n}}, () => Array(n).fill(0));
  const stats = Object.fromEntries(systems.map(s => [s, {{w:0, t:0, l:0, m:0}}]));
  for (const m of matches) {{
    const ia = idx[m.a], ib = idx[m.b];
    if (ia === undefined || ib === undefined) continue;
    comps[ia][ib] += 1; comps[ib][ia] += 1;
    stats[m.a].m++; stats[m.b].m++;
    if (m.w === "a") {{ wins[ia][ib] += 1; stats[m.a].w++; stats[m.b].l++; }}
    else if (m.w === "b") {{ wins[ib][ia] += 1; stats[m.b].w++; stats[m.a].l++; }}
    else {{ wins[ia][ib] += 0.5; wins[ib][ia] += 0.5; stats[m.a].t++; stats[m.b].t++; }}
  }}
  const eps = 1e-4;
  for (let i=0;i<n;i++) for (let j=i+1;j<n;j++) if (comps[i][j]>0) {{
    wins[i][j]+=eps; wins[j][i]+=eps; comps[i][j]+=2*eps; comps[j][i]+=2*eps;
  }}
  let th = Array(n).fill(1.0);
  for (let it=0;it<120;it++) {{
    const nxt = [...th];
    for (let i=0;i<n;i++) {{
      let wi = 0, den = 0;
      for (let j=0;j<n;j++) {{ wi += wins[i][j]; if (i!==j && comps[i][j]>0) den += comps[i][j]/(th[i]+th[j]); }}
      if (den>0 && wi>0) nxt[i] = wi/den;
    }}
    const act = nxt.filter((_, i) => comps[i].reduce((a,b)=>a+b,0)>0);
    if (act.length) {{
      const gm = Math.exp(act.reduce((s,v)=>s+Math.log(Math.max(v,1e-12)),0)/act.length);
      for (let i=0;i<n;i++) nxt[i] /= gm;
    }}
    th = nxt;
  }}
  return systems.map((s,i) => ({{
    system: s,
    elo: 1000 + 400 * Math.log10(Math.max(th[i], 1e-12)),
    ...stats[s]
  }})).filter(r => r.m > 0).sort((a,b)=>b.elo - a.elo);
}}

function castPairVote(pairKey, axis, sideSeen) {{
  if (!pairVotes[pairKey]) pairVotes[pairKey] = {{}};
  // Convert displayed A/B click back into canonical system_a / system_b if swapped
  let canonical = sideSeen;
  if (showSwapped && sideSeen !== "Tie") canonical = sideSeen === "A" ? "B" : "A";
  pairVotes[pairKey][axis + "_winner"] = canonical;
  localStorage.setItem("cd_pair_votes_v2", JSON.stringify(pairVotes));
  renderArena();
  renderOverviewAnalytics();
}}

function renderOverviewAnalytics() {{
  const totalPairs = DATA.arena_items.length;
  const votedPairs = DATA.arena_items.filter(it => (pairVotes[it.pair_key] || {{}}).overall_winner).length;
  document.getElementById("kpi-votes").textContent = `${{votedPairs}} / ${{totalPairs}}`;

  const matches = [];
  for (const it of DATA.arena_items) {{
    const v = pairVotes[it.pair_key] || {{}};
    if (v.overall_winner) {{
      matches.push({{ a: it.system_a, b: it.system_b, w: v.overall_winner === "A" ? "a" : (v.overall_winner === "B" ? "b" : "tie") }});
    }}
  }}
  const sysSet = [...new Set(DATA.arena_items.flatMap(it => [it.system_a, it.system_b]))];
  const ranks = fitBTElo(matches, sysSet);
  const box = document.getElementById("bt-elo-box");
  if (!ranks.length) {{
    box.innerHTML = `<div class="kpi-sub">在「2. 盲测 Pairwise Arena」页签点选投票后，此处将实时解算 <b>Bradley-Terry MLE Elo</b> 排行榜。</div>`;
  }} else {{
    box.innerHTML = `<table><thead><tr><th>系统</th><th>Overall BT-Elo</th><th>W-T-L</th></tr></thead><tbody>` +
      ranks.map(r => `<tr><td><b>${{r.system}}</b></td><td><span class="badge primary">${{r.elo.toFixed(1)}}</span></td><td>${{r.w}}-${{r.t}}-${{r.l}}</td></tr>`).join("") +
      `</tbody></table>`;
  }}
  renderPareto();
}}

function renderPareto() {{
  const svg = document.getElementById("pareto-svg");
  const W=540, H=280, padL=54, padB=42, padT=20, padR=24;
  const pw = W - padL - padR, ph = H - padT - padB;
  const pts = [
    {{label:"Pure-Code (示意定位)", x:0.90, y:0.32, col:"var(--chart-3)", note:"R1=强 · R2/R3=缺写实"}},
    {{label:"Pure-DiT H3 (v1实测T1)", x:0.21, y:0.74, col:"var(--chart-2)", note:"60题平均 T1=20.1%"}},
    {{label:"Hybrid / Dynamic Router (目标前沿)", x:0.86, y:0.86, col:"var(--chart-1)", note:"W1-W6 按需路由"}},
  ];
  const sx = x => padL + x * pw;
  const sy = y => padT + (1 - y) * ph;
  let out = `<rect x="${{padL}}" y="${{padT}}" width="${{pw}}" height="${{ph}}" fill="none" stroke="var(--border)" />`;
  for (const g of [0.25, 0.5, 0.75]) {{
    out += `<line x1="${{sx(g)}}" y1="${{padT}}" x2="${{sx(g)}}" y2="${{padT+ph}}" stroke="var(--border)" stroke-dasharray="3,3" />`;
    out += `<line x1="${{padL}}" y1="${{sy(g)}}" x2="${{padL+pw}}" y2="${{sy(g)}}" stroke="var(--border)" stroke-dasharray="3,3" />`;
  }}
  out += `<path d="M ${{sx(0.21)}} ${{sy(0.74)}} Q ${{sx(0.75)}} ${{sy(0.84)}} ${{sx(0.90)}} ${{sy(0.32)}}" fill="none" stroke="var(--muted-foreground)" stroke-dasharray="5,4" opacity="0.6" />`;
  for (const p of pts) {{
    out += `<circle cx="${{sx(p.x)}}" cy="${{sy(p.y)}}" r="8" fill="${{p.col}}" stroke="var(--card)" stroke-width="2" />`;
    out += `<text x="${{sx(p.x) + (p.x>0.7?-150:12)}}" y="${{sy(p.y) - 10}}" fill="var(--foreground)" font-size="11" font-weight="700">${{p.label}}</text>`;
    out += `<text x="${{sx(p.x) + (p.x>0.7?-150:12)}}" y="${{sy(p.y) + 5}}" fill="var(--muted-foreground)" font-size="10">${{p.note}}</text>`;
  }}
  out += `<text x="${{padL + pw/2}}" y="${{H - 10}}" text-anchor="middle" fill="var(--muted-foreground)" font-size="12">可控性与客观准确率 (Track-1 + Ctrl-Elo) →</text>`;
  out += `<text x="16" y="${{padT + ph/2}}" text-anchor="middle" transform="rotate(-90 16 ${{padT+ph/2}})" fill="var(--muted-foreground)" font-size="12">视觉真实感 (ROI Realism) →</text>`;
  svg.innerHTML = out;
}}

function renderROIShowcases() {{
  document.getElementById("roi-showcase-list").innerHTML = DATA.roi_showcases.map(s => `
    <div style="border:1px solid var(--border); border-radius:10px; padding:10px; background:var(--background)">
      <div style="font-size:13px; font-weight:600; margin-bottom:8px">${{s.label}}</div>
      <img class="plate-img" src="${{s.img_b64}}" alt="${{s.task_id}}" />
    </div>
  `).join("");
}}

function renderArena() {{
  const el = document.getElementById("arena-list");
  el.innerHTML = DATA.arena_items.map((it, idx) => {{
    const leftName = blindMode ? "Candidate A (盲测隐藏)" : (showSwapped ? it.system_b : it.system_a);
    const rightName = blindMode ? "Candidate B (盲测隐藏)" : (showSwapped ? it.system_a : it.system_b);
    const imgSrc = showSwapped ? it.plate_ba_b64 : it.plate_ab_b64;
    const v = pairVotes[it.pair_key] || {{}};
    const shownVote = (ax) => {{
      const c = v[ax + "_winner"];
      if (!c) return "";
      if (showSwapped && c !== "Tie") return c === "A" ? "B" : "A";
      return c;
    }};
    const evL = (showSwapped ? it.evidence_b : it.evidence_a).join(" | ") || "N/A";
    const evR = (showSwapped ? it.evidence_a : it.evidence_b).join(" | ") || "N/A";
    const kindCls = it.is_synthetic ? "warn" : "ok";
    return `
      <div class="card" style="margin-bottom:16px">
        <div style="display:flex; justify-content:space-between; flex-wrap:wrap; gap:8px; margin-bottom:8px">
          <div>
            <span class="badge ${{kindCls}}">${{it.source_kind}}</span>
            <span class="badge">${{it.task_id}} · Turn ${{it.turn_id}}</span>
            <span class="badge">${{it.subtask}}</span>
            <strong style="margin-left:6px">${{it.title_zh || it.title}}</strong>
          </div>
          <div style="font-size:12px; color:var(--muted-foreground)">
            左图：<b>${{leftName}}</b> ｜ 右图：<b>${{rightName}}</b>
          </div>
        </div>
        <p class="kpi-sub" style="margin:4px 0 10px">${{it.instruction_zh}}</p>
        <img class="plate-img" src="${{imgSrc}}" alt="${{it.pair_key}}" />
        <details style="margin-top:10px">
          <summary>展开 Track-1 客观测量证据卡（OCR / 物理 / Mask 外保真度）</summary>
          <div class="evidence-box">左图 Candidate A：${{evL}}<br/>右图 Candidate B：${{evR}}</div>
        </details>
        <div class="vote-row">
          ${{[["ctrl","可控与逻辑"],["real","视觉真实感 (ROI)"],["overall","综合表现"]].map(([ax, axLbl]) => `
            <div class="vote-group">
              <span class="vote-label">${{axLbl}}:</span>
              ${{["A","Tie","B"].map(opt => `
                <button class="btn ${{shownVote(ax)===opt ? "chosen" : ""}}" onclick="castPairVote('${{it.pair_key}}','${{ax}}','${{opt}}')">${{opt==="Tie"?"平局":opt}}</button>
              `).join("")}}
            </div>
          `).join("")}}
        </div>
      </div>
    `;
  }}).join("");
}}

function setPointVote(key, field, val) {{
  if (!pointwiseVotes[key]) pointwiseVotes[key] = {{ rubrics: {{}}, realism_0_10: 5 }};
  if (field.startsWith("r")) pointwiseVotes[key].rubrics[field] = val;
  else pointwiseVotes[key][field] = val;
  localStorage.setItem("cd_point_votes_v2", JSON.stringify(pointwiseVotes));
}}

function renderV1Table() {{
  const q = (document.getElementById("f-search").value || "").trim().toLowerCase();
  const reg = document.getElementById("f-regime").value;
  const st = document.getElementById("f-status").value;
  const onlyCalib = document.getElementById("f-calib").checked;
  const calSet = new Set(DATA.calib_ids);

  const rows = DATA.v1_records.filter(r => {{
    if (reg && r.regime !== reg) return false;
    if (onlyCalib && !calSet.has(r.task_id)) return false;
    if (st === "pass" && !(r.track1_pass_rate !== null && r.track1_pass_rate >= 0.75)) return false;
    if (st === "fail" && !(r.track1_pass_rate !== null && r.track1_pass_rate < 0.75)) return false;
    if (st === "pending" && r.track1_pass_rate !== null) return false;
    if (q && !(r.task_id + " " + r.title + " " + r.title_zh + " " + r.subtask).toLowerCase().includes(q)) return false;
    return true;
  }});

  document.getElementById("v1-tbody").innerHTML = rows.map(r => {{
    const pRate = r.track1_pass_rate;
    const pBadge = pRate === null
      ? `<span class="badge">Pending VLM</span>`
      : (pRate >= 0.75 ? `<span class="badge ok">${{(pRate*100).toFixed(0)}}%</span>` : `<span class="badge fail">${{(pRate*100).toFixed(0)}}%</span>`);

    const metrics = [];
    for (const [cid, cv] of Object.entries(r.constraints || {{}})) {{
      if ("mean_cer" in cv) metrics.push(`${{cid}}: CER=${{cv.mean_cer}} (${{(cv.target_hit_rate*100).toFixed(0)}}%)`);
      else if ("outside_mask_psnr" in cv) {{
        let s = `${{cid}}: PSNR=${{cv.outside_mask_psnr}}dB UCR=${{cv.outside_mask_ucr}}`;
        if (cv.cumulative_psnr !== undefined) s += ` | t1→3=${{cv.cumulative_psnr}}dB`;
        metrics.push(s);
      }} else if ("gt_shape_rmse_norm" in cv) metrics.push(`${{cid}}: RMSE=${{cv.gt_shape_rmse_norm}}`);
      else if (cv.status && cv.status !== "requires_vlm_or_custom_verifier" && cv.status !== "ok") metrics.push(`${{cid}}: ${{cv.status}}`);
    }}

    const pv = pointwiseVotes[r.key] || {{ rubrics: {{}} }};
    return `
      <tr>
        <td><b>${{r.task_id}}</b> <span class="badge">t${{r.turn_id}}</span></td>
        <td><code style="font-size:11px">${{r.subtask}}</code></td>
        <td>${{r.title_zh || r.title}}</td>
        <td>${{pBadge}}</td>
        <td style="font-size:12px">${{metrics.join("<br/>") || "待 VLM Rubric"}}</td>
        <td style="font-size:12px">${{r.wall_s ? r.wall_s.toFixed(1)+"s" : "—"}} / ${{r.temp_c ? r.temp_c+"°C" : "—"}}</td>
        <td>
          <details>
            <summary>看图 & 标 Rubric</summary>
            <div style="margin-top:8px; min-width:340px">
              <img class="plate-img" src="${{r.sheet_b64}}" alt="${{r.key}}" style="margin-bottom:8px" />
              <div style="font-size:12px; color:var(--muted-foreground); margin-bottom:6px">${{r.instruction_zh || r.instruction}}</div>
              ${{r.rubrics.map(rb => `
                <div class="rubric-item">
                  <span><b>[${{rb.id}}]</b> ${{rb.question_zh || rb.question}}</span>
                  <span style="white-space:nowrap">
                    <button class="btn ${{pv.rubrics[rb.id]===true?'chosen':''}}" onclick="setPointVote('${{r.key}}','${{rb.id}}',true);renderV1Table()">是</button>
                    <button class="btn ${{pv.rubrics[rb.id]===false?'chosen':''}}" onclick="setPointVote('${{r.key}}','${{rb.id}}',false);renderV1Table()">否</button>
                  </span>
                </div>
              `).join("")}}
              <div style="margin-top:8px; font-size:12px">
                真实感 (0–10 锚定分):
                <input type="number" min="0" max="10" step="0.5" value="${{pv.realism_0_10 ?? ''}}" placeholder="0-10"
                  onchange="setPointVote('${{r.key}}','realism_0_10', parseFloat(this.value))" style="width:72px" />
              </div>
            </div>
          </details>
        </td>
      </tr>
    `;
  }}).join("");
}}

function _dl(filename, obj) {{
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([JSON.stringify(obj, null, 2)], {{type: "application/json"}}));
  a.download = filename;
  a.click();
}}

function downloadVotes() {{
  const out = {{}};
  for (const [k, v] of Object.entries(pairVotes)) out[k] = v;
  _dl("pairwise_human_votes.json", out);
}}

function downloadRubrics() {{
  const rater = document.getElementById("rater-id").value || "rater_1";
  const out = {{ rater_id: rater, entries: pointwiseVotes }};
  _dl("pointwise_human_rubrics.json", out);
}}

renderOverviewAnalytics();
renderROIShowcases();
renderArena();
renderV1Table();
</script>
</body>
</html>
"""
    out_html.parent.mkdir(parents=True, exist_ok=True)
    out_html.write_text(html, encoding="utf-8")
    return out_html


def main() -> int:
    out = ROOT / "audit" / "eval_workbench.html"
    build_workbench(out)
    print(f"Wrote {out} ({out.stat().st_size / (1024 * 1024):.2f} MB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
