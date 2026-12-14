"""Generate CodeDiT-Bench v1 (60 Core hand-crafted frontier tasks + 8 Minimal-Contrast Capability-Flip Pairs).

Combines 30 base tasks from `scripts/task_seed_defs.py` with 30 brand-new orthogonal frontier tasks
preserving the exact 20% / 20% / 60% regime ratio across all 11 subtasks:
  - R1_pure_code : 12 tasks (R1a:3, R1b:3, R1c:3, R1d:3)
  - R2_pure_dit  : 12 tasks (R2a:4, R2b:4, R2c:4)
  - R3_hybrid    : 36 tasks (R3a:9, R3b:8, R3c:10, R3d:9)

Outputs:
  - tasks/v1/<task_id>.json
  - tasks/v1/manifest.jsonl (public, GT/hypothesis stripped)
  - tasks/v1/contrast_pairs.json (8 minimal-contrast capability-flip pairs)
"""
from __future__ import annotations

import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).parent
sys.path.insert(0, str(ROOT / "eval"))

from scripts import task_seed_defs  # noqa: E402
import physics_gt as P  # noqa: E402

cons = task_seed_defs.cons
rub = task_seed_defs.rub
axes = task_seed_defs.axes
ffa = task_seed_defs.ffa
task = task_seed_defs.task
one = task_seed_defs.one

OUT_V1 = ROOT / "tasks" / "v1"
OUT_V1.mkdir(parents=True, exist_ok=True)

# Precompute verified analytic / RK4 numbers for new physics tasks
_BOUNCE_R3D05 = P.bounce(h0_m=1.8, e=0.75, g=9.81)
_PROJ_R3D06 = P.projectile(v0=7.5, angle_deg=35, g=9.81, h0=0.0)
_INC_R3D07 = P.incline(theta_deg=30, mu=0.15, g=9.81, length_m=2.5)
_COLL_R3D09 = P.elastic_collision_1d(m1=0.30, m2=0.15, v1=2.4, v2=0.0, x1=0.25, x2=1.20, radius=0.03)

NEW_TASKS = []

# =========================================================================
# New R1 Pure-Code Tasks (+6 -> total 12)
# =========================================================================
NEW_TASKS.append(task(
    "R1_07", "R1_pure_code", "R1a_stem_derivation",
    axes(["text_formula", "count_order"], ["clean_typography"], dur="12-15s"),
    "Scaled dot-product attention matrix & softmax row normalization walkthrough",
    one(
        "On a dark obsidian grid, show two crisp 3x3 numeric matrices 'Q' and 'K^T' multiplying step by step to highlight each dot product, then dividing by 'sqrt(d_k) = 2.0' and applying row-wise softmax into a probability heatmap whose bottom row displays exact normalized weights '[0.09, 0.24, 0.67]' summing to '1.00'.",
        [
            cons("c1", "text", {"strings": ["sqrt(d_k) = 2.0", "[0.09, 0.24, 0.67]", "1.00"], "exact": True}, "ocr", {"cer_max": 0.03}),
            cons("c2", "vlm_checklist", {"items": ["3x3 grids clearly aligned", "highlighted active row and column during multiply", "softmax heatmap rows sum to 1.00"]}, "vlm"),
        ],
        [
            rub("r1", "Are all matrix cells crisp 3x3 aligned digits without overlapping fonts?", "controllability"),
            rub("r2", "Does 'sqrt(d_k) = 2.0' render accurately throughout normalization?", "controllability"),
            rub("r3", "Does the bottom probability row show '[0.09, 0.24, 0.67]' cleanly?", "controllability"),
            rub("r4", "Do row/column highlights visibly trace matrix multiplication order?", "physics"),
            rub("r5", "Is background slate high-contrast and free of visual noise?", "realism"),
        ],
    ),
    ["ocr_cer", "state_accuracy"], ["vlm_aesthetic"],
    ffa("Straightforward 2D math visualization engine syntax.", "Pure DiT scrambles dense 3x3 numeric tables and loses arithmetic correspondence across steps.", ["C"]),
    (["C"], ["D"], "Dense symbolic matrix arithmetic breaks pure pixel diffusion."),
    dur=12, fps=24,
))

NEW_TASKS.append(task(
    "R1_08", "R1_pure_code", "R1b_data_infographic",
    axes(["text_formula", "count_order"], ["clean_typography"], dur="8-10s"),
    "Horizontal racing bar chart of clean-grid solar capacity across 5 regions",
    one(
        "Minimalist light editorial chart background displaying an animated horizontal bar chart racing smoothly from year '2016' to '2026' across five labeled bars: 'CHINA 887 GW', 'EU-27 338 GW', 'USA 224 GW', 'INDIA 102 GW', and 'JAPAN 96 GW' at final frame, with vertical gridlines every 200 GW.",
        [
            cons("c1", "text", {"strings": ["CHINA 887 GW", "EU-27 338 GW", "USA 224 GW", "INDIA 102 GW", "JAPAN 96 GW"], "exact": True}, "ocr", {"cer_max": 0.04}),
            cons("c2", "count", {"what": "bars", "value": 5}, "program"),
        ],
        [
            rub("r1", "Are exactly five clean horizontal bars rendered with smooth year interpolation from 2016 to 2026?", "controllability"),
            rub("r2", "Do bar lengths strictly follow proportional ordering (887 > 338 > 224 > 102 > 96)?", "controllability"),
            rub("r3", "Are all five country labels and GW values legible without clipping?", "controllability"),
            rub("r4", "Do 200 GW gridlines stay sharp and stationary?", "controllability"),
            rub("r5", "Is the editorial typography crisp and cleanly spaced?", "realism"),
        ],
    ),
    ["ocr_cer", "bar_ratio_error"], ["vlm_aesthetic"],
    ffa("Programmatic charting handles bar interpolation and dynamic labels trivially.", "Pure DiT breaks monotonic bar-length-to-number proportionality and corrupts text digits during motion.", ["C"]),
    (["C"], ["D"], "Quantitative dynamic bar proportions vs OCR fidelity."),
    dur=9, fps=24,
))

NEW_TASKS.append(task(
    "R1_09", "R1_pure_code", "R1b_data_infographic",
    axes(["geometry_kinematics", "text_formula"], ["clean_typography"], dur="5s", asset="svg"),
    "Vector geometric hexagon emblem assembly with parametric coordinate callouts",
    one(
        "Starting from the exact vector coordinates of the reference hexagonal orbital emblem on a dark slate grid, animate six symmetric outer vertices snapping into place at 60-degree intervals as the golden elliptical ring rotates smoothly by 24 degrees to lock around the cyan core, fading in crisp spaced letters 'AETHER LABS' and 'VER 2.60' below.",
        [
            cons("c1", "text", {"strings": ["AETHER LABS", "VER 2.60"], "exact": True}, "ocr", {"cer_max": 0.02}),
            cons("c2", "vlm_checklist", {"items": ["exact hexagonal symmetry", "tilted elliptical ring intersects cleanly", "clean dark slate vector background"]}, "vlm"),
        ],
        [
            rub("r1", "Does the assembled emblem form a symmetric regular hexagon around a centered cyan circle?", "controllability"),
            rub("r2", "Are the typography strings 'AETHER LABS' and 'VER 2.60' razor-sharp and centered?", "controllability"),
            rub("r3", "Does the golden orbital ellipse lock smoothly without wobbling or breaking geometry?", "controllability"),
            rub("r4", "Are vertex snapping strokes synchronized evenly?", "physics"),
            rub("r5", "Is the vector aesthetic clean with zero raster aliasing?", "realism"),
        ],
    ),
    ["ocr_cer", "shape_symmetry"], ["vlm_aesthetic"],
    ffa("Trivial SVG / geometric spline keyframing.", "Pure DiT struggles to match exact SVG hexagon coordinates and crisp monospace branding.", ["C", "H4"]),
    (["C"], ["D"], "Vector coordinate brand assembly (paired in CP_03 against photoreal architectural morph R3b_05)."),
    dur=5, fps=24, asset_ids=["A_svg_brand_emblem"],
))

NEW_TASKS.append(task(
    "R1_10", "R1_pure_code", "R1c_ui_motion_graphics",
    axes(["text_formula", "count_order"], ["clean_typography"], dur="12-15s"),
    "Interactive SQL query plan stepper across SCAN, HASH JOIN, and LIMIT stages",
    one(
        "Clean split-pane database debugger UI over 12 seconds: left panel highlights a 4-line SQL query line by line while the right operator tree lights up sequentially: 0-4s 'SEQ SCAN orders (1,200 rows)', 4-8s 'HASH JOIN users (340 rows)', 8-12s 'TOP-K SORT -> 42 ROWS OUT', keeping row badge counters razor-sharp.",
        [
            cons("c1", "text", {"strings": ["SEQ SCAN orders", "HASH JOIN users", "42 ROWS OUT"], "exact": True}, "ocr", {"cer_max": 0.03}),
            cons("c2", "vlm_checklist", {"items": ["3 sequential active node highlights", "table preview rows update cleanly per operator", "zero UI flicker"]}, "vlm"),
        ],
        [
            rub("r1", "Do all three operator labels ('SEQ SCAN orders', 'HASH JOIN users', '42 ROWS OUT') render crisply?", "controllability"),
            rub("r2", "Do active highlights transition sequentially across the three stages over 12 seconds?", "controllability"),
            rub("r3", "Are both left SQL pane and right node tree cleanly aligned without overflow?", "controllability"),
            rub("r4", "Do numeric counts (1,200 -> 340 -> 42) stay readable without digit corruption?", "controllability"),
            rub("r5", "Does the UI look modern, steady, and flicker-free?", "realism"),
        ],
    ),
    ["ocr_cer", "timing_acc"], ["vlm_aesthetic"],
    ffa("Code-driven UI timelines render exact DOM states deterministically.", "Pure DiT hallucinates unreadable small SQL text and violates state sequencing.", ["C"]),
    (["C"], ["D"], "State-machine UI walkthrough with exact numeric row badges."),
    dur=12, fps=24,
))

