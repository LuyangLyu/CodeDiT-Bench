#!/usr/bin/env python3
"""Build self-contained interactive Benchmark Explorer HTML (audit/benchmark_explorer.html).

Follows html-external-browser-compat:
  1. Runtime CSS variable detection & light/dark theme fallback with prefers-color-scheme listener.
  2. Base64-inlined PNG/SVG assets, taxonomy SVG, and MiniMax-H3 smoke sheet (no external image URLs).
"""
from __future__ import annotations

import base64
import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
AUDIT_DIR = ROOT / "audit"


def _to_data_uri(path: Path) -> str | None:
    if not path.exists():
        return None
    ext = path.suffix.lower()
    if ext == ".png":
        mime = "image/png"
    elif ext == ".svg":
        mime = "image/svg+xml"
    elif ext in (".jpg", ".jpeg"):
        mime = "image/jpeg"
    else:
        return None
    b64 = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{b64}"


def collect_bundle() -> dict[str, Any]:
    v0_ids = sorted(p.stem for p in (ROOT / "tasks" / "v0").glob("R*.json"))
    v1_ids = sorted(p.stem for p in (ROOT / "tasks" / "v1").glob("R*.json"))
    full_dir = ROOT / "tasks" / "v1_full"
    tasks_dir = full_dir if full_dir.exists() else (ROOT / "tasks" / "v1")
    all_tasks = [
        json.loads(p.read_text(encoding="utf-8"))
        for p in sorted(tasks_dir.glob("R*.json"))
    ]
    cp_path = tasks_dir / "contrast_pairs.json"
    cp = json.loads(cp_path.read_text(encoding="utf-8")) if cp_path.exists() else {"pairs": []}
    audit = json.loads((AUDIT_DIR / "audit_report.json").read_text(encoding="utf-8"))
    reg = json.loads((ROOT / "assets" / "registry.json").read_text(encoding="utf-8"))

    assets_map: dict[str, Any] = {}
    for item in reg.get("assets", []):
        entry = dict(item)
        entry["data_uri"] = _to_data_uri(ROOT / item["path"])
        assets_map[item["asset_id"]] = entry

    taxonomy_uri = _to_data_uri(AUDIT_DIR / "taxonomy_overview.svg")
    smoke_uri = _to_data_uri(ROOT / "docs" / "h3_smoke" / "smoke_sheet.png")
    pilot_sheets = {}
    pilot_dir = ROOT / "docs" / "h3_pilot"
    for tid in ("R1_01", "R2_01", "R3a_02", "R3d_02"):
        uri = _to_data_uri(pilot_dir / f"{tid}_t1_D.png")
        if uri:
            pilot_sheets[tid] = uri
    pilot_tel_path = pilot_dir / "pilot_telemetry.json"
    pilot_telemetry = json.loads(pilot_tel_path.read_text(encoding="utf-8")) if pilot_tel_path.exists() else []
    pilot_ocr_path = pilot_dir / "ocr_contact_sheet_eval.json"
    pilot_ocr = json.loads(pilot_ocr_path.read_text(encoding="utf-8")) if pilot_ocr_path.exists() else {}

    lit_rows = [
        ("VBench-2.0 (2503.21755)", "arXiv 2025", "1,330", "✗", "✓", "✗", "Partial", "✗", "✗", "Single-turn T2V; lacks Code & Hybrid bounds"),
        ("T2V-CompBench (2407.14505)", "CVPR 2025", "1,400", "✗", "✓", "✗", "✗", "✗", "✗", "Compositional DiT only; no Code/Hybrid"),
        ("PhyGenBench (2410.05363)", "ICML 2024", "160", "✗", "✓", "✗", "VLM-only", "✗", "✗", "Implicit physics without analytic/RK4 GT"),
        ("VideoPhy-2 (2503.06800)", "ICLR 2025", "~4,000", "✗", "✓", "✗", "Rule+Hum", "✗", "✗", "Single-turn action physics; no Code/Hybrid"),
        ("RigidBench (2608.15555)", "arXiv 2026", "3D Rigid", "✗", "✓", "✗", "3D Track", "✗", "✗", "Found r=0.89 SSIM vs physics error trap"),
        ("VTR-Bench (2610.01499)", "arXiv 2026", "300", "✗", "✓", "✗", "OCR-only", "✗", "✗", "Screen text rendering only"),
        ("FiVE (2503.13684)", "ICCV 2025", "100/420", "✗", "✗", "V2V", "✗", "1-turn", "Runtime", "Single-turn mask-outside PSNR/SSIM"),
        ("ChatVE-Bench (2611.35928)", "arXiv 2026", "144×5-8", "✗", "✗", "Pixel", "✗", "✓", "✗", "Pixel-domain conversational edit only"),
        ("Code2Video-Compass (2610.28416)", "arXiv 2026", "2,104", "✓", "✗", "✗", "✗", "✗", "✗", "Single-turn Pure Code; exposes realism ceiling"),
        ("FrontierVideo (2611.39988)", "arXiv 2026", "100", "✓", "✗", "✗", "✗", "✗", "✗", "Pure Code Motion Fusion <= 26.4/100"),
        ("CodeVid-Bench (CodeV 2612.07890)", "arXiv 2026", "60", "Ref", "Ref", "W6 only", "✗", "✗", "✗", "Locked to full-frame W6 Three.js redraw"),
        ("CodingVBench (2611.36927)", "arXiv 2026", "120", "Judge", "Judge", "✗", "✗", "✗", "✗", "Found 26.1% VBench false rejection of Code"),
        ("CodeDiT-Bench v1_full (Ours)", "2026 USTC", "120 (60 Core) + 16 CP", "✓ (R1)", "✓ (R2)", "✓ (W3–W6)", "✓ (<1% GT)", "✓ (T1→T3)", "✓ (Net-free)", "Phase boundary + Dynamic Routing Oracle"),
    ]

    lit_rows_zh = [
        ("VBench-2.0 (2503.21755)", "arXiv 2025", "1,330", "✗", "✓", "✗", "部分常识", "✗", "✗", "纯单轮 T2V；缺 Code 与 Hybrid 能力边界"),
        ("T2V-CompBench (2407.14505)", "CVPR 2025", "1,400", "✗", "✓", "✗", "✗", "✗", "✗", "仅测组合式 DiT；无 Code / Hybrid 对照"),
        ("PhyGenBench (2410.05363)", "ICML 2024", "160", "✗", "✓", "✗", "仅 VLM", "✗", "✗", "隐式常识评测，缺解析/RK4 定量真值"),
        ("VideoPhy-2 (2503.06800)", "ICLR 2025", "~4,000", "✗", "✓", "✗", "规则+人评", "✗", "✗", "单轮动作物理；不涉及 Code/3D 耦合管线"),
        ("RigidBench (2608.15555)", "arXiv 2026", "3D 刚体", "✗", "✓", "✗", "3D 轨迹", "✗", "✗", "发现 SSIM 与轨迹误差 r=0.89 陷阱"),
        ("VTR-Bench (2610.01499)", "arXiv 2026", "300", "✗", "✓", "✗", "仅 OCR", "✗", "✗", "仅测屏幕文字渲染，缺跨范式对比"),
        ("FiVE (2503.13684)", "ICCV 2025", "100/420", "✗", "✗", "V2V", "✗", "单轮", "耗时", "单轮 mask 外 PSNR/SSIM，无多轮累积漂移"),
        ("ChatVE-Bench (2611.35928)", "arXiv 2026", "144×5-8", "✗", "✗", "像素编辑", "✗", "✓", "✗", "仅测纯像素域多轮编辑，无 Code 零重算对比"),
        ("Code2Video-Compass (2610.28416)", "arXiv 2026", "2,104", "✓", "✗", "✗", "✗", "✗", "✗", "单轮纯 Code；暴露写实感天花板"),
        ("FrontierVideo (2611.39988)", "arXiv 2026", "100", "✓", "✗", "✗", "✗", "✗", "✗", "纯 Code Motion Fusion 最高仅 26.4/100"),
        ("CodeVid-Bench (CodeV 2612.07890)", "arXiv 2026", "60", "参考", "参考", "仅 W6", "✗", "✗", "✗", "绑定 Three.js 全屏扩散重绘单一管线"),
        ("CodingVBench (2611.36927)", "arXiv 2026", "120", "评估器", "评估器", "✗", "✗", "✗", "✗", "发现旧 VBench 会误杀 26.1% Code 视频"),
        ("CodeDiT-Bench v1_full (本文)", "2026 USTC", "120 (60 Core) + 16 对比对", "✓ (R1)", "✓ (R2)", "✓ (W3–W6)", "✓ (<1% 真值)", "✓ (T1→T3)", "✓ (网络无关)", "三维相图边界 + 动态路由 Oracle 增益"),
    ]

    zh_path = AUDIT_DIR / "zh_translations.json"
    zh_data = json.loads(zh_path.read_text(encoding="utf-8")) if zh_path.exists() else {"tasks": {}, "pairs": {}}

    return {
        "v0_ids": v0_ids,
        "v1_ids": v1_ids,
        "tasks": all_tasks,
        "contrast_pairs": cp.get("pairs", []),
        "audit": audit,
        "assets": assets_map,
        "taxonomy_svg": taxonomy_uri,
        "smoke_sheet": smoke_uri,
        "pilot_sheets": pilot_sheets,
        "pilot_telemetry": pilot_telemetry,
        "pilot_ocr": pilot_ocr,
        "lit_rows": lit_rows,
        "lit_rows_zh": lit_rows_zh,
        "zh": zh_data,
    }


HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>CodeDiT-Bench Explorer & Human Audit Workbench</title>
<style>
  * { box-sizing: border-box; }
  body {
    margin: 0;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Noto Sans SC", sans-serif;
    background: var(--background);
    color: var(--foreground);
    line-height: 1.5;
  }
  header {
    border-bottom: 1px solid var(--border);
    background: var(--card);
    padding: 14px 24px;
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    position: sticky;
    top: 0;
    z-index: 20;
  }
  .brand h1 { margin: 0; font-size: 18px; letter-spacing: -0.01em; }
  .brand p { margin: 2px 0 0; font-size: 12px; color: var(--muted-foreground); }
  .tabs { display: flex; gap: 8px; flex-wrap: wrap; align-items: center; }
  .lang-switch {
    display: inline-flex;
    border: 1px solid var(--border);
    border-radius: 8px;
    overflow: hidden;
    background: var(--secondary);
    margin-left: 6px;
  }
  .lang-btn {
    padding: 6px 10px;
    border: none;
    background: transparent;
    color: var(--secondary-foreground);
    cursor: pointer;
    font-size: 12px;
    font-weight: 600;
  }
  .lang-btn.active {
    background: var(--primary);
    color: var(--primary-foreground);
  }
  .en-sub {
    display: block;
    margin-top: 3px;
    font-size: 12px;
    color: var(--muted-foreground);
    line-height: 1.45;
  }
  .zh-main {
    display: block;
    color: var(--foreground);
  }
  .tab-btn {
    padding: 7px 14px;
    border-radius: 8px;
    border: 1px solid var(--border);
    background: var(--secondary);
    color: var(--secondary-foreground);
    cursor: pointer;
    font-size: 13px;
    font-weight: 600;
  }
  .tab-btn.active {
    background: var(--primary);
    color: var(--primary-foreground);
    border-color: var(--primary);
  }
  main { max-width: 1440px; margin: 0 auto; padding: 20px 24px 48px; }
  .panel { display: none; }
  .panel.active { display: block; }
  .filters {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
    gap: 10px;
    margin-bottom: 16px;
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 12px;
  }
  .filters label { display: block; font-size: 11px; color: var(--muted-foreground); margin-bottom: 4px; }
  .filters select, .filters input, textarea {
    width: 100%;
    padding: 7px 9px;
    border-radius: 6px;
    border: 1px solid var(--border);
    background: var(--background);
    color: var(--foreground);
    font-size: 13px;
  }
  .split-layout { display: grid; grid-template-columns: 380px 1fr; gap: 16px; align-items: start; }
  @media (max-width: 960px) { .split-layout { grid-template-columns: 1fr; } }
  .task-list {
    max-height: 76vh;
    overflow-y: auto;
    border: 1px solid var(--border);
    border-radius: 10px;
    background: var(--card);
  }
  .task-item {
    padding: 10px 12px;
    border-bottom: 1px solid var(--border);
    cursor: pointer;
  }
  .task-item:hover { background: var(--accent); }
  .task-item.selected { background: var(--accent); border-left: 4px solid var(--primary); }
  .task-item .top { display: flex; justify-content: space-between; align-items: center; gap: 6px; font-weight: 600; font-size: 13px; }
  .task-item .sub { font-size: 12px; color: var(--muted-foreground); margin-top: 2px; }
  .badge {
    display: inline-block;
    padding: 2px 7px;
    border-radius: 999px;
    font-size: 11px;
    font-weight: 600;
    border: 1px solid var(--border);
    background: var(--secondary);
    color: var(--secondary-foreground);
  }
  .badge.r1 { border-color: var(--chart-1); color: var(--chart-1); }
  .badge.r2 { border-color: var(--chart-2); color: var(--chart-2); }
  .badge.r3 { border-color: var(--chart-3); color: var(--chart-3); }
  .card {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 16px;
    margin-bottom: 14px;
  }
  .card h2, .card h3 { margin: 0 0 10px; }
  .grid-2 { display: grid; grid-template-columns: repeat(auto-fit, minmax(320px, 1fr)); gap: 14px; }
  .grid-4 { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 12px; margin-bottom: 16px; }
  .kpi {
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 12px 14px;
  }
  .kpi .val { font-size: 24px; font-weight: 700; color: var(--primary); }
  .kpi .lbl { font-size: 12px; color: var(--muted-foreground); }
  table { width: 100%; border-collapse: collapse; font-size: 12.5px; }
  th, td { padding: 8px 10px; border-bottom: 1px solid var(--border); text-align: left; }
  th { background: var(--secondary); font-weight: 600; }
  tr.ours { background: var(--accent); font-weight: 600; }
  pre {
    background: var(--secondary);
    padding: 10px;
    border-radius: 8px;
    overflow-x: auto;
    font-size: 12px;
    border: 1px solid var(--border);
  }
  .asset-box { display: flex; flex-wrap: wrap; gap: 12px; margin-top: 8px; }
  .asset-card {
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 8px;
    background: var(--background);
    width: 220px;
    font-size: 11px;
  }
  .asset-card img { width: 100%; height: 124px; object-fit: contain; border-radius: 4px; background: #0f172a; }
  .btn {
    padding: 7px 12px;
    border-radius: 6px;
    border: 1px solid var(--border);
    background: var(--primary);
    color: var(--primary-foreground);
    font-weight: 600;
    cursor: pointer;
    font-size: 12.5px;
  }
  .btn.secondary { background: var(--secondary); color: var(--secondary-foreground); }
  .rubric-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 10px;
    padding: 6px 0;
    border-bottom: 1px dashed var(--border);
    font-size: 13px;
  }
