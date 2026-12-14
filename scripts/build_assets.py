#!/usr/bin/env python3
"""Deterministically generate 12 procedural multimodal assets and register them in assets/registry.json.

All generated SVG schematics, PNG reference keyframes/dials, and 3D OBJ rigs carry
`license="procedural"` and verifiable SHA-256 checksums conforming to schema/asset.schema.json.
"""

from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path
from typing import Any

import jsonschema
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets"
SCHEMA_PATH = ROOT / "schema" / "asset.schema.json"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _load_font(size: int) -> ImageFont.ImageFont:
    candidates = [
        "C:/Windows/Fonts/consola.ttf",
        "C:/Windows/Fonts/arial.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for p in candidates:
        if Path(p).exists():
            try:
                return ImageFont.truetype(p, size=size)
            except OSError:
                pass
    return ImageFont.load_default()


# ------------------------------------------------------------------ 1. SVG generators

def _gear_path(cx: float, cy: float, r_pitch: float, teeth: int, addendum: float = 7.0) -> str:
    pts: list[str] = []
    steps = teeth * 4
    for i in range(steps):
        ang = 2.0 * math.pi * i / steps
        phase = i % 4
        r = (r_pitch + addendum) if phase in (1, 2) else (r_pitch - addendum * 0.85)
        x = cx + r * math.cos(ang)
        y = cy + r * math.sin(ang)
        cmd = "M" if i == 0 else "L"
        pts.append(f"{cmd}{x:.2f},{y:.2f}")
    pts.append("Z")
    return " ".join(pts)


def build_svgs() -> list[dict[str, str]]:
    out = ASSETS_DIR / "svg"
    out.mkdir(parents=True, exist_ok=True)
    specs: list[tuple[str, Path, str, str]] = []

    # 1) Planetary 3:1 gear schematic
    sun = _gear_path(320, 320, 68, 16, addendum=6.5)
    p1 = _gear_path(320 + 136, 320, 68, 16, addendum=6.5)
    p2 = _gear_path(320 - 68, 320 + 117.78, 68, 16, addendum=6.5)
    p3 = _gear_path(320 - 68, 320 - 117.78, 68, 16, addendum=6.5)
    svg1 = f"""<svg xmlns="http://www.w3.org/2000/svg" width="640" height="640" viewBox="0 0 640 640">
  <rect width="640" height="640" fill="#0d1321"/>
  <circle cx="320" cy="320" r="228" fill="none" stroke="#38bdf8" stroke-width="6" stroke-dasharray="10 6"/>
  <circle cx="320" cy="320" r="210" fill="none" stroke="#1e293b" stroke-width="18"/>
  <path d="{sun}" fill="#f59e0b" fill-opacity="0.25" stroke="#fbbf24" stroke-width="3"/>
  <path d="{p1}" fill="#38bdf8" fill-opacity="0.22" stroke="#38bdf8" stroke-width="2.5"/>
  <path d="{p2}" fill="#38bdf8" fill-opacity="0.22" stroke="#38bdf8" stroke-width="2.5"/>
  <path d="{p3}" fill="#38bdf8" fill-opacity="0.22" stroke="#38bdf8" stroke-width="2.5"/>
  <circle cx="320" cy="320" r="16" fill="#fbbf24"/>
  <text x="32" y="48" fill="#e2e8f0" font-family="monospace" font-size="22" font-weight="bold">PLANETARY GEAR 3:1 RATIO</text>
  <text x="32" y="608" fill="#94a3b8" font-family="monospace" font-size="16">SUN Z=16 | PLANET Z=16 | RING Z=48</text>
</svg>
"""
    p = out / "planetary_gear_3to1.svg"
    p.write_text(svg1, encoding="utf-8")
    specs.append((
        "A_svg_planetary_gear",
        p,
        "svg",
        "Procedural 3:1 planetary gear vector schematic (Sun Z=16, Planet Z=16, Ring Z=48).",
    ))

    # 2) Brand emblem SVG
    svg2 = """<svg xmlns="http://www.w3.org/2000/svg" width="640" height="640" viewBox="0 0 640 640">
  <rect width="640" height="640" fill="#090d16"/>
  <polygon points="320,90 520,205 520,435 320,550 120,435 120,205" fill="#111827" stroke="#38bdf8" stroke-width="8"/>
  <polygon points="320,145 470,232 470,408 320,495 170,408 170,232" fill="none" stroke="#818cf8" stroke-width="4"/>
  <ellipse cx="320" cy="320" rx="165" ry="56" transform="rotate(-24 320 320)" fill="none" stroke="#fbbf24" stroke-width="5"/>
  <circle cx="320" cy="320" r="34" fill="#38bdf8"/>
  <text x="320" y="596" text-anchor="middle" fill="#f8fafc" font-family="monospace" font-size="28" letter-spacing="6">AETHER LABS</text>
</svg>
"""
    p = out / "aether_labs_emblem.svg"
    p.write_text(svg2, encoding="utf-8")
    specs.append((
        "A_svg_brand_emblem",
        p,
        "svg",
        "High-contrast geometric hexagonal emblem with orbital ring for brand identity and motion-graphics tasks.",
    ))

    # 3) Aerospace HUD reticle SVG
    ticks = []
    for offset in (-120, -60, 60, 120):
        y = 360 + offset
        ticks.append(f'<line x1="550" y1="{y}" x2="600" y2="{y}" stroke="#22c55e" stroke-width="2.5"/>')
        ticks.append(f'<line x1="680" y1="{y}" x2="730" y2="{y}" stroke="#22c55e" stroke-width="2.5"/>')
    svg3 = f"""<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720" viewBox="0 0 1280 720">
  <rect width="1280" height="720" fill="#06120e" fill-opacity="0.0"/>
  <path d="M80,140 L80,80 L140,80 M1140,80 L1200,80 L1200,140 M80,580 L80,640 L140,640 M1140,640 L1200,640 L1200,580" fill="none" stroke="#22c55e" stroke-width="4"/>
  <circle cx="640" cy="360" r="88" fill="none" stroke="#22c55e" stroke-width="2" stroke-dasharray="8 8"/>
  <line x1="610" y1="360" x2="670" y2="360" stroke="#22c55e" stroke-width="2.5"/>
  <line x1="640" y1="330" x2="640" y2="390" stroke="#22c55e" stroke-width="2.5"/>
  {"".join(ticks)}
  <text x="108" y="122" fill="#4ade80" font-family="monospace" font-size="24">ALT 142.8 m | SPD 12.4 m/s</text>
  <text x="108" y="618" fill="#4ade80" font-family="monospace" font-size="22">TEMP 93.5 C | LOCK NOMINAL</text>
</svg>
"""
    p = out / "aerospace_hud_reticle.svg"
    p.write_text(svg3, encoding="utf-8")
    specs.append((
        "A_svg_hud_reticle",
        p,
        "svg",
        "1280x720 transparent aerospace HUD reticle overlay with telemetry brackets and calibrated ticks.",
    ))

    # 4) Snell prism diagram SVG
    svg4 = """<svg xmlns="http://www.w3.org/2000/svg" width="800" height="500" viewBox="0 0 800 500">
  <rect width="800" height="500" fill="#0f172a"/>
  <polygon points="400,90 590,410 210,410" fill="#38bdf8" fill-opacity="0.18" stroke="#bae6fd" stroke-width="4"/>
  <line x1="70" y1="295" x2="305" y2="250" stroke="#ffffff" stroke-width="5"/>
  <line x1="305" y1="250" x2="495" y2="250" stroke="#e2e8f0" stroke-width="4"/>
  <line x1="495" y1="250" x2="730" y2="292" stroke="#ef4444" stroke-width="3.5"/>
  <line x1="495" y1="250" x2="730" y2="322" stroke="#22c55e" stroke-width="3.5"/>
  <line x1="495" y1="250" x2="730" y2="354" stroke="#8b5cf6" stroke-width="3.5"/>
  <text x="36" y="48" fill="#f1f5f9" font-family="monospace" font-size="22">SNELL PRISM n = 1.52 | APEX 60 DEG</text>
</svg>
"""
    p = out / "snell_prism_n152.svg"
    p.write_text(svg4, encoding="utf-8")
    specs.append((
        "A_svg_snell_prism",
        p,
        "svg",
        "Equilateral 60-deg optical prism refraction diagram (n=1.52) with separated RGB dispersion rays.",
    ))
    return _pack_records(specs)


# ------------------------------------------------------------------ 2. PNG generators

def build_images() -> list[dict[str, str]]:
    out = ASSETS_DIR / "images"
    out.mkdir(parents=True, exist_ok=True)
    specs: list[tuple[str, Path, str, str]] = []
    f_big = _load_font(34)
    f_med = _load_font(24)
    f_small = _load_font(18)

    # 1) Isometric blueprint start keyframe (1280x720)
    img1 = Image.new("RGB", (1280, 720), (12, 24, 48))
    d1 = ImageDraw.Draw(img1)
    for x in range(0, 1280, 64):
        d1.line([(x, 0), (x, 720)], fill=(25, 52, 92), width=1)
    for y in range(0, 720, 64):
        d1.line([(0, y), (1280, y)], fill=(25, 52, 92), width=1)
    cx, cy = 640, 390
    pts_top = [(cx, cy - 160), (cx + 180, cy - 70), (cx, cy + 20), (cx - 180, cy - 70)]
    pts_bot = [(cx, cy), (cx + 180, cy + 90), (cx, cy + 180), (cx - 180, cy + 90)]
    d1.polygon(pts_top, outline=(96, 205, 255), width=4)
    d1.polygon(pts_bot, outline=(56, 152, 220), width=3)
    for a, b in zip(pts_top, pts_bot):
        d1.line([a, b], fill=(96, 205, 255), width=3)
    d1.rectangle([36, 28, 560, 76], fill=(16, 36, 68), outline=(96, 205, 255), width=2)
    d1.text((52, 40), "PHASE 01 // ARCHITECTURAL WIREFRAME", fill=(224, 244, 255), font=f_med)
    p = out / "isometric_blueprint_start.png"
    img1.save(p)
    specs.append((
        "A_img_start_blueprint",
        p,
        "image",
        "1280x720 isometric architectural blueprint start keyframe for R3b wireframe-to-photoreal morphing.",
    ))

    # 2) Geometric crest end lock frame (1280x720)
    img2 = Image.new("RGB", (1280, 720), (15, 19, 28))
    d2 = ImageDraw.Draw(img2)
    cx, cy, r = 640, 320, 145
    oct_pts = [
        (cx + r * math.cos(math.pi / 8 + k * math.pi / 4), cy + r * math.sin(math.pi / 8 + k * math.pi / 4))
        for k in range(8)
    ]
    d2.polygon(oct_pts, fill=(24, 34, 52), outline=(250, 204, 21), width=6)
    d2.ellipse([cx - 68, cy - 68, cx + 68, cy + 68], outline=(56, 189, 248), width=5)
    d2.text((345, 535), "QUANTUM OPTICS LAB // 2026", fill=(248, 250, 252), font=f_big)
    p = out / "geometric_crest_end.png"
    img2.save(p)
    specs.append((
        "A_img_end_logo_lock",
        p,
        "image",
        "1280x720 geometric emblem end-frame lock reference with crisp typography for R3b.",
    ))

    # 3) Precision graduated rotary dial (1024x1024)
    img3 = Image.new("RGB", (1024, 1024), (24, 27, 34))
    d3 = ImageDraw.Draw(img3)
    cx, cy = 512, 512
    d3.ellipse([112, 112, 912, 912], fill=(42, 47, 58), outline=(170, 180, 195), width=8)
    d3.ellipse([152, 152, 872, 872], fill=(18, 22, 28), outline=(90, 102, 118), width=3)
    for deg in range(-150, 151, 15):
        rad = math.radians(deg - 90)
        r_outer = 345
        r_inner = 305 if deg % 30 == 0 else 325
        w_line = 5 if deg % 30 == 0 else 2
        d3.line(
            [(cx + r_inner * math.cos(rad), cy + r_inner * math.sin(rad)),
             (cx + r_outer * math.cos(rad), cy + r_outer * math.sin(rad))],
            fill=(235, 240, 248),
            width=w_line,
        )
        if deg % 60 == 0:
            val = deg + 150
            rx, ry = cx + 265 * math.cos(rad) - 18, cy + 265 * math.sin(rad) - 12
            d3.text((rx, ry), str(val), fill=(125, 211, 252), font=f_small)
    needle_rad = math.radians(30 - 90)  # pointer at 180 mark
    d3.line([(cx, cy), (cx + 285 * math.cos(needle_rad), cy + 285 * math.sin(needle_rad))], fill=(239, 68, 68), width=9)
    d3.ellipse([cx - 26, cy - 26, cx + 26, cy + 26], fill=(226, 232, 240), outline=(71, 85, 105), width=4)
    d3.rectangle([372, 660, 652, 725], fill=(8, 16, 12), outline=(52, 211, 153), width=3)
    d3.text((408, 678), "24.50 kPa", fill=(74, 222, 128), font=f_big)
    p = out / "precision_rotary_dial.png"
    img3.save(p)
    specs.append((
        "A_img_graduated_dial",
        p,
        "image",
        "1024x1024 CNC graduated pressure dial with red indicator and digital 24.50 kPa window for R3c local edit tasks.",
    ))

    # 4) Courtyard 1m calibration grid (1280x720)
    img4 = Image.new("RGB", (1280, 720), (218, 228, 242))
    d4 = ImageDraw.Draw(img4)
    d4.rectangle([0, 560, 1280, 720], fill=(140, 128, 114))
    d4.line([(0, 560), (1280, 560)], fill=(55, 48, 42), width=4)
    px_per_m = 220
    # 1-meter vertical wooden calibration pole at x=120
    d4.rectangle([108, 560 - px_per_m, 132, 560], fill=(154, 101, 52), outline=(45, 30, 18), width=3)
    d4.line([(92, 560 - px_per_m), (148, 560 - px_per_m)], fill=(220, 38, 38), width=3)
    d4.text((156, 560 - px_per_m - 12), "1.00 m CAL POLE", fill=(30, 41, 59), font=f_small)
    for m_mark in range(0, 5):
        xm = 220 + m_mark * px_per_m
        d4.line([(xm, 545), (xm, 578)], fill=(15, 23, 42), width=3)
        d4.text((xm - 16, 586), f"{m_mark}m", fill=(15, 23, 42), font=f_med)
    p = out / "calibration_pole_grid.png"
    img4.save(p)
    specs.append((
        "A_img_courtyard_scale",
        p,
        "image",
        "1280x720 metric spatial calibration background with 1.00m vertical pole and 0-4m baseline markers.",
    ))
    return _pack_records(specs)


# ------------------------------------------------------------------ 3. OBJ mesh generators

def _box_mesh(x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, offset: int = 1) -> tuple[list[str], list[str], int]:
    verts = [
        (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
        (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1),
    ]
    tris = [
        (0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7),
        (0, 1, 5), (0, 5, 4), (1, 2, 6), (1, 6, 5),
        (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7),
    ]
    v_lines = [f"v {x:.5f} {y:.5f} {z:.5f}" for x, y, z in verts]
    f_lines = [f"f {a + offset} {b + offset} {c + offset}" for a, b, c in tris]
    return v_lines, f_lines, offset + len(verts)


def _gear_obj(teeth: int, r_pitch: float, thickness: float, cx: float, cy: float, offset: int = 1) -> tuple[list[str], list[str], int]:
    n = teeth * 4
    z0, z1 = -thickness / 2.0, thickness / 2.0
    v_lines: list[str] = []
    f_lines: list[str] = []
    for z in (z0, z1):
        for i in range(n):
            ang = 2.0 * math.pi * i / n
            r = r_pitch + (0.06 if (i % 4) in (1, 2) else -0.05)
            v_lines.append(f"v {cx + r * math.cos(ang):.5f} {cy + r * math.sin(ang):.5f} {z:.5f}")
    c0_idx = offset + 2 * n
    c1_idx = c0_idx + 1
    v_lines.append(f"v {cx:.5f} {cy:.5f} {z0:.5f}")
    v_lines.append(f"v {cx:.5f} {cy:.5f} {z1:.5f}")
    for i in range(n):
        j = (i + 1) % n
        a0, b0 = offset + i, offset + j
        a1, b1 = offset + n + i, offset + n + j
        f_lines.append(f"f {c0_idx} {b0} {a0}")
        f_lines.append(f"f {c1_idx} {a1} {b1}")
        f_lines.append(f"f {a0} {b0} {b1}")
        f_lines.append(f"f {a0} {b1} {a1}")
    return v_lines, f_lines, offset + 2 * n + 2


def build_meshes() -> list[dict[str, str]]:
    out = ASSETS_DIR / "meshes"
    out.mkdir(parents=True, exist_ok=True)
    specs: list[tuple[str, Path, str, str]] = []

    # 1) 30-degree inclined ramp + sliding block
    th = math.radians(30.0)
    lx, ly = 4.0 * math.cos(th), 4.0 * math.sin(th)
    verts_ramp = [
        (0.0, 0.0, -0.4), (lx, 0.0, -0.4), (0.0, ly, -0.4),
        (0.0, 0.0, 0.4), (lx, 0.0, 0.4), (0.0, ly, 0.4),
    ]
    tris_ramp = [
        (1, 2, 3), (4, 6, 5),
        (1, 3, 6), (1, 6, 4),
        (3, 2, 5), (3, 5, 6),
        (1, 4, 5), (1, 5, 2),
    ]
    v_b, f_b, _ = _box_mesh(0.25, 0.55, ly * 0.85, ly * 0.85 + 0.25, -0.15, 0.15, offset=7)
    lines = ["# 30-deg inclined plane rig (4.0 m ramp + sliding block)"]
    lines.extend(f"v {x:.5f} {y:.5f} {z:.5f}" for x, y, z in verts_ramp)
    lines.extend(f"f {a} {b} {c}" for a, b, c in tris_ramp)
    lines.extend(v_b)
    lines.extend(f_b)
    p = out / "incline_30deg_rig.obj"
    p.write_text("\n".join(lines) + "\n", encoding="utf-8")
    specs.append((
        "A_mesh_incline_30deg",
        p,
        "mesh",
        "Procedural 30-degree inclined plane (4.0m length) with upper sliding block OBJ rig.",
    ))

    # 2) 3:1 meshed spur gear pair
    v1, f1, nxt = _gear_obj(12, 0.30, 0.12, 0.0, 0.0, offset=1)
    v2, f2, _ = _gear_obj(36, 0.90, 0.12, 1.20, 0.0, offset=nxt)
    p = out / "spur_gear_pair_3to1.obj"
    p.write_text(
        "\n".join(["# 3:1 Spur gear pair (Z1=12, Z2=36)"] + v1 + v2 + ["o gear_12"] + f1 + ["o gear_36"] + f2) + "\n",
        encoding="utf-8",
    )
    specs.append((
        "A_mesh_gear_3to1",
        p,
        "mesh",
        "Watertight procedural 3:1 spur gear pair OBJ mesh (Z1=12, Z2=36, center distance 1.20m).",
    ))

    # 3) 1.0m pendulum rig
    vx0, fx0, nxt = _box_mesh(-0.4, 0.4, 1.35, 1.45, -0.15, 0.15, offset=1)
    vx1, fx1, nxt = _box_mesh(-0.02, 0.02, 0.35, 1.35, -0.02, 0.02, offset=nxt)
    vx2, fx2, _ = _box_mesh(-0.08, 0.08, 0.19, 0.35, -0.08, 0.08, offset=nxt)
    p = out / "pendulum_1m_rig.obj"
    p.write_text("\n".join(["# 1.00m calibration pendulum rig"] + vx0 + vx1 + vx2 + fx0 + fx1 + fx2) + "\n", encoding="utf-8")
    specs.append((
        "A_mesh_pendulum_rig",
        p,
        "mesh",
        "Procedural 1.00m laboratory pendulum gantry and bob OBJ mesh for R3c/R3d.",
    ))

    # 4) Equilateral 60-degree glass prism
    h_p = math.sqrt(3.0) / 2.0
    p_verts = [
        (-0.5, 0.0, -0.4), (0.5, 0.0, -0.4), (0.0, h_p, -0.4),
        (-0.5, 0.0, 0.4), (0.5, 0.0, 0.4), (0.0, h_p, 0.4),
    ]
    p_tris = [(1, 2, 3), (4, 6, 5), (1, 3, 6), (1, 6, 4), (3, 2, 5), (3, 5, 6), (1, 4, 5), (1, 5, 2)]
    v_ped, f_ped, _ = _box_mesh(-0.35, 0.35, -0.25, 0.0, -0.35, 0.35, offset=7)
    p_lines = ["# 60-deg equilateral optical prism on pedestal"]
    p_lines.extend(f"v {x:.5f} {y:.5f} {z:.5f}" for x, y, z in p_verts)
    p_lines.extend(f"f {a} {b} {c}" for a, b, c in p_tris)
    p_lines.extend(v_ped)
    p_lines.extend(f_ped)
    p = out / "equilateral_prism_60deg.obj"
    p.write_text("\n".join(p_lines) + "\n", encoding="utf-8")
    specs.append((
        "A_mesh_optical_prism",
        p,
        "mesh",
        "Equilateral 60-degree optical glass prism and pedestal 3D OBJ mesh for R3d refraction task.",
    ))
    return _pack_records(specs)


def _pack_records(specs: list[tuple[str, Path, str, str]]) -> list[dict[str, str]]:
    out = []
    for asset_id, path, atype, desc in specs:
        out.append({
            "asset_id": asset_id,
            "type": atype,
            "path": path.relative_to(ROOT).as_posix(),
            "license": "procedural",
            "sha256": sha256_file(path),
            "description": desc,
        })
    return out


def main() -> int:
    records = build_svgs() + build_images() + build_meshes()
    registry: dict[str, Any] = {
        "schema_version": "1.0",
        "assets": records,
    }
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    jsonschema.validate(instance=registry, schema=schema)
    reg_path = ASSETS_DIR / "registry.json"
    reg_path.write_text(json.dumps(registry, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Generated {len(records)} procedural assets -> {reg_path.relative_to(ROOT)}")
    for r in records:
        print(f"  {r['asset_id']:24s} [{r['type']:5s}] {r['path']} ({r['sha256'][:12]}...)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