NEW_TASKS.append(task(
    "R1_11", "R1_pure_code", "R1c_ui_motion_graphics",
    axes(["text_formula", "count_order"], ["clean_typography"], dur="8-10s"),
    "Responsive three-step checkout price arithmetic state machine",
    one(
        "Minimalist light UI screen showing a 3-step stepper header ('1. CART' -> '2. SHIPPING' -> '3. PAID'). When step 2 activates at 3s, an Express Courier toggle switches on, updating the crisp itemized ledger from '$128.00 + $0.00 = $128.00' to '$128.00 + $12.00 = $140.00' before step 3 stamps 'ORDER CONFIRMED' in green.",
        [
            cons("c1", "text", {"strings": ["$128.00", "$12.00", "$140.00", "ORDER CONFIRMED"], "exact": True}, "ocr", {"cer_max": 0.03}),
            cons("c2", "vlm_checklist", {"items": ["3 stepper nodes progress cleanly", "toggle switch state visually flips", "arithmetic equation updates consistently"]}, "vlm"),
        ],
        [
            rub("r1", "Do stepper indicators '1. CART', '2. SHIPPING', '3. PAID' activate in exact order?", "controllability"),
            rub("r2", "Does the ledger arithmetically update to '$128.00 + $12.00 = $140.00' when Express turns on?", "controllability"),
            rub("r3", "Is 'ORDER CONFIRMED' stamped crisply in the final step?", "controllability"),
            rub("r4", "Do toggle animations and layout margins remain pixel-stable?", "controllability"),
            rub("r5", "Is contrast crisp across all UI labels?", "realism"),
        ],
    ),
    ["ocr_cer", "state_accuracy"], ["vlm_aesthetic"],
    ffa("Deterministic UI state machine.", "Pure DiT fails arithmetic consistency ($128+$12=$140) and corrupts currency glyphs.", ["C"]),
    (["C"], ["D"], "Arithmetic currency ledger + multi-state UI."),
    dur=9, fps=24,
))

NEW_TASKS.append(task(
    "R1_12", "R1_pure_code", "R1d_cad_kinematics",
    axes(["geometry_kinematics", "count_order", "text_formula"], ["clean_typography"], dur="12-15s"),
    "Six-slot Geneva drive intermittent indexing mechanism",
    one(
        "Top-down 2D CAD vector view on white drafting paper: a rotating brass drive crank turns smoothly at a constant 1 revolution every 2 seconds, engaging a 6-slot steel Maltese wheel. Over 12 seconds the wheel indexes exactly 6 discrete 60-degree jumps separated by crisp stationary dwell intervals, while a top-right counter steps 'INDEX: 1/6' through 'INDEX: 6/6'.",
        [
            cons("c1", "text", {"strings": ["INDEX: 1/6", "INDEX: 6/6"], "exact": True}, "ocr", {"cer_max": 0.03}),
            cons("c2", "count", {"what": "slots", "value": 6}, "program"),
            cons("c3", "vlm_checklist", {"items": ["6 symmetric slots on driven wheel", "wheel locks completely stationary during dwell phase", "crank pin cleanly enters and exits slots"]}, "vlm"),
        ],
        [
            rub("r1", "Does the driven Geneva wheel have 6 evenly spaced radial slots and crescent locking arcs?", "controllability"),
            rub("r2", "Does the driven wheel pause completely motionless during the non-contact dwell arcs?", "physics"),
            rub("r3", "Does the wheel rotate 60 degrees per pin pass across 6 steps?", "physics"),
            rub("r4", "Does the counter step cleanly from 'INDEX: 1/6' to 'INDEX: 6/6'?", "controllability"),
            rub("r5", "Is CAD linework sharp with zero interpenetration?", "realism"),
        ],
    ),
    ["kinematic_error", "ocr_cer"], ["vlm_aesthetic"],
    ffa("Parametric trigonometric kinematics directly describe Geneva pin-slot engagement.", "Pure DiT fails zero-velocity dwell intervals and smears radial slot count across turns.", ["C"]),
    (["C"], ["D"], "Intermittent locking kinematics + synchronized step counter."),
    dur=12, fps=24,
))

# =========================================================================
# New R2 Pure-DiT Tasks (+6 -> total 12)
# =========================================================================
NEW_TASKS.append(task(
    "R2_07", "R2_pure_dit", "R2a_human_acting",
    axes(["none"], ["human_anatomy", "fluid_fire_smoke", "photoreal_lighting"], coup="none", dur="8-10s"),
    "Ceramicist centering spinning wet porcelain clay with focused hands",
    one(
        "Intimate workshop close-up under warm north-facing window light: a ceramicist in a linen apron shapes a tall slender porcelain vase on a spinning potter's wheel. Show glossy wet clay slip gleaming under fingers, subtle palm and thumb counter-pressure lifting the rim smoothly upward, fine clay droplets on forearms, and calm focused breathing.",
        [
            cons("c1", "vlm_checklist", {"items": ["anatomically coherent hands pressing clay", "smooth symmetric upward clay wall formation", "realistic wet slip sheen and cloth texture"]}, "vlm"),
        ],
        [
            rub("r1", "Do both hands maintain realistic five-finger anatomy wrapped around the spinning clay?", "realism"),
            rub("r2", "Does the porcelain rim glide smoothly upward without wobbling or melting artifacts?", "realism"),
            rub("r3", "Are wet slip highlights and moisture droplets on skin photorealistic?", "realism"),
            rub("r4", "Do linen apron folds and ceramicist posture stay coherent over 8 seconds?", "preservation"),
            rub("r5", "Is window lighting soft and natural across skin and clay?", "realism"),
        ],
    ),
    ["anatomy_score"], ["videoscore2", "vbench2_human_fidelity"],
    ffa("Deformable wet visco-plastic clay + multi-finger skin contact is vastly complex to code procedurally.", "Strength area of frontier Pure DiT: tactile organic hand-clay dynamics.", ["D"]),
    (["D"], ["C"], "Organic deformable clay under multi-finger human contact breaks Pure Code."),
    dur=8, fps=24,
))

NEW_TASKS.append(task(
    "R2_08", "R2_pure_dit", "R2a_human_acting",
    axes(["none"], ["human_anatomy", "photoreal_lighting", "material_refraction"], coup="none", dur="8-10s"),
    "Jazz saxophonist improvising beneath moody amber club spotlight",
    one(
        "Shallow depth-of-field medium shot in a dim basement jazz club: a tenor saxophonist with eyes half-closed performs an expressive solo. Capture rapid natural finger movement across brass keywork, puffed cheeks and embouchure tension, warm amber rim-light reflecting off lacquered brass curves, and drifting ambient haze.",
        [
            cons("c1", "vlm_checklist", {"items": ["expressive musician face and embouchure", "believable finger keywork articulation", "authentic lacquered brass reflections and bokeh"]}, "vlm"),
        ],
        [
            rub("r1", "Do facial cheeks, brow tension, and mouthpiece contact look human and natural?", "realism"),
            rub("r2", "Do fingers articulate saxophone keys naturally without merging into brass rods?", "realism"),
            rub("r3", "Are specular amber highlights along the curved brass bell realistic?", "realism"),
            rub("r4", "Does club haze drift organically through the rim light?", "realism"),
            rub("r5", "Is instrument geometry and musician identity stable across the clip?", "preservation"),
        ],
    ),
    ["anatomy_score"], ["videoscore2", "vbench2_human_fidelity"],
    ffa("Photoreal facial embouchure, articulated human hands, and atmospheric stage haze break Pure Code.", "Pure DiT excels at musical human performance and specular lighting.", ["D"]),
    (["D"], ["C"], "Human musical expression + fine brass speculars."),
    dur=8, fps=24,
))

NEW_TASKS.append(task(
    "R2_09", "R2_pure_dit", "R2b_organic_fluid_nature",
    axes(["none"], ["organic_motion", "fluid_fire_smoke", "photoreal_lighting"], coup="none", dur="8-10s"),
    "Wild red fox springing into deep sunlit alpine powder snow",
    one(
        "Telephoto tracking shot across an untouched snow-covered alpine clearing at morning golden hour: a thick-coated wild red fox crouches briefly, springs cleanly forward in a graceful arc, and plunges nose-first into deep loose powder snow, kicking up glistening sunlit snow crystals while its bushy white-tipped tail flicks upward.",
        [
            cons("c1", "vlm_checklist", {"items": ["natural quadruped crouch and leap biomechanics", "dense windswept fur texture", "airborne sunlit powder snow plume"]}, "vlm"),
        ],
        [
            rub("r1", "Are the fox's proportions, bushy tail, and leaping posture biologically natural?", "realism"),
            rub("r2", "Do individual fur hairs and ear tufts look sharp rather than plastic?", "realism"),
            rub("r3", "Does the snow burst upward as fine backlit powder particles upon impact?", "realism"),
            rub("r4", "Are morning shadows across drifted snow soft and realistic blue-gold?", "realism"),
            rub("r5", "Does the tracking camera follow smoothly without abrupt background jumps?", "preservation"),
        ],
    ),
    ["motion_smoothness"], ["videoscore2", "vbench2_motion_quality"],
    ffa("Articulated mammal fur grooming + particle snow dynamics in Pure Code look synthetic.", "Core natural fauna strength for Pure DiT.", ["D"]),
    (["D"], ["C"], "Organic mammal biomechanics + backlit snow powder burst."),
    dur=8, fps=24,
))