</style>
<script>
(function initThemeFallback() {
  const LIGHT = {
    "--background": "#f8fafc",
    "--card": "#ffffff",
    "--border": "#e2e8f0",
    "--foreground": "#0f172a",
    "--muted-foreground": "#475569",
    "--primary": "#0284c7",
    "--primary-foreground": "#ffffff",
    "--secondary": "#f1f5f9",
    "--secondary-foreground": "#1e293b",
    "--accent": "#e0f2fe",
    "--success": "#16a34a",
    "--warning": "#d97706",
    "--error": "#dc2626",
    "--chart-1": "#0284c7",
    "--chart-2": "#ea580c",
    "--chart-3": "#0d9488",
    "--chart-4": "#7c3aed"
  };
  const DARK = {
    "--background": "#0b1120",
    "--card": "#111827",
    "--border": "#1f2937",
    "--foreground": "#f8fafc",
    "--muted-foreground": "#94a3b8",
    "--primary": "#38bdf8",
    "--primary-foreground": "#082f49",
    "--secondary": "#1e293b",
    "--secondary-foreground": "#e2e8f0",
    "--accent": "#172554",
    "--success": "#22c55e",
    "--warning": "#f59e0b",
    "--error": "#ef4444",
    "--chart-1": "#38bdf8",
    "--chart-2": "#fb923c",
    "--chart-3": "#2dd4bf",
    "--chart-4": "#a78bfa"
  };
  const existing = getComputedStyle(document.documentElement).getPropertyValue("--primary").trim();
  if (!existing) {
    const mq = window.matchMedia("(prefers-color-scheme: dark)");
    const apply = () => {
      const palette = mq.matches ? DARK : LIGHT;
      for (const [k, v] of Object.entries(palette)) {
        document.documentElement.style.setProperty(k, v);
      }
    };
    apply();
    if (mq.addEventListener) mq.addEventListener("change", apply);
  }
})();
</script>
</head>
<body>
<header>
  <div class="brand">
    <h1 id="brand-title">CodeDiT-Bench Explorer &amp; 人工审查工作台</h1>
    <p id="brand-sub">2026 前沿 Code × DiT × Hybrid (W3–W6) 能力边界基准（120 题 · 755 条原子 Rubric · 16 组极小对比对）</p>
  </div>
  <nav class="tabs">
    <button class="tab-btn active" data-tab="tasks" id="tab-btn-tasks">1. 题库浏览 (120)</button>
    <button class="tab-btn" data-tab="pairs" id="tab-btn-pairs">2. 极小对比对 (16)</button>
    <button class="tab-btn" data-tab="audit" id="tab-btn-audit">3. 文献定位与审计</button>
    <button class="tab-btn" data-tab="human" id="tab-btn-human">4. 人工盲审校对</button>
    <div class="lang-switch" role="group" aria-label="Language mode">
      <button class="lang-btn active" data-lang="bi">双语</button>
      <button class="lang-btn" data-lang="zh">中文</button>
      <button class="lang-btn" data-lang="en">EN</button>
    </div>
  </nav>
</header>