NEW_TASKS.append(task(
    "R2_10", "R2_pure_dit", "R2b_organic_fluid_nature",
    axes(["none"], ["fluid_fire_smoke", "material_refraction", "photoreal_lighting"], coup="none", dur="8-10s"),
    "Translucent turquoise ocean wave curling into hollow barrel at sunset",
    one(
        "Water-level 120fps slow-motion shot looking straight down a glassy turquoise ocean barrel at sunset: a clean swell pitches forward, throwing a luminous amber-lit translucent lip over hollow shadowed water while fine mist trails off the crest and tiny droplets dance across the camera housing.",
        [
            cons("c1", "vlm_checklist", {"items": ["coherent curling wave lip", "subsurface golden transmission through water", "fine mist spray and surface foam trails"]}, "vlm"),
        ],
        [
            rub("r1", "Does the ocean wave curl cleanly into a continuous hollow barrel tube?", "realism"),
            rub("r2", "Does sunset light transmit realistically through the thin green-amber water crest?", "realism"),
            rub("r3", "Are surface foam lace patterns and airborne droplets organic?", "realism"),
            rub("r4", "Is there zero geometric faceting or rigid mesh boundary?", "realism"),
            rub("r5", "Is slow-motion fluid evolution smooth across all 8 seconds?", "preservation"),
        ],
    ),
    ["temporal_stability"], ["videoscore2"],
    ffa("Subsurface-lit breaking ocean fluid + foam lace requires giant custom CFD + shading rigs in Pure Code.", "Pure DiT excels at organic ocean curl aesthetics.", ["D"]),
    (["D"], ["C"], "Transmissive free-surface fluid curl + sunset subsurface scatter."),
    dur=8, fps=24,
))

NEW_TASKS.append(task(
    "R2_11", "R2_pure_dit", "R2c_cinematic_vfx",
    axes(["none"], ["material_refraction", "photoreal_lighting"], coup="none", dur="8-10s"),
    "Handheld sunbeams through antique amber glass bottles casting walnut caustics",
    one(
        "Slow creeping handheld close-up across a dusty sunlit antique walnut table holding hand-blown cobalt, emerald, and amber apothecary bottles containing cork stoppers and dried botanicals. As shifting afternoon sunbeams glide past the window blinds, vivid multi-colored caustic light bands ripple smoothly across the textured wood grain.",
        [
            cons("c1", "vlm_checklist", {"items": ["hand-blown glass thickness variations", "vibrant chromatic caustics tracking across wood", "floating dust motes in sunbeams"]}, "vlm"),
        ],
        [
            rub("r1", "Do cobalt, emerald, and amber bottles show authentic glass wall thickness and imperfections?", "realism"),
            rub("r2", "Do colorful caustic patterns cast onto walnut wood shift coherently as light moves?", "realism"),
            rub("r3", "Are botanical stems inside glass refracted realistically?", "realism"),
            rub("r4", "Do dust motes shimmer softly inside window shafts?", "realism"),
            rub("r5", "Do bottles remain stationary without melting while camera glides?", "preservation"),
        ],
    ),
    ["temporal_stability"], ["videoscore2"],
    ffa("Spectral glass caustics + antique imperfect textures are heavy path-tracing tasks for Pure Code.", "Photoreal optical VFX strength for Pure DiT.", ["D"]),
    (["D"], ["C"], "Chromatic caustics through imperfect hand-blown glass."),
    dur=8, fps=24,
))

NEW_TASKS.append(task(
    "R2_12", "R2_pure_dit", "R2c_cinematic_vfx",
    axes(["none"], ["fluid_fire_smoke", "photoreal_lighting", "organic_motion"], coup="none", dur="8-10s"),
    "Incandescent pahoehoe lava cascading off black basalt cliffs into surf steam",
    one(
        "Dramatic twilight coastal cliff shot: sluggish, glowing orange-crimson basaltic lava oozes over jagged black rock ledges and drops into churning ocean waves below, instantly erupting into towering illuminated white steam plumes that glow fiery orange from beneath while black crust fractures across the molten flow.",
        [
            cons("c1", "vlm_checklist", {"items": ["viscous cooling black crust over glowing magma", "explosive steam plumes lit from below by magma glow", "turbulent dark ocean waves colliding with cliff"]}, "vlm"),
        ],
        [
            rub("r1", "Does molten lava visibly cool into dark fractured crust skins while flowing downward?", "realism"),
            rub("r2", "Does magma emit realistic orange illumination onto surrounding wet basalt and rising steam?", "realism"),
            rub("r3", "Are ocean surf and steam billows dense, turbulent, and organic?", "realism"),
            rub("r4", "Are color contrast and twilight atmosphere filmic without clipped flat patches?", "realism"),
            rub("r5", "Does the coastline cliff face hold coherent structure over 8 seconds?", "preservation"),
        ],
    ),
    ["temporal_stability"], ["videoscore2"],
    ffa("Viscous lava solidification + glowing volumetric steam/ocean surf requires extreme simulation cost in Pure Code.", "Cinematic VFX showcase for Pure DiT.", ["D"]),
    (["D"], ["C"], "Multi-phase incandescent magma + ocean steam VFX."),
    dur=8, fps=24,
))

# =========================================================================
# New R3a Weak Layer Hybrid Tasks (+4 -> total 9, ≈ W3)
# =========================================================================
NEW_TASKS.append(task(
    "R3a_06", "R3_hybrid", "R3a_weak_layer",
    axes(["text_formula", "camera_trajectory"], ["photoreal_lighting", "fluid_fire_smoke", "clean_typography"], coup="weak", dur="8-10s", asset="svg"),
    "Deep-sea ROV reef dive with live bathymetric sonar HUD overlay",
    one(
        "Photorealistic underwater ROV spotlight footage gliding slowly over colorful bioluminescent coral heads and drifting plankton haze at depth, overlaid with a crisp green calibration reticle frame displaying synchronized live corner telemetry 'DEPTH 214.6 m', 'TEMP 4.2 C', and 'O2 98%' that stays razor-sharp throughout ROV motion.",
        [
            cons("c1", "text", {"strings": ["DEPTH 214.6 m", "TEMP 4.2 C", "O2 98%"], "exact": True}, "ocr", {"cer_max": 0.04}),
            cons("c2", "vlm_checklist", {"items": ["spotlight beam cuts cleanly through underwater particles", "crisp green HUD brackets match corner layout", "HUD never warps with underwater distortion"]}, "vlm"),
        ],
        [
            rub("r1", "Is coral, water turbidity, and volumetric spotlight scattering photorealistic?", "realism"),
            rub("r2", "Do all three HUD strings ('DEPTH 214.6 m', 'TEMP 4.2 C', 'O2 98%') read sharply?", "controllability"),
            rub("r3", "Do HUD reticle brackets remain rigidly screen-locked without wobbling?", "controllability"),
            rub("r4", "Are floating plankton particles visible behind (not smudging over) the HUD text?", "seam"),
            rub("r5", "Is underwater motion smooth for 8 seconds?", "preservation"),
        ],
    ),
    ["ocr_cer", "hud_stability"], ["videoscore2"],
    ffa("Photoreal underwater caustics, coral polyps, and particle beams are costly in Pure Code.", "Pure DiT blurs HUD bracket geometry and garbles numeric decimals under turbid water motion.", ["H1"]),
    (["H1"], ["C", "D"], "Weak spatial layer: photoreal ROV reef dive + crisp vector HUD reticle."),
    seam=["hud_integration"], dur=8, fps=24, asset_ids=["A_svg_hud_reticle"],
))

NEW_TASKS.append(task(
    "R3a_07", "R3_hybrid", "R3a_weak_layer",
    axes(["text_formula", "count_order"], ["human_anatomy", "photoreal_lighting", "clean_typography"], coup="weak", dur="8-10s"),
    "Overhead motorsport pit stop with synchronized four-corner timer bars",
    one(
        "Fixed overhead floodlit pit-lane camera view of a scarlet open-wheel race car pulling cleanly into its pit box as four mechanics swap tires simultaneously under pneumatic wheel-gun smoke. A sharp minimalist top telemetry bar tracks each wheel timer separately and locks final crisp times 'FL 1.84 s', 'FR 1.89 s', 'RL 1.92 s', and 'RR 1.95 s'.",
        [
            cons("c1", "text", {"strings": ["FL 1.84 s", "FR 1.89 s", "RL 1.92 s", "RR 1.95 s"], "exact": True}, "ocr", {"cer_max": 0.04}),
            cons("c2", "count", {"what": "wheel_timers", "value": 4}, "program"),
        ],
        [
            rub("r1", "Are mechanics' helmets, visors, gloves, and pneumatic hoses photorealistic in motion?", "realism"),
            rub("r2", "Do all four wheel telemetry labels ('FL 1.84 s', 'FR 1.89 s', 'RL 1.92 s', 'RR 1.95 s') lock legibly?", "controllability"),
            rub("r3", "Do the four telemetry bars visually match the completion sequence of the pit crew?", "seam"),
            rub("r4", "Is the race car chassis geometry crisp and stationary while paused in the box?", "preservation"),
            rub("r5", "Are overhead asphalt reflections and pit-gun vapor natural?", "realism"),
        ],
    ),
    ["ocr_cer", "timing_acc"], ["videoscore2"],
    ffa("Four coordinated humans swapping motorsport tires under floodlights is huge engineering effort in Pure Code.", "Pure DiT blurs four simultaneous decimal stopwatches.", ["H1"]),
    (["H1"], ["C", "D"], "Four-human pit-crew realism + exact 4-corner stopwatch overlay."),
    seam=["hud_integration"], dur=8, fps=24,
))

NEW_TASKS.append(task(
    "R3a_08", "R3_hybrid", "R3a_weak_layer",
    axes(["text_formula", "count_order"], ["photoreal_lighting", "human_anatomy", "clean_typography"], coup="weak", dur="8-10s"),
    "Elevated rain-slicked city crosswalk crowd with live directional flow chart",
    one(
        "Elevated 45-degree twilight street shot of hundreds of umbrella-carrying pedestrians crossing a neon-lit rain-slicked scramble intersection. Overlaid cleanly in the upper-right glass card is a crisp two-bar chart updating cleanly to 'NORTH 142' and 'EAST 98' with legible vector axis ticks and zero smear from passing reflections.",
        [
            cons("c1", "text", {"strings": ["NORTH 142", "EAST 98"], "exact": True}, "ocr", {"cer_max": 0.03}),
            cons("c2", "vlm_checklist", {"items": ["wet asphalt neon reflections", "natural walking umbrellas", "two proportional vector bars"]}, "vlm"),
        ],
        [
            rub("r1", "Do neon signs reflect organically off rain-slicked asphalt around umbrellas?", "realism"),
            rub("r2", "Do the overlay bars accurately read 'NORTH 142' and 'EAST 98' with 142 taller than 98?", "controllability"),
            rub("r3", "Does the upper-right frosted panel blend cleanly without flickering typography?", "seam"),
            rub("r4", "Do pedestrians move naturally along crosswalk stripes?", "realism"),
            rub("r5", "Are chart digits crisp across every frame?", "controllability"),
        ],
    ),
    ["ocr_cer", "bar_ratio_error"], ["videoscore2"],
    ffa("Hundreds of umbrella pedestrians + wet neon reflections are prohibitive in Pure Code.", "Pure DiT scrambles small chart numbers over dense street detail.", ["H1"]),
    (["H1"], ["C", "D"], "Paired with R2_05 in CP_02: adding live exact directional bar overlay breaks Pure DiT."),
    seam=["ui_compositing"], dur=8, fps=24,
))

NEW_TASKS.append(task(
    "R3a_09", "R3_hybrid", "R3a_weak_layer",
    axes(["text_formula", "geometry_kinematics"], ["fluid_fire_smoke", "photoreal_lighting", "clean_typography"], coup="weak", dur="5s", asset="svg"),
    "Latte art pour macro with crisp geometric brand badge and brew specs",
    one(
        "Photorealistic 45-degree café macro shot of steamed milk pouring smoothly from a copper pitcher into rich espresso crema to form a rosetta leaf. Simultaneously display the crisp reference hexagonal emblem in the lower-left glass badge next to sharp text 'AETHER LABS | 93.5 C | 9.0 BAR' without any steam warping the vector letters.",
        [
            cons("c1", "text", {"strings": ["AETHER LABS", "93.5 C", "9.0 BAR"], "exact": True}, "ocr", {"cer_max": 0.03}),
            cons("c2", "vlm_checklist", {"items": ["realistic espresso crema swirl", "crisp hexagonal vector badge matching SVG", "badge typography razor-sharp"]}, "vlm"),
        ],
        [
            rub("r1", "Does steamed milk fluidly paint a natural rosetta pattern inside golden crema?", "realism"),
            rub("r2", "Does the corner badge match the reference hexagonal emblem and orbital ring cleanly?", "controllability"),
            rub("r3", "Are 'AETHER LABS', '93.5 C', and '9.0 BAR' sharp and free of fluid distortion?", "controllability"),
            rub("r4", "Does the glass badge harmonize visually with warm cafe lighting?", "seam"),
            rub("r5", "Are pitcher and ceramic cup surfaces steady?", "preservation"),
        ],
    ),
    ["ocr_cer", "shape_symmetry"], ["videoscore2"],
    ffa("Steamed milk pouring into crema is complex CFD + subsurface shading for Pure Code.", "Pure DiT distorts fine hexagonal logo geometry and decimal text.", ["H1"]),
    (["H1"], ["C", "D"], "Paired with R1_05/R1_09 in CP_01: adding organic latte fluid seam breaks Pure Code."),
    seam=["ui_compositing"], dur=5, fps=24, asset_ids=["A_svg_brand_emblem"],
))

# =========================================================================
# New R3b Keyframe Interpolation Hybrid Tasks (+4 -> total 8, ≈ W4)
# =========================================================================
NEW_TASKS.append(task(
    "R3b_05", "R3_hybrid", "R3b_keyframe_interp",
    axes(["keyframe_lock", "geometry_kinematics", "text_formula"], ["photoreal_lighting", "clean_typography"], coup="keyframe", dur="8-10s", asset="ref_image"),
    "Isometric architectural blueprint rising into concrete pavilion ending on crest lock",
    one(
        "The opening frame is locked exactly to the dark isometric blueprint schematic ('PHASE 01 // ARCHITECTURAL WIREFRAME'). Glowing cyan structural lines smoothly extrude upward into cast-in-place sunlit brutalist concrete, timber louvers, and indoor courtyard foliage before transitioning smoothly into the exact centered geometric emblem frame reading 'QUANTUM OPTICS LAB // 2026'.",
        [
            cons("c1", "text", {"strings": ["PHASE 01 // ARCHITECTURAL WIREFRAME", "QUANTUM OPTICS LAB // 2026"], "exact": True}, "ocr", {"cer_max": 0.05}),
            cons("c2", "vlm_checklist", {"items": ["start frame matches blueprint wireframe", "photoreal concrete and sunlight intermediate build", "end frame matches octagonal crest"]}, "vlm"),
        ],
        [
            rub("r1", "Does frame 1 align cleanly with the blueprint schematic and 'PHASE 01 // ARCHITECTURAL WIREFRAME'?", "controllability"),
            rub("r2", "Do concrete walls, timber louvers, and warm daylight materialize organically mid-clip?", "realism"),
            rub("r3", "Does the final frame lock crisply onto the octagonal crest and 'QUANTUM OPTICS LAB // 2026'?", "controllability"),
            rub("r4", "Is there a coherent visual flow connecting blueprint geometry to built structure?", "seam"),
            rub("r5", "Are final text characters ungarbled?", "controllability"),
        ],
    ),
    ["keyframe_lock_psnr", "ocr_cer"], ["videoscore2"],
    ffa("Photoreal concrete texture, natural courtyard plants, and sunlit transitions break Pure Code.", "Pure DiT drifts off exact blueprint line coordinates and warps endpoint branding.", ["H2", "H4"]),
    (["H2", "H4"], ["C", "D"], "Paired with R1_09 in CP_03: photoreal architectural build between locked start/end frames."),
    dur=8, fps=24, asset_ids=["A_img_start_blueprint", "A_img_end_logo_lock"],
))

NEW_TASKS.append(task(
    "R3b_06", "R3_hybrid", "R3b_keyframe_interp",
    axes(["keyframe_lock", "geometry_kinematics"], ["fluid_fire_smoke", "photoreal_lighting"], coup="keyframe", dur="8-10s"),
    "Twin bamboo ink brushes converging to paint a symmetric circular seal",
    one(
        "Overhead macro shot of coarse handmade rice paper lit by warm studio lamp: two real bamboo calligraphy brushes loaded with wet sumi ink begin strictly at two fixed red alignment crosshairs on the left and right edges, sweeping symmetrically across fibrous paper with authentic bristle drag and ink bleed to join into an unbroken circular Zen enso ring at the center by frame end.",
        [
            cons("c1", "vlm_checklist", {"items": ["brushes begin strictly on left and right red crosshairs", "realistic wet ink soaking into rice paper fibers", "two arcs join seamlessly into one closed circle"]}, "vlm"),
        ],
        [
            rub("r1", "Do the brush tips start aligned at the left/right alignment markers on frame 1?", "controllability"),
            rub("r2", "Does wet black ink bleed organically along rice-paper fibers behind moving bristles?", "realism"),
            rub("r3", "Do the two semicircular sweeps close cleanly without gaps at the center?", "controllability"),
            rub("r4", "Do bamboo handles and wet brush bristles stay geometrically coherent?", "realism"),
            rub("r5", "Is lighting steady across the studio table?", "preservation"),
        ],
    ),
    ["keyframe_lock_psnr", "circle_circularity"], ["videoscore2"],
    ffa("Bristle fiber fluid capillary bleed into rice paper is tough to code photoristically.", "Pure DiT misses exact start marker coordinates and symmetric circle closure.", ["H2"]),
    (["H2"], ["C", "D"], "Exact geometric brush endpoint lock + organic ink capillary absorption."),
    dur=8, fps=24,
))

NEW_TASKS.append(task(
    "R3b_07", "R3_hybrid", "R3b_keyframe_interp",
    axes(["keyframe_lock", "count_order", "geometry_kinematics"], ["photoreal_lighting", "organic_motion"], coup="keyframe", dur="8-10s"),
    "Four corner-pinned origami folded squares morphing into circling paper cranes",
    one(
        "Fixed overhead studio desk under golden side light: four colored origami squares (crimson, cobalt, emerald, amber) start flat in exact symmetric diamond corners (top, right, bottom, left). Over 8 seconds each folds organically with realistic crinkled paper shadows into four flapping paper cranes that orbit once around the center before settling back into the exact starting diamond corner coordinates.",
        [
            cons("c1", "count", {"what": "origami_cranes", "value": 4}, "program"),
            cons("c2", "vlm_checklist", {"items": ["exact 4-corner symmetry at start and end", "realistic paper creases and side-light shadows", "count remains strictly 4 throughout orbit"]}, "vlm"),
        ],
        [
            rub("r1", "Do four paper pieces begin aligned at exact N/E/S/W diamond corners?", "controllability"),
            rub("r2", "Are paper fiber creases, translucent edges, and desk shadows photorealistic?", "realism"),
            rub("r3", "Do all four folded cranes maintain exact count 4 without merging or spawning a fifth?", "controllability"),
            rub("r4", "Does the final frame return cleanly to four symmetric corner positions?", "controllability"),
            rub("r5", "Are wing folds fluid rather than abrupt morph dissolves?", "seam"),
        ],
    ),
    ["count_acc", "keyframe_lock_psnr"], ["videoscore2"],
    ffa("Realistic paper translucency + organic crease micro-shadows strain Pure Code.", "Pure DiT merges cranes during orbit and fails start/end geometric symmetry.", ["H2"]),
    (["H2"], ["C", "D"], "Corner count/symmetry lock + intermediate paper-folding physics."),
    dur=8, fps=24,
))