<main>
  <!-- TAB 1: Task Explorer -->
  <section id="tab-tasks" class="panel active">
    <div class="filters">
      <div><label id="lbl-split">数据集版本 (Split)</label><select id="f-split"><option value="v1_full">v1_full (120 题)</option><option value="v1">v1 Core (60 题)</option><option value="v0">v0 Seed (30 题)</option></select></div>
      <div><label id="lbl-regime">能力阵营 (Regime)</label><select id="f-regime"><option value="">全部阵营</option><option value="R1_pure_code">R1_pure_code (纯代码)</option><option value="R2_pure_dit">R2_pure_dit (纯 DiT)</option><option value="R3_hybrid">R3_hybrid (混合范式)</option></select></div>
      <div><label id="lbl-subtask">细分子类 (Subtask)</label><select id="f-subtask"><option value="">全部 11 个子类</option></select></div>
      <div><label id="lbl-asset">资产类型 (Asset)</label><select id="f-asset"><option value="">全部资产</option><option value="text_only">text_only (纯文本)</option><option value="ref_image">ref_image (参考图)</option><option value="svg">svg (矢量图)</option><option value="mesh_cc0">mesh_cc0 (3D 网格)</option></select></div>
      <div><label id="lbl-turns">交互轮次 (Turns)</label><select id="f-turns"><option value="">全部</option><option value="1">单轮 (1 Turn)</option><option value="multi">多轮 (2–3 Turns)</option></select></div>
      <div><label id="lbl-search">搜索 (支持中英文)</label><input id="f-search" type="text" placeholder="关键词 / 题号 / 物理公式..." /></div>
    </div>
    <div class="split-layout">
      <div class="task-list" id="task-list"></div>
      <div id="task-detail"></div>
    </div>
  </section>

  <!-- TAB 2: Contrast Pairs -->
  <section id="tab-pairs" class="panel">
    <div class="card">
      <h2 id="pairs-title">16 组极小对比反例（Minimal-Contrast Capability-Flip Pairs）</h2>
      <p id="pairs-desc" style="margin:0;color:var(--muted-foreground);font-size:13px;">通过单一正交控制轴的极小改动，精准定位纯 Code 失效边界（C → H）、纯 DiT 失效边界（D → H）以及 Hybrid 内部管线分化点（W3/W4 → W5/W6）。</p>
    </div>
    <div id="pairs-grid" class="grid-2"></div>
  </section>

  <!-- TAB 3: Literature Positioning & Audit -->
  <section id="tab-audit" class="panel">
    <div class="grid-4" id="kpi-row"></div>
    <div class="card" id="taxonomy-card"></div>
    <div class="card">
      <h3 id="lit-title">与 12 篇代表性前人 Benchmark 的横纵定位对比</h3>
      <div style="overflow-x:auto;"><table id="lit-table"></table></div>
    </div>
    <div class="grid-2">
      <div class="card" id="diag-card"></div>
      <div class="card" id="smoke-card"></div>
    </div>
  </section>

  <!-- TAB 4: Human Blind-Audit -->
  <section id="tab-human" class="panel">
    <div class="card" style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:12px;">
      <div>
        <h2 id="human-title" style="margin:0;">人工盲审与 Rubric 原子性校准</h2>
        <p id="human-desc" style="margin:4px 0 0;font-size:12.5px;color:var(--muted-foreground);">审查题目表述中立性、核验 Rubric 原子可判性，并导出校准 JSON（结果实时缓存在浏览器本地）。</p>
      </div>
      <div style="display:flex;gap:8px;align-items:center;">
        <span id="audit-progress" class="badge"></span>
        <button class="btn" id="btn-export-audit">导出 human_audit_annotations.json</button>
      </div>
    </div>
    <div id="human-workbench"></div>
  </section>
</main>

<script>
const DATA = __DATA_BUNDLE__;
const ZH_TASKS = (DATA.zh && DATA.zh.tasks) || {};
const ZH_PAIRS = (DATA.zh && DATA.zh.pairs) || {};
const v0Set = new Set(DATA.v0_ids);
const v1Set = new Set(DATA.v1_ids || []);
const tasksById = Object.fromEntries(DATA.tasks.map(t => [t.task_id, t]));
let selectedTaskId = DATA.tasks[0]?.task_id || "";
const AUDIT_KEY = "coded_it_bench_human_audit_v1";
const LANG_KEY = "coded_it_bench_lang_v1";
let langMode = "bi";
try {
  const saved = localStorage.getItem(LANG_KEY);
  if (saved === "bi" || saved === "zh" || saved === "en") langMode = saved;
} catch {}
let auditStore = {};
try { auditStore = JSON.parse(localStorage.getItem(AUDIT_KEY) || "{}"); } catch { auditStore = {}; }
const saveAudit = () => { try { localStorage.setItem(AUDIT_KEY, JSON.stringify(auditStore)); } catch {} };

const esc = s => String(s ?? "").replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const regClass = r => r.startsWith("R1") ? "r1" : (r.startsWith("R2") ? "r2" : "r3");

const SUBTASK_ZH = {
  "R1a_stem_derivation": "R1a 理工推导与公式动画",
  "R1b_ui_data_chart": "R1b 数据图表与交互界面",
  "R1c_cad_mechanism": "R1c CAD 与精密机械机构",
  "R2a_human_motion": "R2a 人像/手部/自然动作",
  "R2b_natural_fluid_light": "R2b 自然流体与物理光影",
  "R2c_cinematic_atmosphere": "R2c 电影级镜头与氛围",
  "R3a_layered_hud_overlay": "R3a 分层 HUD 与实景叠加 (W3)",
  "R3b_keyframe_anchor_bridge": "R3b 首尾关键帧锚定桥接 (W4)",
  "R3c_local_coupled_edit": "R3c 局部强交互与多轮改稿 (W5)",
  "R3d_global_3d_physics": "R3d 全局 3D 物理耦合仿真 (W6)",
};
const DIM_ZH = {
  "controllability": "可控性",
  "physics": "物理准确性",
  "realism": "真实感",
  "preservation": "局部保真",
  "consistency": "一致性",
  "temporal": "时序一致性",
  "composition": "跨层融合",
};

const T = (zh, en) => langMode === "en" ? en : zh;
const fmtBlock = (en, zh) => {
  if (langMode === "en" || !zh) return esc(en);
  if (langMode === "zh") return esc(zh);
  return `<span class="zh-main">${esc(zh)}</span><span class="en-sub">${esc(en)}</span>`;
};
const fmtInline = (en, zh) => {
  if (langMode === "en" || !zh) return esc(en);
  if (langMode === "zh") return esc(zh);
  return `${esc(zh)} <span style="color:var(--muted-foreground);font-weight:400;">(${esc(en)})</span>`;
};
const fmtDim = d => {
  const z = DIM_ZH[d];
  if (langMode === "en" || !z) return esc(d);
  if (langMode === "zh") return esc(z);
  return `${esc(z)} / ${esc(d)}`;
};
const fmtSubtask = s => {
  const z = SUBTASK_ZH[s];
  if (langMode === "en" || !z) return s;
  return z;
};

// Tabs
document.querySelectorAll(".tab-btn").forEach(btn => {
  btn.onclick = () => {
    document.querySelectorAll(".tab-btn").forEach(b => b.classList.remove("active"));
    document.querySelectorAll(".panel").forEach(p => p.classList.remove("active"));
    btn.classList.add("active");
    document.getElementById("tab-" + btn.dataset.tab).classList.add("active");
  };
});