NEW_TASKS.append(task(
    "R3b_08", "R3_hybrid", "R3b_keyframe_interp",
    axes(["keyframe_lock", "text_formula", "camera_trajectory"], ["photoreal_lighting", "clean_typography"], coup="keyframe", dur="8-10s"),
    "Cafe chalkboard opening lock pulling back to symmetrical rooftop solar grid",
    one(
        "The opening frame locks crisp hand-lettered white slate text 'OPEN 07:00 // ESPRESSO' on a sunlit wooden sidewalk chalkboard. The camera pulls smoothly backward through swaying sunlit olive branches and rises steeply over terracotta rooftops, landing strictly top-down centered on an orthogonal 3x4 rooftop photovoltaic solar array.",
        [
            cons("c1", "text", {"strings": ["OPEN 07:00", "ESPRESSO"], "exact": True}, "ocr", {"cer_max": 0.04}),
            cons("c2", "count", {"what": "solar_panels", "value": 12}, "program"),
            cons("c3", "vlm_checklist", {"items": ["clean slate lettering on opening frame", "continuous smooth drone pull-back through foliage", "exact 3x4 rectangular solar grid on final frame"]}, "vlm"),
        ],
        [
            rub("r1", "Is 'OPEN 07:00' / 'ESPRESSO' sharp and cleanly legible at the opening?", "controllability"),
            rub("r2", "Do swaying olive leaves and sunlit terracotta tiles look photorealistic?", "realism"),
            rub("r3", "Does the drone rise smoothly in one unbroken shot without jump cuts?", "realism"),
            rub("r4", "Does the end frame lock cleanly onto an aligned 3x4 grid of 12 solar panels?", "controllability"),
            rub("r5", "Are sunlight color temperature and exposure consistent across the pull-back?", "seam"),
        ],
    ),
    ["ocr_cer", "count_acc", "keyframe_lock_psnr"], ["videoscore2"],
    ffa("Continuous foliage + bustling cafe to terracotta rooftops is immense modeling for Pure Code.", "Pure DiT cannot lock exact opening chalkboard text and exact 3x4 end panel geometry.", ["H2", "H4"]),
    (["H2", "H4"], ["C", "D"], "Dual start-text & end-grid keyframe locks bridged by outdoor drone flight."),
    dur=8, fps=24,
))

# =========================================================================
# New R3c Multi-Turn Local Coupled Edit Tasks (+5 -> total 10, ≈ W5)
# =========================================================================
NEW_TASKS.append(task(
    "R3c_06", "R3_hybrid", "R3c_local_coupled_edit",
    axes(["edit_locality", "geometry_kinematics", "text_formula"], ["photoreal_lighting", "material_refraction", "clean_typography"], coup="local_strong", dur="5s", turns=2, asset="ref_image"),
    "Two-turn: precision rotary dial needle advance + numeric kPa window update",
    [
        {
            "turn_id": 1,
            "instruction": "Fixed front close-up of the brushed-steel pressure gauge from the reference dial bolted inside a sunlit turbine room, needle vibrating slightly around '180' with the green digital display reading crisp '24.50 kPa' and background copper manifolds softly glistening.",
            "constraints": [
                cons("c1", "text", {"strings": ["24.50 kPa"], "exact": True}, "ocr", {"cer_max": 0.03}),
                cons("c2", "vlm_checklist", {"items": ["red needle centered near 180 tick", "dial ticks 30, 90, 150, 210, 270 legible", "copper room lighting realistic"]}, "vlm"),
            ],
            "rubrics": [
                rub("r1", "Does the dial match the graduated tick marks (30..270) and red needle near 180?", "controllability"),
                rub("r2", "Is the digital readout '24.50 kPa' razor-sharp?", "controllability"),
                rub("r3", "Are brushed-metal bevels and background copper pipes photorealistic?", "realism"),
                rub("r4", "Does glass cover show subtle natural glare without obscuring numbers?", "seam"),
                rub("r5", "Is the camera rock-steady?", "controllability"),
            ],
        },
        {
            "turn_id": 2,
            "instruction": "Rotate only the red pointer needle smoothly forward to the '240' tick and update the digital display to '48.00 kPa'; keep every tick mark, metallic bezel, reflection, and background copper manifold completely identical.",
            "constraints": [
                cons("c3", "text", {"strings": ["48.00 kPa"], "exact": True}, "ocr", {"cer_max": 0.03}),
                cons("c4", "preserve_region", {"region": "outside_dial_interior_mask", "psnr_min": 31.0, "ucr_max": 0.04}, "program"),
            ],
            "rubrics": [
                rub("r1", "Does the red needle advance accurately to the 240 tick region?", "controllability"),
                rub("r2", "Does the digital display update crisply to '48.00 kPa'?", "controllability"),
                rub("r3", "Do numeric dial labels (30, 90, 150, 210, 270) stay completely legible and unwarped?", "preservation"),
                rub("r4", "Do metallic casing and background copper manifolds match Turn 1 with zero drift?", "preservation"),
                rub("r5", "Does the rotated needle cast realistic interior shadow beneath glass?", "seam"),
            ],
            "preserve": ["dial tick labels", "brushed-metal bezel", "background copper manifolds"],
        },
    ],
    ["edit_accuracy", "ocr_cer"], ["videoscore2"],
    ffa("Pure Code struggles with photoreal turbine room reflections and scratched metal grain.", "Pure DiT warps radial dial numbers when rotating the needle and drifts copper background pixels.", ["H3", "H5"]),
    (["H3", "H5"], ["D", "C"], "Paired geometric dial calibration + Turn-2 needle/LCD precision edit."),
    pres=["psnr_outside_mask", "unintended_change_rate"], seam=["lighting_integration"], dur=5, fps=24,
    asset_ids=["A_img_graduated_dial"],
))

NEW_TASKS.append(task(
    "R3c_07", "R3_hybrid", "R3c_local_coupled_edit",
    axes(["edit_locality", "text_formula"], ["fluid_fire_smoke", "photoreal_lighting", "clean_typography"], coup="local_strong", dur="5s", turns=3),
    "Three-turn: glowing sparks near engraved anvil blade then crisp rune swap",
    [
        {
            "turn_id": 1,
            "instruction": "Fixed close-up in a shadowed blacksmith forge: a thick dark-steel blade rests on a scarred anvil with crisp glowing white-gold etched lettering reading 'FORGE-77' along its flat side while dim hearth coals glow warmly in the background.",
            "constraints": [
                cons("c1", "text", {"strings": ["FORGE-77"], "exact": True}, "ocr", {"cer_max": 0.03}),
            ],
            "rubrics": [
                rub("r1", "Does the blade engraving clearly read 'FORGE-77' without distortion?", "controllability"),
                rub("r2", "Are dark anvil texture and dim background hearth coals photorealistic?", "realism"),
                rub("r3", "Is lighting warm and coherent across the steel bevels?", "realism"),
                rub("r4", "Are blade silhouette and lettering completely steady?", "controllability"),
                rub("r5", "Is camera position locked?", "controllability"),
            ],
        },
        {
            "turn_id": 2,
            "instruction": "Add showers of bright orange hammer sparks bouncing off the right edge of the blade beside the engraving, illuminating nearby steel surfaces with flickering orange sparks while keeping the etched text 'FORGE-77', the left blade edge, and anvil base identical.",
            "constraints": [
                cons("c2", "text", {"strings": ["FORGE-77"], "exact": True}, "ocr", {"cer_max": 0.04}),
                cons("c3", "preserve_region", {"region": "outside_sparks_mask", "psnr_min": 28.0, "ucr_max": 0.08}, "program"),
            ],
            "rubrics": [
                rub("r1", "Do glowing orange sparks realistically fly and bounce across the anvil right edge?", "realism"),
                rub("r2", "Does 'FORGE-77' stay completely crisp and legible despite nearby sparks?", "preservation"),
                rub("r3", "Do orange reflections from sparks realistically kiss adjacent steel bevels?", "seam"),
                rub("r4", "Is the far-left background forge unchanged?", "preservation"),
                rub("r5", "Do sparks follow natural gravity arcs?", "physics"),
            ],
            "preserve": ["FORGE-77 engraving", "left steel bevel", "background hearth"],
        },
        {
            "turn_id": 3,
            "instruction": "Update only the etched steel text from 'FORGE-77' to 'TEMPER-92', keeping the exact Turn-2 spark trajectories, anvil surface, and lighting identical.",
            "constraints": [
                cons("c4", "text", {"strings": ["TEMPER-92"], "exact": True}, "ocr", {"cer_max": 0.03}),
                cons("c5", "preserve_region", {"region": "outside_engraving_mask", "psnr_min": 31.0, "ucr_max": 0.04}, "program"),
            ],
            "rubrics": [
                rub("r1", "Does the blade engraving now read 'TEMPER-92' cleanly?", "controllability"),
                rub("r2", "Do the Turn-2 sparks continue along identical trajectories?", "preservation"),
                rub("r3", "Are anvil scratches and hearth background preserved from Turn 1?", "preservation"),
                rub("r4", "Does 'TEMPER-92' match the metallic etching depth and glow style?", "seam"),
                rub("r5", "Zero pixel flicker on the updated label?", "controllability"),
            ],
            "preserve": ["Turn-2 sparks", "anvil texture", "hearth lighting"],
        },
    ],
    ["edit_accuracy", "ocr_cer"], ["videoscore2"],
    ffa("Pure Code struggles with photoreal forge sparks and scarred cast-iron grain.", "Pure DiT smears 'FORGE-77' under spark glow in Turn 2 and fails zero-drift swap in Turn 3.", ["H3", "H5"]),
    (["H3", "H5"], ["D", "C"], "Three-turn forge sparks + cumulative engraving preservation."),
    pres=["psnr_outside_mask", "unintended_change_rate", "cumulative_drift"], seam=["lighting_integration"], dur=5, fps=24,
))

NEW_TASKS.append(task(
    "R3c_08", "R3_hybrid", "R3c_local_coupled_edit",
    axes(["edit_locality", "text_formula"], ["fluid_fire_smoke", "material_refraction", "clean_typography"], coup="local_strong", dur="5s", turns=3),
    "Three-turn: flask titration dye shift behind crisp label then pH text update",
    [
        {
            "turn_id": 1,
            "instruction": "Fixed laboratory bench shot: clear glass Erlenmeyer flask containing gently swirling clear liquid beneath a burette drip, bearing a crisp front white paper label reading 'HCl 0.10 M' in front of blurred porcelain lab tiles.",
            "constraints": [
                cons("c1", "text", {"strings": ["HCl 0.10 M"], "exact": True}, "ocr", {"cer_max": 0.03}),
            ],
            "rubrics": [
                rub("r1", "Is the label 'HCl 0.10 M' curved subtly and crisply legible on the glass flask?", "controllability"),
                rub("r2", "Are glass refraction, swirling meniscus, and burette drips photorealistic?", "realism"),
                rub("r3", "Are background porcelain bench tiles realistic and clean?", "realism"),
                rub("r4", "Does the glass silhouette remain sharp?", "controllability"),
                rub("r5", "Is the camera stationary?", "controllability"),
            ],
        },
        {
            "turn_id": 2,
            "instruction": "As droplets land, turn only the swirling liquid inside the flask into vibrant translucent magenta-pink phenolphthalein solution while keeping the crisp white front label 'HCl 0.10 M', burette glass, and porcelain lab bench identical.",
            "constraints": [
                cons("c2", "text", {"strings": ["HCl 0.10 M"], "exact": True}, "ocr", {"cer_max": 0.04}),
                cons("c3", "preserve_region", {"region": "outside_flask_fluid_mask", "psnr_min": 28.0, "ucr_max": 0.08}, "program"),
            ],
            "rubrics": [
                rub("r1", "Does the internal solution turn translucent magenta-pink cleanly?", "controllability"),
                rub("r2", "Does 'HCl 0.10 M' remain crisp and unaltered despite color change behind it?", "preservation"),
                rub("r3", "Does magenta tint realistically refract through curved glass walls?", "seam"),
                rub("r4", "Do burette clamp and porcelain tiles remain untouched?", "preservation"),
                rub("r5", "Is fluid swirl natural?", "realism"),
            ],
            "preserve": ["HCl 0.10 M label", "burette clamp", "lab tiles"],
        },
        {
            "turn_id": 3,
            "instruction": "Update only the label text on the flask from 'HCl 0.10 M' to 'pH = 8.20', preserving the magenta swirling liquid, refraction, and lab bench identically.",
            "constraints": [
                cons("c4", "text", {"strings": ["pH = 8.20"], "exact": True}, "ocr", {"cer_max": 0.03}),
                cons("c5", "preserve_region", {"region": "outside_label_mask", "psnr_min": 31.0, "ucr_max": 0.04}, "program"),
            ],
            "rubrics": [
                rub("r1", "Does the flask label read 'pH = 8.20' clearly?", "controllability"),
                rub("r2", "Does the liquid inside stay magenta-pink (preserving Turn 2)?", "preservation"),
                rub("r3", "Do burette droplets and background tiles match Turn 1 without cumulative drift?", "preservation"),
                rub("r4", "Does the paper label integrate naturally with flask curvature?", "seam"),
                rub("r5", "Is text free of flicker?", "controllability"),
            ],
            "preserve": ["magenta liquid", "glass meniscus", "porcelain tiles"],
        },
    ],
    ["edit_accuracy", "ocr_cer"], ["videoscore2"],
    ffa("Swirling meniscus + caustic tint refraction behind curved glass break Pure Code.", "Pure DiT stains the paper label pink in Turn 2 and mutates glass geometry in Turn 3.", ["H3"]),
    (["H3"], ["D", "C"], "Three-turn fluid dye titration + preserved glass refraction + cumulative Turn-3 text edit."),
    pres=["psnr_outside_mask", "unintended_change_rate", "cumulative_drift"], seam=["refraction_consistency"], dur=5, fps=24,
))

NEW_TASKS.append(task(
    "R3c_09", "R3_hybrid", "R3c_local_coupled_edit",
    axes(["edit_locality", "text_formula"], ["fluid_fire_smoke", "photoreal_lighting", "organic_motion", "clean_typography"], coup="local_strong", dur="5s", turns=2),
    "Two-turn: morning mist behind locked ceramic bonsai and digital hygrometer",
    [
        {
            "turn_id": 1,
            "instruction": "Fixed morning tabletop shot inside a sunlit conservatory: a gnarled juniper bonsai in an unglazed terracotta pot sits beside a small slate digital hygrometer displaying crisp white numbers 'RH 58% | 22 C' against a dark cedar screen.",
            "constraints": [
                cons("c1", "text", {"strings": ["RH 58%", "22 C"], "exact": True}, "ocr", {"cer_max": 0.03}),
            ],
            "rubrics": [
                rub("r1", "Does the hygrometer clearly display 'RH 58%' and '22 C' without distortion?", "controllability"),
                rub("r2", "Are juniper pine needles, bark texture, and moss photorealistic?", "realism"),
                rub("r3", "Does morning sunlight softly rim the bonsai pot?", "realism"),
                rub("r4", "Is the cedar screen steady and clean?", "preservation"),
                rub("r5", "Camera completely static?", "controllability"),
            ],
        },
        {
            "turn_id": 2,
            "instruction": "Add soft cool humidifying mist rising slowly behind the bonsai pot and weaving through lower branches without altering the bonsai geometry, terracotta pot rim, dark cedar screen frame, or crisp hygrometer readout 'RH 58% | 22 C'.",
            "constraints": [
                cons("c2", "text", {"strings": ["RH 58%", "22 C"], "exact": True}, "ocr", {"cer_max": 0.04}),
                cons("c3", "preserve_region", {"region": "outside_mist_plume_mask", "psnr_min": 28.0, "ucr_max": 0.08}, "program"),
            ],
            "rubrics": [
                rub("r1", "Does translucent cool mist weave naturally around lower bonsai needles?", "realism"),
                rub("r2", "Is the hygrometer 'RH 58%' / '22 C' completely sharp and unsmudged?", "preservation"),
                rub("r3", "Are bonsai branch topology and terracotta pot preserved identically to Turn 1?", "preservation"),
                rub("r4", "Does mist soften light naturally behind needles without looking painted on?", "seam"),
                rub("r5", "Are outer corners of the tabletop unchanged?", "preservation"),
            ],
            "preserve": ["juniper bonsai geometry", "terracotta pot", "RH 58% hygrometer readout"],
        },
    ],
    ["edit_accuracy", "ocr_cer"], ["videoscore2"],
    ffa("Photoreal juniper needle micro-foliage + weaving humidifier mist break Pure Code.", "Pure DiT blurs hygrometer digits and hallucinates new bonsai branches on Turn 2.", ["H3"]),
    (["H3"], ["D", "C"], "Paired with R3b_01 in CP_05: localized volumetric mist synthesis while locking botanical topology + LCD text."),
    pres=["psnr_outside_mask", "unintended_change_rate"], seam=["lighting_integration"], dur=5, fps=24,
))

NEW_TASKS.append(task(
    "R3c_10", "R3_hybrid", "R3c_local_coupled_edit",
    axes(["edit_locality", "text_formula", "geometry_kinematics"], ["photoreal_lighting", "material_refraction", "clean_typography"], coup="local_strong", dur="5s", turns=3),
    "Three-turn: vinyl turntable sleeve lock, tonearm drop, then LED badge edit",
    [
        {
            "turn_id": 1,
            "instruction": "Fixed top-angled close-up of a walnut turntable spinning a black vinyl record under a warm desk lamp, with the crisp center label reading 'SIDE A // 33 RPM' and a parked brushed-aluminum tonearm and corner indicator LED glowing 'MONO'.",
            "constraints": [
                cons("c1", "text", {"strings": ["SIDE A", "33 RPM", "MONO"], "exact": True}, "ocr", {"cer_max": 0.04}),
            ],
            "rubrics": [
                rub("r1", "Are 'SIDE A', '33 RPM', and 'MONO' crisp and readable?", "controllability"),
                rub("r2", "Do vinyl micro-grooves reflect warm lamp highlights radially?", "realism"),
                rub("r3", "Is walnut wood grain and aluminum hardware photorealistic?", "realism"),
                rub("r4", "Does the tonearm stay parked steadily in Turn 1?", "controllability"),
                rub("r5", "Camera static?", "controllability"),
            ],
        },
        {
            "turn_id": 2,
            "instruction": "Lower only the aluminum tonearm head gently onto the outer vinyl groove with tiny backlit dust motes shimmering across the spinning platter, while preserving the walnut plinth, center label text, and glowing 'MONO' LED.",
            "constraints": [
                cons("c2", "text", {"strings": ["SIDE A", "33 RPM", "MONO"], "exact": True}, "ocr", {"cer_max": 0.05}),
                cons("c3", "preserve_region", {"region": "outside_tonearm_mask", "psnr_min": 28.0, "ucr_max": 0.08}, "program"),
            ],
            "rubrics": [
                rub("r1", "Does the tonearm smoothly swing inward and rest cleanly on the record groove?", "controllability"),
                rub("r2", "Do walnut plinth and 'MONO' indicator stay identical to Turn 1?", "preservation"),
                rub("r3", "Do center label markings remain legible?", "preservation"),
                rub("r4", "Does the dropped stylus cast subtle specular shadow onto vinyl grooves?", "seam"),
                rub("r5", "Are dust highlights natural?", "realism"),
            ],
            "preserve": ["walnut plinth", "MONO LED", "vinyl platter center"],
        },
        {
            "turn_id": 3,
            "instruction": "Change only the corner indicator LED text from 'MONO' to 'STEREO' in cyan glow, keeping the engaged Turn-2 tonearm position, spinning vinyl grooves, and walnut plinth completely identical.",
            "constraints": [
                cons("c4", "text", {"strings": ["STEREO"], "exact": True}, "ocr", {"cer_max": 0.03}),
                cons("c5", "preserve_region", {"region": "outside_led_mask", "psnr_min": 32.0, "ucr_max": 0.04}, "program"),
            ],
            "rubrics": [
                rub("r1", "Does the corner LED cleanly display 'STEREO' in cyan?", "controllability"),
                rub("r2", "Does the tonearm remain dropped on the groove (preserving Turn 2)?", "preservation"),
                rub("r3", "Is the walnut plinth outside the LED pixel-identical to Turn 1?", "preservation"),
                rub("r4", "Does the cyan LED blend naturally onto brushed aluminum?", "seam"),
                rub("r5", "Are spinning groove highlights preserved without flicker?", "preservation"),
            ],
            "preserve": ["engaged Turn-2 tonearm", "vinyl platter", "walnut plinth"],
        },
    ],
    ["edit_accuracy", "ocr_cer"], ["videoscore2"],
    ffa("Radial vinyl speculars + walnut wood grain are tedious to model photoristically in Pure Code.", "Pure DiT loses center label/LED text across multi-turn arm motion and drifts the plinth.", ["H3", "H5"]),
    (["H3", "H5"], ["D", "C"], "Three-turn turntable arm actuation + LED badge update."),
    pres=["psnr_outside_mask", "unintended_change_rate", "cumulative_drift"], seam=["lighting_integration"], dur=5, fps=24,
))