// Language Switcher
function updateStaticUI() {
  document.querySelectorAll(".lang-btn").forEach(b => b.classList.toggle("active", b.dataset.lang === langMode));
  document.getElementById("brand-title").textContent = T("CodeDiT-Bench 题库浏览与人工审查工作台", "CodeDiT-Bench Explorer & Audit Workbench");
  document.getElementById("brand-sub").textContent = T(
    "2026 前沿 Code × DiT × Hybrid (W3–W6) 能力边界基准（120 题 · 755 条原子 Rubric · 16 组极小对比对）",
    "2026 Frontier Code × DiT × Hybrid (W3–W6) Capability Boundary Benchmark (120 Tasks · 755 Atomic Rubrics · 16 Contrast Pairs)"
  );
  document.getElementById("tab-btn-tasks").textContent = T("1. 题库浏览 (120)", "1. Task Explorer (120)");
  document.getElementById("tab-btn-pairs").textContent = T("2. 极小对比对 (16)", "2. Contrast Flip Pairs (16)");
  document.getElementById("tab-btn-audit").textContent = T("3. 文献定位与审计", "3. Literature & Audit");
  document.getElementById("tab-btn-human").textContent = T("4. 人工盲审校对", "4. Human Blind-Audit");
  document.getElementById("lbl-split").textContent = T("数据集版本 (Split)", "Split");
  document.getElementById("lbl-regime").textContent = T("能力阵营 (Regime)", "Regime");
  document.getElementById("lbl-subtask").textContent = T("细分子类 (Subtask)", "Subtask");
  document.getElementById("lbl-asset").textContent = T("资产类型 (Asset)", "Asset Type");
  document.getElementById("lbl-turns").textContent = T("交互轮次 (Turns)", "Turns");
  document.getElementById("lbl-search").textContent = T("搜索 (支持中英文)", "Search");
  document.getElementById("f-search").placeholder = T("关键词 / 题号 / 物理公式...", "keyword / ID / physics...");
  document.getElementById("pairs-title").textContent = T("16 组极小对比反例（Minimal-Contrast Capability-Flip Pairs）", "16 Minimal-Contrast Capability-Flip Pairs");
  document.getElementById("pairs-desc").textContent = T(
    "通过单一正交控制轴的极小改动，精准定位纯 Code 失效边界（C → H）、纯 DiT 失效边界（D → H）以及 Hybrid 内部管线分化点（W3/W4 → W5/W6）。",
    "Single-axis controlled contrasts isolating exactly where Pure Code breaks (C → H), Pure DiT breaks (D → H), and Hybrid pipelines specialize (W3/W4 → W5/W6)."
  );
  document.getElementById("lit-title").textContent = T("与 12 篇代表性前人 Benchmark 的横纵定位对比", "Positioning vs. 12 Prior Literature Benchmarks");
  document.getElementById("human-title").textContent = T("人工盲审与 Rubric 原子性校准", "Human Blind-Audit & Rubric Calibration");
  document.getElementById("human-desc").textContent = T(
    "审查题目表述中立性、核验 Rubric 原子可判性，并导出校准 JSON（结果实时缓存在浏览器本地）。",
    "Review task neutrality, verify rubric atomicity, and export calibration JSON (persisted locally in browser storage)."
  );
  document.getElementById("btn-export-audit").textContent = T("导出 human_audit_annotations.json", "Export human_audit_annotations.json");
  // Update subtask dropdown labels
  const subSel = document.getElementById("f-subtask");
  const curSub = subSel.value;
  subSel.innerHTML = `<option value="">${T("全部 11 个子类", "All 11 Subtasks")}</option>` +
    [...new Set(DATA.tasks.map(t => t.subtask))].sort().map(s => `<option value="${esc(s)}">${esc(fmtSubtask(s))}</option>`).join("");
  subSel.value = curSub;
}

document.querySelectorAll(".lang-btn").forEach(btn => {
  btn.onclick = () => {
    langMode = btn.dataset.lang;
    try { localStorage.setItem(LANG_KEY, langMode); } catch {}
    renderAll();
  };
});

function filteredTasks() {
  const sp = document.getElementById("f-split").value;
  const reg = document.getElementById("f-regime").value;
  const sub = document.getElementById("f-subtask").value;
  const ast = document.getElementById("f-asset").value;
  const trn = document.getElementById("f-turns").value;
  const q = document.getElementById("f-search").value.trim().toLowerCase();
  return DATA.tasks.filter(t => {
    if (sp === "v1" && !v1Set.has(t.task_id)) return false;
    if (sp === "v0" && !v0Set.has(t.task_id)) return false;
    if (reg && t.regime !== reg) return false;
    if (sub && t.subtask !== sub) return false;
    if (ast && t.axes.asset_type !== ast) return false;
    if (trn === "1" && t.axes.edit_turns !== 1) return false;
    if (trn === "multi" && t.axes.edit_turns < 2) return false;
    if (q) {
      const zt = ZH_TASKS[t.task_id] || {};
      const zhTurns = zt.turns ? Object.values(zt.turns).map(x => x.instruction || "").join(" ") : "";
      const hay = (
        t.task_id + " " + t.title + " " + (zt.title || "") + " " + t.subtask + " " +
        t.turns.map(x => x.instruction).join(" ") + " " + zhTurns
      ).toLowerCase();
      if (!hay.includes(q)) return false;
    }
    return true;
  });
}

function renderTaskList() {
  const listEl = document.getElementById("task-list");
  const items = filteredTasks();
  if (!items.some(t => t.task_id === selectedTaskId)) selectedTaskId = items[0]?.task_id || "";
  listEl.innerHTML = items.length ? items.map(t => {
    const zt = ZH_TASKS[t.task_id] || {};
    const titleDisp = langMode === "en" ? esc(t.title) : (zt.title ? esc(zt.title) : esc(t.title));
    const subTitle = (langMode === "bi" && zt.title) ? `<div class="sub" style="font-size:11px;opacity:0.82;">${esc(t.title)}</div>` : "";
    return `
      <div class="task-item ${t.task_id === selectedTaskId ? "selected" : ""}" data-id="${t.task_id}">
        <div class="top">
          <span>${esc(t.task_id)} — ${titleDisp}</span>
          <span class="badge ${regClass(t.regime)}">${t.axes.edit_turns}T</span>
        </div>
        ${subTitle}
        <div class="sub">${esc(t.subtask)} · ${esc(t.axes.coupling_level)} · ${esc(t.axes.asset_type)}</div>
      </div>
    `;
  }).join("") : `<div style="padding:16px;color:var(--muted-foreground);">${T("没有匹配的题目。", "No matching tasks.")}</div>`;
  listEl.querySelectorAll(".task-item").forEach(el => {
    el.onclick = () => { selectedTaskId = el.dataset.id; renderTaskList(); renderTaskDetail(); renderHumanWorkbench(); };
  });
  renderTaskDetail();
}