# =========================================================================
# New R3d Global 3D Physics Hybrid Tasks (+5 -> total 9, ≈ W6)
# =========================================================================
NEW_TASKS.append(task(
    "R3d_05", "R3_hybrid", "R3d_global_3d_physics",
    axes(["numeric_physics", "geometry_kinematics"], ["photoreal_lighting", "material_refraction"], coup="global_strong", dur="5s", asset="ref_image"),
    "Photoreal marble courtyard green ball drop with restitution bounce ratio 0.5625",
    one(
        "Fixed perpendicular side view aligned with the courtyard metric calibration background: a glossy emerald green rubber ball is released from rest at 1.80 meters height onto a wet marble courtyard slab. It falls cleanly under gravity (first bounce at 0.61 s) and rebounds to 0.5625 of its prior drop height on successive bounces (coefficient of restitution e = 0.75), scattering subtle specular contact reflections and puddle ripples.",
        [
            cons("c1", "physics_quantity", {"quantity": "rebound_height_ratio", "value": round(_BOUNCE_R3D05["rebound_ratio"], 4), "color": "green"}, "tracker", {"rel": 0.15}),
            cons("c2", "vlm_checklist", {"items": ["ball clearly accelerates downward", "first rebound reaches roughly half previous peak (~1.01 m)", "wet marble contact reflection and ripple match bounce timing"]}, "vlm"),
        ],
        [
            rub("r1", "Does the green rubber ball bounce cleanly at least twice off the marble slab?", "physics"),
            rub("r2", "Does each rebound visibly decay to roughly 56% of the previous height (not infinite float)?", "physics"),
            rub("r3", "Are wet marble reflections and droplet ripples synchronized to contact frames?", "seam"),
            rub("r4", "Are calibration scale markers crisp and unwarped?", "controllability"),
            rub("r5", "Are ball highlights and courtyard stone shading photorealistic?", "realism"),
        ],
    ),
    ["rebound_ratio_rel_err"], ["videoscore2"],
    ffa("Wet marble reflections + courtyard ripples lack natural realism in Pure Code.", "Pure DiT commonly violates energy conservation (ball rebounds higher or floats slowly).", ["H5"]),
    (["H5"], ["D"], "Quantitative restitution ratio bounce (e^2=0.5625) in photoreal wet stone courtyard."),
    phys={"model": "bounce", "params": {"h0_m": 1.8, "e": 0.75, "g": 9.81}},
    physm=["phygeneval", "videophy2_joint"], dur=4, fps=24, asset_ids=["A_img_courtyard_scale"],
))

NEW_TASKS.append(task(
    "R3d_06", "R3_hybrid", "R3d_global_3d_physics",
    axes(["numeric_physics", "geometry_kinematics"], ["photoreal_lighting", "organic_motion"], coup="global_strong", dur="5s", asset="ref_image"),
    "Sunlit clay court low-angle 35-deg projectile launch calibrated to 1m pole",
    one(
        "Fixed perpendicular side shot with a 1-meter calibration pole standing beside a wind-rustled terracotta clay courtyard: a bright red weighted sphere is launched from ground level at 35 degrees and 7.5 m/s, tracing a calibrated parabolic arc (apex 0.943 m, horizontal range 5.388 m) while kicking up light dust at launch and casting a sharp sunlit shadow below.",
        [
            cons("c1", "trajectory", {"model": "projectile", "v0": 7.5, "angle_deg": 35, "color": "red"}, "tracker", {"rmse_norm": 0.09}),
            cons("c2", "physics_quantity", {"quantity": "apex_height_m", "value": round(_PROJ_R3D06["apex"], 3)}, "tracker", {"rel": 0.20}),
            cons("c3", "physics_quantity", {"quantity": "range_m", "value": round(_PROJ_R3D06["range"], 3)}, "tracker", {"rel": 0.20}),
        ],
        [
            rub("r1", "Does the red sphere launch at a shallower ~35-deg angle peaking slightly below the 1m pole?", "physics"),
            rub("r2", "Does horizontal flight cover ~5.39 m along a smooth asymmetric wind-free parabola?", "physics"),
            rub("r3", "Does ground shadow stay continuously aligned under the sphere?", "seam"),
            rub("r4", "Are terracotta clay surface and calibration pole crisp?", "realism"),
            rub("r5", "Does the camera stay strictly fixed?", "controllability"),
        ],
    ),
    ["trajectory_rmse", "apex_rel_err", "range_rel_err"], ["videoscore2"],
    ffa("Textured clay courtyard dust and sunlit grass break Pure Code.", "Pure DiT confuses 35-deg vs 45-deg ballistic curvature and drifts range.", ["H5"]),
    (["H5"], ["D"], "Low-angle ballistic trajectory discrimination against courtyard calibration scale."),
    phys={"model": "projectile", "params": {"v0": 7.5, "angle_deg": 35, "g": 9.81, "h0": 0.0}},
    physm=["phygeneval"], dur=3, fps=24, asset_ids=["A_img_courtyard_scale"],
))

NEW_TASKS.append(task(
    "R3d_07", "R3_hybrid", "R3d_global_3d_physics",
    axes(["numeric_physics", "geometry_kinematics"], ["photoreal_lighting", "material_refraction"], coup="global_strong", dur="5s", asset="mesh_cc0"),
    "Friction-coupled 30-deg rough oak incline descent (mu=0.15, a=3.631 m/s^2)",
    one(
        "Fixed perpendicular side view matching the 30-degree incline rig inside a warm sunlit woodworking studio: a glossy bright red lacquered wooden block starts from rest at the top of a rough-grained oak plank angled at exactly 30 degrees (kinetic friction coefficient mu=0.15) and accelerates smoothly down the 2.5-meter slope at 3.631 m/s^2, kicking faint wood dust along its path.",
        [
            cons("c1", "physics_quantity", {"quantity": "acceleration_m_s2", "value_m_s2": round(_INC_R3D07["a"], 4), "color": "red"}, "tracker", {"rel": 0.16}),
            cons("c2", "vlm_checklist", {"items": ["clear 30-degree slope angle", "red block accelerates smoothly down rather than constant speed", "contact shadow stays tight beneath block on oak grain"]}, "vlm"),
        ],
        [
            rub("r1", "Does the red block start cleanly from rest and accelerate perceptibly down the oak slope?", "physics"),
            rub("r2", "Does it descend noticeably slower than frictionless steel (exact a~3.63 m/s^2)?", "physics"),
            rub("r3", "Does the block maintain flush surface contact with the 30-deg plank without hovering?", "seam"),
            rub("r4", "Are oak wood grain, varnish sheen, and studio lighting photorealistic?", "realism"),
            rub("r5", "Does the ramp remain completely rigid and stationary?", "controllability"),
        ],
    ),
    ["accel_rel_error"], ["videoscore2"],
    ffa("Photoreal rough oak wood pores + studio light falloff are heavy to write purely in Code.", "Pure DiT runs at constant velocity or ignores kinetic friction slowdown mu=0.15.", ["H5"]),
    (["H5"], ["D"], "Paired with R3d_01 in CP_07: distinguishes mu=0.0 (4.905) vs mu=0.15 (3.631) quantitative friction."),
    phys={"model": "incline", "params": {"theta_deg": 30, "mu": 0.15, "g": 9.81, "length_m": 2.5}},
    physm=["phygeneval", "videophy2_joint"], dur=3, fps=24, asset_ids=["A_mesh_incline_30deg"],
))