function renderAssetsHTML(assetIds) {
  if (!assetIds || !assetIds.length) return "";
  return `<div class="asset-box">` + assetIds.map(aid => {
    const a = DATA.assets[aid];
    if (!a) return `<div class="asset-card">${esc(aid)}</div>`;
    const media = a.data_uri
      ? `<img src="${a.data_uri}" alt="${esc(aid)}" />`
      : `<div style="height:124px;display:flex;align-items:center;justify-content:center;background:#0f172a;color:#38bdf8;border-radius:4px;font-family:monospace;">3D OBJ MESH</div>`;
    return `<div class="asset-card">${media}<div style="margin-top:6px;"><strong>${esc(aid)}</strong> [${esc(a.type)}]<br/><span style="color:var(--muted-foreground)">${esc(a.path)}</span></div></div>`;
  }).join("") + `</div>`;
}

function renderTaskDetail() {
  const el = document.getElementById("task-detail");
  const t = tasksById[selectedTaskId];
  if (!t) { el.innerHTML = `<div class="card">${T("请选择一道题目。", "Select a task.")}</div>`; return; }
  const zt = ZH_TASKS[t.task_id] || {};
  const turnsHtml = t.turns.map(tr => {
    const ztr = (zt.turns && zt.turns[String(tr.turn_id)]) || {};
    const zrub = ztr.rubrics || {};
    return `
      <div class="card">
        <h3 style="font-size:14px;">${T(`第 ${tr.turn_id} 轮指令 (Turn ${tr.turn_id})`, `Turn ${tr.turn_id} Instruction`)}</h3>
        <div style="margin:6px 0 10px;font-size:13.5px;">${fmtBlock(tr.instruction, ztr.instruction)}</div>
        ${tr.preserve ? `<div style="margin-bottom:8px;"><span class="badge">${T("Mask 外需保持不变区域：", "Preserve outside mask:")}</span> ${tr.preserve.map(p => `<span class="badge">${esc(p)}</span>`).join(" ")}</div>` : ""}
        <strong style="font-size:12px;">${T(`Track-1 程序化硬约束 (${tr.constraints.length})`, `Track-1 Constraints (${tr.constraints.length})`)}</strong>
        <ul style="margin:4px 0 10px;padding-left:18px;font-size:12.5px;">
          ${tr.constraints.map(c => `<li><code>${esc(c.id)}</code> [${esc(c.type)} / <b>${esc(c.verifier)}</b>]: <code>${esc(JSON.stringify(c.spec))}</code></li>`).join("")}
        </ul>
        <strong style="font-size:12px;">${T(`原子二值评分项 / Atomic Rubrics (${tr.rubrics.length})`, `Atomic Binary Rubrics (${tr.rubrics.length})`)}</strong>
        <ul style="margin:4px 0 0;padding-left:18px;font-size:12.5px;">
          ${tr.rubrics.map(r => `<li style="margin-bottom:4px;"><code>${esc(r.id)}</code> [<i>${fmtDim(r.dimension)}</i>] ${fmtBlock(r.question, zrub[r.id])}</li>`).join("")}
        </ul>
      </div>
    `;
  }).join("");

  el.innerHTML = `
    <div class="card">
      <div style="display:flex;justify-content:space-between;flex-wrap:wrap;gap:8px;align-items:flex-start;">
        <h2 style="margin:0;">${esc(t.task_id)}: ${fmtBlock(t.title, zt.title)}</h2>
        <div>
          <span class="badge ${regClass(t.regime)}">${esc(t.regime)}</span>
          <span class="badge">${esc(t.subtask)}</span>
          <span class="badge">${t.video.duration_s}s @ ${t.video.fps}fps</span>
        </div>
      </div>
      <div style="margin-top:8px;display:flex;flex-wrap:wrap;gap:6px;">
        <span class="badge">${T("精度轴", "Precision")}: ${esc(t.axes.precision_axes.join(", "))}</span>
        <span class="badge">${T("写实轴", "Realism")}: ${esc(t.axes.realism_axes.join(", "))}</span>
        <span class="badge">${T("耦合度", "Coupling")}: ${esc(t.axes.coupling_level)}</span>
        <span class="badge">${T("资产", "Asset")}: ${esc(t.axes.asset_type)}</span>
      </div>
      ${renderAssetsHTML(t.asset_ids)}
    </div>
    ${turnsHtml}
    <div class="card">
      <h3 style="font-size:14px;">${T("前沿失败分析与研究假设", "Frontier Failure Analysis & Hypothesis")}</h3>
      <div style="font-size:13px;margin:6px 0;"><b>${T("为何纯 Code 会失败：", "Why Pure Code fails:")}</b> ${fmtBlock(t.frontier_failure_analysis.why_pure_code_fails, zt.why_pure_code_fails)}</div>
      <div style="font-size:13px;margin:6px 0;"><b>${T("为何纯 DiT 会失败：", "Why Pure DiT fails:")}</b> ${fmtBlock(t.frontier_failure_analysis.why_pure_dit_fails, zt.why_pure_dit_fails)}</div>
      <div style="font-size:13px;margin:6px 0;">
        <b>${T("预期最优管线：", "Expected Best Workflows:")}</b> <code>${esc(t.hypothesis.expected_best.join(", "))}</code> ·
        <b>${T("预期最差管线：", "Expected Worst:")}</b> <code>${esc(t.hypothesis.expected_worst.join(", "))}</code>
        <div style="margin-top:4px;">${fmtBlock(t.hypothesis.rationale, zt.rationale)}</div>
      </div>
      ${t.physics_ref ? `<pre>physics_ref: ${esc(JSON.stringify(t.physics_ref))}</pre>` : ""}
    </div>
  `;
}

["f-split", "f-regime", "f-subtask", "f-asset", "f-turns", "f-search"].forEach(id => {
  document.getElementById(id).addEventListener("input", renderTaskList);
});

function renderPairs() {
  document.getElementById("pairs-grid").innerHTML = DATA.contrast_pairs.map(p => {
    const ta = tasksById[p.task_a] || {};
    const tb = tasksById[p.task_b] || {};
    const zp = ZH_PAIRS[p.pair_id] || {};
    const zta = ZH_TASKS[p.task_a] || {};
    const ztb = ZH_TASKS[p.task_b] || {};
    return `
      <div class="card">
        <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:8px;">
          <h3 style="margin:0;font-size:14.5px;">${esc(p.pair_id)}: ${fmtInline(p.expected_flip, zp.expected_flip)}</h3>
          <span class="badge">${langMode === "en" || !zp.flip_axis ? esc(p.flip_axis) : esc(zp.flip_axis)}</span>
        </div>
        <div style="font-size:13px;margin:8px 0;">${fmtBlock(p.insight, zp.insight)}</div>
        <div class="grid-2" style="gap:10px;">
          <div style="padding:10px;border:1px solid var(--border);border-radius:8px;">
            <b>${esc(p.task_a)}</b> (${esc(ta.subtask || "")})<br/>
            <div style="font-size:12px;margin-top:3px;">${fmtBlock(ta.title || "", zta.title)}</div>
          </div>
          <div style="padding:10px;border:1px solid var(--border);border-radius:8px;">
            <b>${esc(p.task_b)}</b> (${esc(tb.subtask || "")})<br/>
            <div style="font-size:12px;margin-top:3px;">${fmtBlock(tb.title || "", ztb.title)}</div>
          </div>
        </div>
      </div>
    `;
  }).join("");
}