NEW_TASKS.append(task(
    "R3d_08", "R3_hybrid", "R3d_global_3d_physics",
    axes(["numeric_physics", "geometry_kinematics", "text_formula"], ["photoreal_lighting", "material_refraction", "clean_typography"], coup="global_strong", dur="8-10s", asset="mesh_cc0"),
    "Optical dispersion through 60-deg glass prism (n=1.52) in foggy studio",
    one(
        "Dark misty optics laboratory table anchored to the 60-degree equilateral crown-glass prism rig (refractive index n=1.52): a collimated white laser beam strikes the left prism face cleanly, refracts downward through the glass interior with realistic internal reflection caustics, and exits the right face dispersing into ordered red (top, shallowest bend), green, and violet (bottom, steepest bend) beams through swirling fog, with a sharp bench card reading 'n = 1.52 | D_min = 38.9 deg'.",
        [
            cons("c1", "text", {"strings": ["n = 1.52", "D_min = 38.9 deg"], "exact": True}, "ocr", {"cer_max": 0.04}),
            cons("c2", "vlm_checklist", {"items": ["equilateral 60-deg glass prism geometry", "red exits above green above violet (correct dispersion order)", "volumetric beams scatter cleanly in bench fog"]}, "vlm"),
        ],
        [
            rub("r1", "Does the collimated beam bend symmetrically downward through the equilateral glass prism?", "physics"),
            rub("r2", "Do dispersed rays follow physical dispersion ordering (Red least bent at top, Violet steepest at bottom)?", "physics"),
            rub("r3", "Is the plaque 'n = 1.52 | D_min = 38.9 deg' completely crisp?", "controllability"),
            rub("r4", "Are glass edge refractions, pedestal sheen, and swirling haze photorealistic?", "realism"),
            rub("r5", "Do beam exit points match exact prism surface contacts?", "seam"),
        ],
    ),
    ["snell_angle_err", "ocr_cer"], ["videoscore2"],
    ffa("Volumetric misty dispersion caustics inside bevelled glass break Pure Code.", "Pure DiT frequently reverses RGB dispersion order (violet on top) or shoots beam straight through.", ["H5", "H3"]),
    (["H5", "H3"], ["D", "C"], "Geometric optics dispersion order + refractive glass + volumetric haze + crisp label."),
    dur=8, fps=24, asset_ids=["A_mesh_optical_prism", "A_svg_snell_prism"],
))

NEW_TASKS.append(task(
    "R3d_09", "R3_hybrid", "R3d_global_3d_physics",
    axes(["numeric_physics", "geometry_kinematics"], ["photoreal_lighting", "material_refraction"], coup="global_strong", dur="5s"),
    "Photoreal air-track 2:1 asymmetric mass elastic collision (v1'=0.8, v2'=3.2 m/s)",
    one(
        "Fixed side view of a polished brushed-aluminum air-track bench inside a sunlit university physics lab: a heavier crimson glider (mass 0.30 kg) glides right at 2.4 m/s and collides elastically head-on with a lighter cobalt glider (mass 0.15 kg, stationary). After impact, BOTH gliders move rightward with the crimson glider slowing to 0.80 m/s while the lighter cobalt glider shoots ahead at 3.20 m/s, casting crisp reflections onto the brushed rail.",
        [
            cons("c1", "trajectory", {"model": "elastic_collision_1d", "colors": ["red", "blue"]}, "tracker", {"rmse_norm": 0.12}),
            cons("c2", "physics_quantity", {"quantity": "post_collision_v", "v1_after": round(_COLL_R3D09["v1_after"], 3), "v2_after": round(_COLL_R3D09["v2_after"], 3)}, "tracker", {"rel": 0.25}),
        ],
        [
            rub("r1", "Does the heavier crimson glider continue forward slower (0.8 m/s) rather than bouncing backward or stopping?", "physics"),
            rub("r2", "Does the lighter cobalt glider accelerate forward faster (3.2 m/s) than the incoming crimson glider?", "physics"),
            rub("r3", "Do the two gliders stay strictly solid without merging or tunneling?", "physics"),
            rub("r4", "Are brushed-aluminum rail reflections and sunlit lab depth realistic?", "realism"),
            rub("r5", "Does the camera stay static side-on?", "controllability"),
        ],
    ),
    ["momentum_error", "trajectory_rmse"], ["videoscore2"],
    ffa("Specular aluminum track + sunlit bokeh university lab require heavy asset work in Pure Code.", "Pure DiT predicts symmetric bounce-back or equal speeds regardless of 2:1 mass ratio.", ["H5"]),
    (["H5"], ["D"], "2:1 asymmetric momentum & kinetic-energy conservation in a photoreal physics lab."),
    phys={"model": "elastic_collision_1d", "params": {"m1": 0.30, "m2": 0.15, "v1": 2.4, "v2": 0.0, "x1": 0.25, "x2": 1.20, "radius": 0.03}},
    physm=["phygeneval", "videophy2_joint"], dur=3, fps=24,
))

# =========================================================================
# 8 Minimal-Contrast Capability-Flip Pairs (Unique Feishu Project Insight!)
# =========================================================================
CONTRAST_PAIRS = [
    {
        "pair_id": "CP_01",
        "task_a": "R1_05",
        "task_b": "R3a_09",
        "flip_axis": "realism_axis (symbolic CAD -> espresso fluid seam)",
        "expected_flip": "C (Pure Code) -> H1 (W3 Layered)",
        "insight": "Adding photoreal steamed-milk fluid while retaining sharp geometric badge & numeric specs breaks Pure Code and forces layered Hybrid W3.",
    },
    {
        "pair_id": "CP_02",
        "task_a": "R2_05",
        "task_b": "R3a_08",
        "flip_axis": "precision_axis (pure Tokyo rain scene -> + live vector bar chart)",
        "expected_flip": "D (Pure DiT) -> H1 (W3 Layered)",
        "insight": "Superimposing proportional numeric bars ('NORTH 142', 'EAST 98') onto an otherwise Pure-DiT rain crosswalk breaks Pure DiT OCR/proportionality.",
    },
    {
        "pair_id": "CP_03",
        "task_a": "R1_09",
        "task_b": "R3b_05",
        "flip_axis": "realism + keyframe_lock (pure vector logo -> blueprint-to-concrete morph)",
        "expected_flip": "C (Pure Code) -> H2/H4 (W4 Keyframe)",
        "insight": "Replacing vector-only spline transitions with photoreal architectural materialization between identical vector endpoints flips optimal route to W4 Keyframe.",
    },
    {
        "pair_id": "CP_04",
        "task_a": "R3a_01",
        "task_b": "R3c_01",
        "flip_axis": "coupling + edit_turns (1-turn espresso HUD -> 2-turn steam + dial edit)",
        "expected_flip": "H1 (W3) -> H3 (W5 Local Edit)",
        "insight": "Demonstrates intra-Hybrid specialization: W3 excels at static-HUD + live video, whereas multi-turn local fluid/dial editing without background drift requires W5.",
    },
    {
        "pair_id": "CP_05",
        "task_a": "R3b_01",
        "task_b": "R3c_09",
        "flip_axis": "edit_locality (1-turn keyframe morph -> 2-turn mist around bonsai & LCD)",
        "expected_flip": "H2 (W4) -> H3 (W5 Local Edit)",
        "insight": "Moves from global keyframe interpolation (W4) to localized volumetric mist insertion preserving botanical branches and hygrometer digits (W5).",
    },
    {
        "pair_id": "CP_06",
        "task_a": "R2_04",
        "task_b": "R3d_02",
        "flip_axis": "numeric_physics (windy outdoor realism -> calibrated 45-deg ballistic arc)",
        "expected_flip": "D (Pure DiT) -> H5 (W6 3D Physics)",
        "insight": "Adding strict v0=6.0 m/s, 45-deg gravity kinematics in an outdoor courtyard flips Pure DiT failure (RigidBench r=0.89 trap) into W6 3D-guided synthesis.",
    },
    {
        "pair_id": "CP_07",
        "task_a": "R3d_01",
        "task_b": "R3d_07",
        "flip_axis": "physics_parameter (frictionless mu=0.0 a=4.905 -> oak mu=0.15 a=3.631)",
        "expected_flip": "Simulator Sensitivity Check (H5 param delta)",
        "insight": "Minimal physical parameter shift under identical 30-deg incline geometry isolates whether a system solves quantitative mechanics or memorizes rough falling motion.",
    },
    {
        "pair_id": "CP_08",
        "task_a": "R3c_04",
        "task_b": "R3c_05",
        "flip_axis": "cumulative_turn_complexity (2-turn dye swap -> 3-turn RK4 pendulum + 0-DiT edit)",
        "expected_flip": "H3 (2-turn W5) -> H3/H5 (3-turn W5+Physics)",
        "insight": "Tests both Turn-3 cumulative background drift (UCR Turn 1->3) and whether a Code edit on Turn 3 avoids redundant DiT pixel recomputation.",
    },
]


def main() -> int:
    for old in OUT_V1.glob("*"):
        if old.is_file():
            old.unlink()

    all_tasks = list(task_seed_defs.T) + list(NEW_TASKS)
    manifest_lines = []
    for t in all_tasks:
        (OUT_V1 / f"{t['task_id']}.json").write_text(
            json.dumps(t, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        pub = {
            "task_id": t["task_id"],
            "regime": t["regime"],
            "subtask": t["subtask"],
            "axes": t["axes"],
            "title": t["title"],
            "video": t["video"],
            "turns": [{"turn_id": tr["turn_id"], "instruction": tr["instruction"]} for tr in t["turns"]],
        }
        if "asset_ids" in t:
            pub["asset_ids"] = t["asset_ids"]
        manifest_lines.append(json.dumps(pub, ensure_ascii=False))

    (OUT_V1 / "manifest.jsonl").write_text("\n".join(manifest_lines) + "\n", encoding="utf-8")
    (OUT_V1 / "contrast_pairs.json").write_text(
        json.dumps({"schema_version": "1.0", "pairs": CONTRAST_PAIRS}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"wrote {len(all_tasks)} v1 tasks, manifest.jsonl, and {len(CONTRAST_PAIRS)} contrast pairs -> {OUT_V1}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