function renderAuditTab() {
  const vFull = DATA.audit.splits.v1_full || DATA.audit.splits.v1;
  const v1 = DATA.audit.splits.v1;
  const v0 = DATA.audit.splits.v0;
  document.getElementById("kpi-row").innerHTML = [
    [T("题库规模 (v1_full / Core / v0)", "v1_full / Core / v0"), `${vFull.n_tasks} / ${v1.n_tasks} / ${v0.n_tasks}`],
    [T("原子二值评分项 (Rubrics)", "Atomic Binary Rubrics"), `${vFull.n_rubrics} (${v1.n_rubrics} Core)`],
    [T("首轮最高 Jaccard 相似度", "Max Turn-1 Jaccard"), vFull.max_turn1_jaccard],
    [T("已校验程序化资产 (SHA-256)", "Verified Procedural Assets"), `${DATA.audit.assets.n_sha256_verified} / ${DATA.audit.assets.n_registered}`],
  ].map(([lbl, val]) => `<div class="kpi"><div class="val">${esc(val)}</div><div class="lbl">${esc(lbl)}</div></div>`).join("");

  document.getElementById("taxonomy-card").innerHTML = `
    <h3>${T(`CodeDiT-Bench ${vFull.split}（${vFull.n_tasks} 题）正交子类分布`, `CodeDiT-Bench ${vFull.split} (${vFull.n_tasks} Tasks) Orthogonal Subtask Distribution`)}</h3>
    ${DATA.taxonomy_svg ? `<img src="${DATA.taxonomy_svg}" style="width:100%;max-width:920px;border-radius:8px;display:block;" alt="taxonomy" />` : ""}
  `;

  const rows = (langMode === "en" || !DATA.lit_rows_zh) ? DATA.lit_rows : DATA.lit_rows_zh;
  const headers = langMode === "en"
    ? ["Benchmark", "Venue", "Size", "Pure Code", "Pure DiT", "Hybrid (W3-W6)", "Physics GT", "Multi-Turn UCR", "Re-Compute", "Key Limitation / Gap"]
    : ["基准名称", "年份/出处", "规模", "纯 Code", "纯 DiT", "Hybrid (W3–W6)", "物理真值", "多轮 UCR", "重算代理", "核心盲区 / 与本课题关系"];
  document.getElementById("lit-table").innerHTML = `
    <thead><tr>${headers.map(h => `<th>${esc(h)}</th>`).join("")}</tr></thead>
    <tbody>
      ${rows.map((r, idx) => `<tr class="${idx === rows.length - 1 ? "ours" : ""}">${r.map(c => `<td>${esc(c)}</td>`).join("")}</tr>`).join("")}
    </tbody>
  `;

  const diagRows = (DATA.audit.diagnostic_validation || []).map(d => `
    <tr><td>${esc(d.system_id)}</td><td>${d.n_records}</td><td>${(d.r3_hybrid_track1 * 100).toFixed(1)}%</td><td>${((d.subtasks.R3c_local_coupled_edit || 0) * 100).toFixed(1)}%</td><td>${((d.subtasks.R3d_global_3d_physics || 0) * 100).toFixed(1)}%</td></tr>
  `).join("");
  document.getElementById("diag-card").innerHTML = `
    <h3>${T("CPU 合成对照评估器区分度验证", "Synthetic CPU Evaluator Diagnostic Separation")}</h3>
    <p style="font-size:12px;color:var(--muted-foreground);">${T("验证确定性物理跟踪器与多轮累积保真指标能够清晰区分“精确物理”与“漂移物理”（合成诊断样本，非真实模型跑分）。", "Proves deterministic trackers & cumulative preservation cleanly separate exact vs. drifted physics (synthetic diagnostic fixtures, not model scores).")}</p>
    <table><thead><tr><th>${T("配置", "Profile")}</th><th>${T("样本数", "Clips")}</th><th>${T("R3 均值", "R3 Mean")}</th><th>R3c</th><th>R3d</th></tr></thead><tbody>${diagRows}</tbody></table>
  `;

  document.getElementById("smoke-card").innerHTML = `
    <h3>${T("kemove RTX 3090 真实 MiniMax-H3 先导实测（864×480, 56 帧, 20 步）", "kemove RTX 3090 Real MiniMax-H3 Pilot (864×480, 56f, 20 steps)")}</h3>
    <p style="font-size:12px;color:var(--muted-foreground);">${T("在 kemove GPU 1 实测通过（约 121–123 秒/条，峰值显存 13,186 MiB，温度 75–77°C）。实证表明纯 DiT 在 R2_01 表现优秀，但在 R1_01 公式渲染（RapidOCR mean_cer=0.1716, 未通过）、R3a_02 罗盘序列（RapidOCR mean_cer=0.2500, 未通过）和 R3d_02 抛体物理（Track-1=0.0, 轨迹 RMSE=0.129）上显著失效。", "Verified on kemove GPU 1 (~121-123s/clip, 13,186 MiB peak VRAM, 75-77°C max temp). Proves Pure DiT excels on R2_01 while failing R1_01 formulas (RapidOCR mean_cer=0.1716, passed=false), R3a_02 compass sequence (RapidOCR mean_cer=0.2500, passed=false), and R3d_02 projectile physics (Track-1=0.0, gt_shape_rmse=0.129).")}</p>
    ${(DATA.pilot_telemetry || []).map(p => {
      const uri = (DATA.pilot_sheets || {})[p.task_id];
      const ocr = (DATA.pilot_ocr || {})[p.task_id]?.native_320x178;
      const ocrNote = ocr ? ` | RapidOCR mean_cer=${ocr.mean_cer} hit=${ocr.target_hit_rate} passed=${ocr.passed}` : "";
      return `<div style="margin-bottom:10px;">
        <div style="font-size:12px;font-weight:600;margin-bottom:4px;">${esc(p.task_id)} — ${p.wall_seconds}s | VRAM ${p.telemetry.max_vram_used_mib} MiB | ${p.telemetry.max_temp_c}°C${esc(ocrNote)}</div>
        ${uri ? `<img src="${uri}" style="width:100%;border-radius:6px;" alt="${esc(p.task_id)}" />` : ""}
      </div>`;
    }).join("")}
    ${DATA.smoke_sheet ? `<div style="margin-top:8px;"><div style="font-size:11px;color:var(--muted-foreground);">${T("初始 4 步冒烟测试 (34.22s)：", "Initial 4-step Smoke (34.22s):")}</div><img src="${DATA.smoke_sheet}" style="width:100%;border-radius:6px;" alt="H3 smoke" /></div>` : ""}
  `;
}

// Human Blind-Audit Tab
function renderHumanWorkbench() {
  const t = tasksById[selectedTaskId] || DATA.tasks[0];
  if (!t) return;
  const zt = ZH_TASKS[t.task_id] || {};
  const entry = auditStore[t.task_id] || { verdict: "Pending", notes: "", rubricVotes: {} };
  const reviewedCount = Object.values(auditStore).filter(x => x.verdict && x.verdict !== "Pending").length;
  document.getElementById("audit-progress").textContent = `${T("已审阅", "Reviewed")}: ${reviewedCount} / ${DATA.tasks.length}`;

  const wb = document.getElementById("human-workbench");
  const rubricHtml = t.turns.map(tr => {
    const ztr = (zt.turns && zt.turns[String(tr.turn_id)]) || {};
    const zrub = ztr.rubrics || {};
    return `
      <div style="margin-bottom:10px;">
        <b>${T(`第 ${tr.turn_id} 轮：`, `Turn ${tr.turn_id}:`)}</b> ${fmtBlock(tr.instruction, ztr.instruction)}
        <div style="margin-top:6px;">
          ${tr.rubrics.map(r => {
            const key = `t${tr.turn_id}_${r.id}`;
            const cur = entry.rubricVotes[key] || "Unscored";
            return `<div class="rubric-row">
              <span><code>${esc(key)}</code> [${fmtDim(r.dimension)}] ${fmtBlock(r.question, zrub[r.id])}</span>
              <select data-rkey="${esc(key)}" style="width:140px;flex-shrink:0;padding:4px 6px;border-radius:6px;border:1px solid var(--border);background:var(--background);color:var(--foreground);">
                <option value="Unscored" ${cur==="Unscored"?"selected":""}>${T("未评分", "Unscored")}</option>
                <option value="Clear (Atomic)" ${cur==="Clear (Atomic)"?"selected":""}>${T("清晰 (原子)", "Clear (Atomic)")}</option>
                <option value="Ambiguous" ${cur==="Ambiguous"?"selected":""}>${T("有歧义", "Ambiguous")}</option>
              </select>
            </div>`;
          }).join("")}
        </div>
      </div>
    `;
  }).join("");

  wb.innerHTML = `
    <div class="card">
      <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px;margin-bottom:10px;">
        <h3 style="margin:0;">${T("正在审查：", "Auditing:")} ${esc(t.task_id)} — ${fmtInline(t.title, zt.title)}</h3>
        <select id="h-task-pick" style="width:280px;padding:6px;border-radius:6px;border:1px solid var(--border);background:var(--background);color:var(--foreground);">
          ${DATA.tasks.map(x => {
            const zx = ZH_TASKS[x.task_id] || {};
            const lbl = (langMode === "en" || !zx.title) ? x.title.slice(0, 38) : zx.title.slice(0, 22);
            return `<option value="${esc(x.task_id)}" ${x.task_id===t.task_id?"selected":""}>${esc(x.task_id)} — ${esc(lbl)}</option>`;
          }).join("")}
        </select>
      </div>
      ${rubricHtml}
      <div style="display:grid;grid-template-columns:220px 1fr;gap:12px;margin-top:12px;">
        <div>
          <label style="font-size:12px;color:var(--muted-foreground);">${T("盲审结论", "Blind-Audit Verdict")}</label>
          <select id="h-verdict" style="width:100%;padding:7px;border-radius:6px;border:1px solid var(--border);background:var(--background);color:var(--foreground);">
            ${[["Pending","待审 (Pending)"],["Approve","通过 (Approve)"],["Revise","需修改 (Revise)"],["Drop","剔除 (Drop)"]].map(([v, z]) => `<option value="${v}" ${entry.verdict===v?"selected":""}>${T(z, v)}</option>`).join("")}
          </select>
        </div>
        <div>
          <label style="font-size:12px;color:var(--muted-foreground);">${T("审阅备注（歧义 / 捷径 / 泄露检查）", "Reviewer Notes (ambiguity / shortcut / leak check)")}</label>
          <textarea id="h-notes" rows="2">${esc(entry.notes)}</textarea>
        </div>
      </div>
    </div>
  `;

  document.getElementById("h-task-pick").onchange = e => { selectedTaskId = e.target.value; renderTaskList(); renderHumanWorkbench(); };
  document.getElementById("h-verdict").onchange = e => {
    auditStore[t.task_id] = { ...(auditStore[t.task_id] || { rubricVotes: {} }), verdict: e.target.value };
    saveAudit(); renderHumanWorkbench();
  };
  document.getElementById("h-notes").oninput = e => {
    auditStore[t.task_id] = { ...(auditStore[t.task_id] || { rubricVotes: {}, verdict: "Pending" }), notes: e.target.value };
    saveAudit();
  };
  wb.querySelectorAll("select[data-rkey]").forEach(sel => {
    sel.onchange = () => {
      const cur = auditStore[t.task_id] || { verdict: "Pending", notes: "", rubricVotes: {} };
      cur.rubricVotes = { ...(cur.rubricVotes || {}), [sel.dataset.rkey]: sel.value };
      auditStore[t.task_id] = cur;
      saveAudit();
    };
  });
}

document.getElementById("btn-export-audit").onclick = () => {
  const payload = { exported_at: new Date().toISOString(), total_tasks: DATA.tasks.length, annotations: auditStore };
  const blob = new Blob([JSON.stringify(payload, null, 2)], { type: "application/json" });
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = "human_audit_annotations.json";
  a.click();
};

function renderAll() {
  updateStaticUI();
  renderTaskList();
  renderPairs();
  renderAuditTab();
  renderHumanWorkbench();
}

renderAll();
</script>
</body>
</html>
"""


def main() -> int:
    bundle = collect_bundle()
    out_html = AUDIT_DIR / "benchmark_explorer.html"
    data_js = json.dumps(bundle, ensure_ascii=False).replace("</script>", "<\\/script>")
    out_html.write_text(HTML_TEMPLATE.replace("__DATA_BUNDLE__", data_js), encoding="utf-8")
    print(f"Wrote {out_html.relative_to(ROOT)} ({out_html.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
