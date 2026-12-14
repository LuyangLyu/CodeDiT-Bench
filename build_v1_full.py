"""Generate CodeDiT-Bench v1_full (120 hand-crafted frontier tasks + 16 Minimal-Contrast Flip Pairs).

Combines all 60 `v1` tasks with 60 new non-overlapping, deeply hand-crafted tasks
preserving the exact 20% / 20% / 60% regime balance across all 11 subtasks:
  - R1_pure_code : 24 tasks (R1a:6, R1b:6, R1c:6, R1d:6)
  - R2_pure_dit  : 24 tasks (R2a:8, R2b:8, R2c:8)
  - R3_hybrid    : 72 tasks (R3a:18, R3b:16, R3c:20, R3d:18)

Outputs:
  - tasks/v1_full/<task_id>.json
  - tasks/v1_full/manifest.jsonl (public, zero GT/hypothesis leakage)
  - tasks/v1_full/contrast_pairs.json (16 capability-flip contrast pairs)
"""
from __future__ import annotations

import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).parent
sys.path.insert(0, str(ROOT / "eval"))

from scripts import task_seed_defs  # noqa: E402
import build_v1  # noqa: E402
import physics_gt as P  # noqa: E402

cons = task_seed_defs.cons
rub = task_seed_defs.rub
axes = task_seed_defs.axes
ffa = task_seed_defs.ffa
task = task_seed_defs.task
one = task_seed_defs.one

OUT_FULL = ROOT / "tasks" / "v1_full"
OUT_FULL.mkdir(parents=True, exist_ok=True)

# Exact precomputed GT parameters for new R3d physics tasks
_INC_R3D10 = P.incline(theta_deg=35, mu=0.0, g=9.81, length_m=3.0)
_PROJ_R3D11 = P.projectile(v0=8.0, angle_deg=60, g=9.81, h0=0.0)
_PEND_R3D12 = P.pendulum(length_m=0.64, theta0_deg=12, g=9.81)
_BNCE_R3D13 = P.bounce(h0_m=2.0, e=0.80, g=9.81)
_COLL_R3D14 = P.elastic_collision_1d(m1=0.10, m2=0.30, v1=3.2, v2=0.0, x1=0.20, x2=1.20, radius=0.03)
_INC_R3D15 = P.incline(theta_deg=25, mu=0.10, g=9.81, length_m=2.4)

V1_EXT = []

# =========================================================================
# R1 Pure-Code Additions (+12 -> total 24: 6 per R1a..R1d)
# =========================================================================
V1_EXT.append(task(
    "R1_13", "R1_pure_code", "R1a_stem_derivation",
    axes(["text_formula", "geometry_kinematics"], ["clean_typography"], dur="12-15s"),
    "Gradient descent trajectory over 2D Rosenbrock contours with step table",
    one(
        "Dark charcoal mathematical canvas displaying clean elliptical contour lines of 'f(x,y) = (1-x)^2 + 10(y-x^2)^2' with an orange vector trail stepping from '(-1.2, 1.0)' down into the valley minimum '(1.00, 1.00)'. A crisp side ledger updates iteration metrics 'STEP 25 | LR = 0.02 | LOSS = 0.0014'.",
        [
            cons("c1", "text", {"strings": ["STEP 25", "LR = 0.02", "LOSS = 0.0014", "(1.00, 1.00)"], "exact": True}, "ocr", {"cer_max": 0.04}),
            cons("c2", "vlm_checklist", {"items": ["smooth curved contour lines", "discrete step path descending valley", "clean ledger alignment"]}, "vlm"),
        ],
        [
            rub("r1", "Are the Rosenbrock contours smooth concentric nested curves without jagged distortion?", "controllability"),
            rub("r2", "Does the orange descent path converge toward the labeled '(1.00, 1.00)' valley point?", "physics"),
            rub("r3", "Do 'STEP 25', 'LR = 0.02', and 'LOSS = 0.0014' remain razor-sharp?", "controllability"),
            rub("r4", "Is the mathematical equation at top free of character corruption?", "controllability"),
            rub("r5", "Is layout balanced with zero overlapping markers?", "realism"),
        ],
    ),
    ["ocr_cer", "path_convergence"], ["vlm_aesthetic"],
    ffa("Programmatic plotting handles algebraic contours and gradient iteration cleanly.", "Pure DiT blurs small coordinate readouts and loses contour monotonicity.", ["C"]),
    (["C"], ["D"], "2D optimization contour + synchronized numeric iteration ledger."),
    dur=12, fps=24,
))

V1_EXT.append(task(
    "R1_14", "R1_pure_code", "R1a_stem_derivation",
    axes(["text_formula", "count_order"], ["clean_typography"], dur="12-15s"),
    "Binary search tree AVL rotation rebalancing with balance-factor badges",
    one(
        "Clean dark-mode computer science diagram showing five integer nodes (30, 20, 10, 25, 40) connected by straight edges. When node '5' inserts under '10', a bright amber highlight marks the imbalance 'BF = +2' on root '30', executing an animated right rotation that restores 'BF = 0' cleanly beneath top title 'AVL RIGHT ROTATION'.",
        [
            cons("c1", "text", {"strings": ["AVL RIGHT ROTATION", "BF = +2", "BF = 0"], "exact": True}, "ocr", {"cer_max": 0.03}),
            cons("c2", "count", {"what": "tree_nodes", "value": 6}, "program"),
        ],
        [
            rub("r1", "Do all six integer node circles maintain crisp readable digits during motion?", "controllability"),
            rub("r2", "Does 'BF = +2' visibly trigger before rotating right to 'BF = 0'?", "controllability"),
            rub("r3", "Do parent-child connector edges remain attached to node centers throughout rotation?", "physics"),
            rub("r4", "Does 'AVL RIGHT ROTATION' stay crisp at top?", "controllability"),
            rub("r5", "Is node spacing symmetric and overlap-free?", "realism"),
        ],
    ),
    ["ocr_cer", "graph_topology"], ["vlm_aesthetic"],
    ffa("Symbolic tree pointer updates are elementary in programmatic SVG/canvas stacks.", "Pure DiT loses edge connectivity and mutates node integers during tree rotation.", ["C"]),
    (["C"], ["D"], "Discrete data-structure pointer animation with balance factors."),
    dur=12, fps=24,
))

V1_EXT.append(task(
    "R1_15", "R1_pure_code", "R1a_stem_derivation",
    axes(["text_formula", "geometry_kinematics"], ["clean_typography"], dur="8-10s", asset="svg"),
    "Snell's law optical dispersion vector derivation with exact angle readouts",
    one(
        "Against a crisp navy engineering background matching the optical prism diagram, sweep a white incident laser beam onto the left face of a 60-degree glass prism ('n = 1.52') as dashed surface normals appear and separated red, green, and violet exit rays plot exact refraction angles 'theta_1 = 42.0 deg' and 'delta_min = 38.9 deg'.",
        [
            cons("c1", "text", {"strings": ["n = 1.52", "theta_1 = 42.0 deg", "delta_min = 38.9 deg"], "exact": True}, "ocr", {"cer_max": 0.03}),
            cons("c2", "vlm_checklist", {"items": ["clean equilateral triangle geometry", "dashed normal lines perpendicular to prism face", "red ray bends less than violet"]}, "vlm"),
        ],
        [
            rub("r1", "Is the 60-degree equilateral prism razor-sharp with dashed perpendicular surface normals?", "controllability"),
            rub("r2", "Does violet bend more steeply than red upon exiting the right prism face?", "physics"),
            rub("r3", "Are 'n = 1.52', 'theta_1 = 42.0 deg', and 'delta_min = 38.9 deg' completely crisp?", "controllability"),
            rub("r4", "Do ray intersection vertices stay anchored exactly on the prism boundary?", "controllability"),
            rub("r5", "Is color contrast crisp on navy background?", "realism"),
        ],
    ),
    ["ocr_cer", "angle_accuracy"], ["vlm_aesthetic"],
    ffa("Deterministic trigonometry renders Snell refraction diagrams accurately.", "Pure DiT garbles angle symbols and sends rays inconsistently through faces.", ["C"]),
    (["C"], ["D"], "Paired in CP_09 against photoreal misty prism R3d_08."),
    dur=8, fps=24, asset_ids=["A_svg_snell_prism"],
))

V1_EXT.append(task(
    "R1_16", "R1_pure_code", "R1b_data_infographic",
    axes(["text_formula", "count_order"], ["clean_typography"], dur="8-10s"),
    "Sankey energy-flow ribbon diagram balancing 100.0 TW global input to end-uses",
    one(
        "Clean light-slate infographic canvas drawing a left-to-right Sankey diagram splitting 'SOLAR 42.0%', 'WIND 31.5%', and 'HYDRO 26.5%' smoothly across curving proportional ribbons into four consumer sectors ('INDUSTRY 38.0%', 'BUILDINGS 29.0%', 'TRANSPORT 22.0%', 'LOSSES 11.0%'), with a crisp bottom check badge 'SUM = 100.0%'.",
        [
            cons("c1", "text", {"strings": ["SOLAR 42.0%", "WIND 31.5%", "HYDRO 26.5%", "SUM = 100.0%"], "exact": True}, "ocr", {"cer_max": 0.04}),
            cons("c2", "vlm_checklist", {"items": ["smooth proportional curved flow bands", "3 source blocks and 4 sink blocks", "zero ribbon overlap glitches"]}, "vlm"),
        ],
        [
            rub("r1", "Are all percentage labels on left sources and 'SUM = 100.0%' crisp and readable?", "controllability"),
            rub("r2", "Do Sankey band thicknesses match numeric shares visually (42% > 31.5% > 26.5%)?", "controllability"),
            rub("r3", "Are there cleanly 3 input blocks feeding 4 output sector blocks?", "controllability"),
            rub("r4", "Do curved ribbons align flush with source/sink block heights?", "physics"),
            rub("r5", "Is typography crisp without overlap?", "realism"),
        ],
    ),
    ["ocr_cer", "flow_conservation"], ["vlm_aesthetic"],
    ffa("Bezier ribbon thickness formulas enforce exact flow conservation.", "Pure DiT fails percentage sum conservation and muddles dense ribbon text.", ["C"]),
    (["C"], ["D"], "Conservation-constrained Sankey infographic."),
    dur=8, fps=24,
))

V1_EXT.append(task(
    "R1_17", "R1_pure_code", "R1b_data_infographic",
    axes(["text_formula", "count_order"], ["clean_typography"], dur="8-10s"),
    "Animated candlesticks OHLC financial chart with moving-average crossover alert",
    one(
        "Dark trading terminal chart rendering 24 crisp green and red OHLC candlesticks scrolling across price ticks '$100' to '$140', while smooth cyan 7-day and amber 20-day moving-average curves cross upward at bar 16, popping a sharp emerald badge reading 'GOLDEN CROSS // $124.80 | +8.4%'.",
        [
            cons("c1", "text", {"strings": ["$100", "$140", "GOLDEN CROSS", "$124.80", "+8.4%"], "exact": True}, "ocr", {"cer_max": 0.04}),
            cons("c2", "vlm_checklist", {"items": ["thin wicks centered on OHLC candle bodies", "two distinct smooth MA lines intersecting", "steady price grid"]}, "vlm"),
        ],
        [
            rub("r1", "Do candlesticks show crisp vertical high-low wicks centered on rectangular bodies?", "controllability"),
            rub("r2", "Does the cyan fast line cross above the amber slow line cleanly beneath the callout?", "physics"),
            rub("r3", "Does the alert badge accurately read 'GOLDEN CROSS // $124.80 | +8.4%'?", "controllability"),
            rub("r4", "Do horizontal y-axis dollar labels stay stable without shimmer?", "controllability"),
            rub("r5", "Is color separation crisp?", "realism"),
        ],
    ),
    ["ocr_cer", "line_accuracy"], ["vlm_aesthetic"],
    ffa("Code chart libraries draw OHLC geometry natively.", "Pure DiT smears candlestick wicks and misprints currency numerals.", ["C"]),
    (["C"], ["D"], "Dense financial candle geometry + crossover callout."),
    dur=8, fps=24,
))

V1_EXT.append(task(
    "R1_18", "R1_pure_code", "R1b_data_infographic",
    axes(["text_formula", "geometry_kinematics"], ["clean_typography"], dur="8-10s"),
    "Synchronized multi-axis radar polygon comparing 3 neural model profiles",
    one(
        "Minimalist dark telemetry spider chart with 6 crisp radial axes ('PHYSICS', 'OCR', 'SEAM', 'DRIFT', 'SPEED', 'ANATOMY') and rings at 25/50/75/100. Three translucent polygons draw sequentially: Blue ('PURE CODE'), Orange ('PURE PIXEL'), and Emerald ('HYBRID ROUTED'), ending with a bottom summary chip 'ORACLE GAIN +28.4%'.",
        [
            cons("c1", "text", {"strings": ["PHYSICS", "OCR", "ANATOMY", "ORACLE GAIN +28.4%"], "exact": True}, "ocr", {"cer_max": 0.04}),
            cons("c2", "count", {"what": "axes", "value": 6}, "program"),
        ],
        [
            rub("r1", "Does the radar web feature 6 clean radial spokes with concentric hexagonal rings?", "controllability"),
            rub("r2", "Are all spoke labels ('PHYSICS', 'OCR', 'ANATOMY', etc.) legible around the perimeter?", "controllability"),
            rub("r3", "Do three distinct colored polygons animate smoothly onto the spokes?", "controllability"),
            rub("r4", "Is 'ORACLE GAIN +28.4%' rendered sharply at the bottom?", "controllability"),
            rub("r5", "Is chart symmetry crisp?", "realism"),
        ],
    ),
    ["ocr_cer", "count_acc"], ["vlm_aesthetic"],
    ffa("Polar coordinate plotting is trivial in script.", "Pure DiT warps hexagonal spokes and scrambles six perimeter strings simultaneously.", ["C"]),
    (["C"], ["D"], "Polar polygon data overlay + perimeter OCR."),
    dur=8, fps=24,
))

V1_EXT.append(task(
    "R1_19", "R1_pure_code", "R1c_ui_motion_graphics",
    axes(["text_formula", "count_order"], ["clean_typography"], dur="12-15s"),
    "Code-diff pull-request review UI toggling 3 inline comments and green CI checks",
    one(
        "Clean light-mode developer code-review web screen showing a split diff panel over 12 seconds: line '-   delay = 50' turns highlighted emerald '+   backoff = exp(retry) * 2', two inline review comments slide open cleanly, and the bottom status pill flips sequentially from 'PENDING (2/3)' to 'ALL 3 CHECKS PASSED'.",
        [
            cons("c1", "text", {"strings": ["PENDING (2/3)", "ALL 3 CHECKS PASSED", "backoff = exp(retry) * 2"], "exact": True}, "ocr", {"cer_max": 0.04}),
            cons("c2", "vlm_checklist", {"items": ["crisp monospace code font", "sequential diff highlight and comment expansion", "steady status transition"]}, "vlm"),
        ],
        [
            rub("r1", "Is the monospace diff code '+   backoff = exp(retry) * 2' cleanly readable without garbling?", "controllability"),
            rub("r2", "Does the CI badge cleanly transition from 'PENDING (2/3)' to 'ALL 3 CHECKS PASSED'?", "controllability"),
            rub("r3", "Do two inline review comment cards expand smoothly without pushing text off-screen?", "controllability"),
            rub("r4", "Are red deletion and green addition diff highlights aligned to lines?", "controllability"),
            rub("r5", "Zero text shimmer across 12 seconds?", "realism"),
        ],
    ),
    ["ocr_cer", "state_accuracy"], ["vlm_aesthetic"],
    ffa("Web UI code components handle syntax highlighting and state transitions directly.", "Pure DiT cannot render legible long monospace code diffs over 12 seconds.", ["C"]),
    (["C"], ["D"], "Monospace syntax-highlighted UI diff sequence."),
    dur=12, fps=24,
))

V1_EXT.append(task(
    "R1_20", "R1_pure_code", "R1c_ui_motion_graphics",
    axes(["text_formula", "count_order"], ["clean_typography"], dur="8-10s"),
    "Multi-channel audio mixer UI with crisp dB meters and mute-solo state transitions",
    one(
        "Dark studio DAW mixer interface showing 4 vertical channel strips ('VOX', 'BASS', 'DRUMS', 'SYNTH') with crisp calibrated dB scale marks ('+6', '0', '-12', '-48'). At 3s, the orange 'SOLO' button lights up on 'DRUMS' while channel 'BASS' fader slides cleanly down to '-12.0 dB' and header badge displays 'ACTIVE: DRUMS SOLO'.",
        [
            cons("c1", "text", {"strings": ["VOX", "BASS", "DRUMS", "SYNTH", "-12.0 dB", "ACTIVE: DRUMS SOLO"], "exact": True}, "ocr", {"cer_max": 0.04}),
            cons("c2", "count", {"what": "channel_strips", "value": 4}, "program"),
        ],
        [
            rub("r1", "Are all 4 channel strip labels ('VOX', 'BASS', 'DRUMS', 'SYNTH') sharp and aligned?", "controllability"),
            rub("r2", "Does 'BASS' fader knob glide smoothly to '-12.0 dB' mark?", "controllability"),
            rub("r3", "Does the 'SOLO' pill illuminate cleanly on 'DRUMS' with 'ACTIVE: DRUMS SOLO' readout?", "controllability"),
            rub("r4", "Do vertical peak LED meters animate smoothly in crisp segmented bars?", "controllability"),
            rub("r5", "Are dB scale tick labels legible and stationary?", "realism"),
        ],
    ),
    ["ocr_cer", "count_acc"], ["vlm_aesthetic"],
    ffa("Programmatic UI sliders + meter bars render deterministically.", "Pure DiT smears dense dB scales and decouples fader position from readout numbers.", ["C"]),
    (["C"], ["D"], "Paired in CP_10 against smoky jazz club R2_08 -> studio DAW UI."),
    dur=8, fps=24,
))

V1_EXT.append(task(
    "R1_21", "R1_pure_code", "R1c_ui_motion_graphics",
    axes(["text_formula", "count_order"], ["clean_typography"], dur="8-10s"),
    "Calendar sprint Kanban board smoothly moving 3 cards across workflow columns",
    one(
        "Clean light productivity Kanban board with 3 columns ('TODO: 2', 'IN REVIEW: 1', 'MERGED: 0'). Over 8 seconds, task card '#402 AUTH PATCH' slides cleanly from column 1 into column 2 and then column 3 while column header counters update atomically to 'TODO: 1', 'IN REVIEW: 1', and 'MERGED: 1'.",
        [
            cons("c1", "text", {"strings": ["#402 AUTH PATCH", "TODO: 1", "IN REVIEW: 1", "MERGED: 1"], "exact": True}, "ocr", {"cer_max": 0.04}),
            cons("c2", "count", {"what": "columns", "value": 3}, "program"),
        ],
        [
            rub("r1", "Do the 3 column headers update arithmetically as the card moves across?", "controllability"),
            rub("r2", "Does '#402 AUTH PATCH' stay sharp and unblurred throughout horizontal drag?", "controllability"),
            rub("r3", "Do unmoved cards stay completely stationary in their columns?", "preservation"),
            rub("r4", "Are card drop shadows and borders clean?", "realism"),
            rub("r5", "Are header totals consistent with visible card counts?", "controllability"),
        ],
    ),
    ["ocr_cer", "state_accuracy"], ["vlm_aesthetic"],
    ffa("DOM layout transitions guarantee invariant card counts and typography.", "Pure DiT melts card text during dragging and fails column counter conservation.", ["C"]),
    (["C"], ["D"], "Stateful Kanban board card transfer + count conservation."),
    dur=8, fps=24,
))

V1_EXT.append(task(
    "R1_22", "R1_pure_code", "R1d_cad_kinematics",
    axes(["geometry_kinematics", "numeric_physics"], ["clean_typography"], dur="8-10s"),
    "Scotch yoke sinusoidal harmonic actuator converting uniform crank angle to x = R cos(wt)",
    one(
        "Precision 2D mechanical CAD diagram on white grid paper: a blue crank pin rotating clockwise at constant angular speed inside a vertical brass slot drives a horizontal red piston rod in exact simple harmonic motion. On the right, a live synchronized green trace draws 'x(t) = 1.00 cos(2*pi*t/2)' matching the piston position.",
        [
            cons("c1", "text", {"strings": ["x(t) = 1.00 cos(2*pi*t/2)"], "exact": True}, "ocr", {"cer_max": 0.04}),
            cons("c2", "vlm_checklist", {"items": ["crank pin stays locked inside vertical slot", "horizontal rod moves strictly in x without y drift", "sine curve trace aligns horizontally with piston tip"]}, "vlm"),
        ],
        [
            rub("r1", "Does the rotating pin track flush inside the vertical slotted yoke without clipping through?", "physics"),
            rub("r2", "Does the horizontal piston slide smoothly back and forth strictly along the x-axis?", "physics"),
            rub("r3", "Does the live green waveform align at the exact vertical height/phase of the mechanism?", "controllability"),
            rub("r4", "Is the equation 'x(t) = 1.00 cos(2*pi*t/2)' clean and legible?", "controllability"),
            rub("r5", "Is CAD drafting linework crisp?", "realism"),
        ],
    ),
    ["kinematic_error", "ocr_cer"], ["vlm_aesthetic"],
    ffa("Closed-form trig kinematics drive Scotch yoke geometry identically.", "Pure DiT decouples crank pin from slot wall and breaks phase match with the graph.", ["C"]),
    (["C"], ["D"], "Exact mechanical-to-sinusoid kinematic coupling."),
    dur=8, fps=24,
))

V1_EXT.append(task(
    "R1_23", "R1_pure_code", "R1d_cad_kinematics",
    axes(["geometry_kinematics", "numeric_physics"], ["clean_typography"], dur="8-10s"),
    "Eccentric elliptical cam and spring-loaded roller follower lift-curve plotter",
    one(
        "Clean technical CAD side view on slate background: an elliptical cam profile turns smoothly 2 full revolutions over 8 seconds, pushing a vertical spring-loaded roller follower upward twice per turn while plotting a crisp bottom lift-curve chart reading 'MAX LIFT: 24.0 mm | 2 CYCLES/REV'.",
        [
            cons("c1", "text", {"strings": ["MAX LIFT: 24.0 mm", "2 CYCLES/REV"], "exact": True}, "ocr", {"cer_max": 0.04}),
            cons("c2", "vlm_checklist", {"items": ["roller maintains continuous tangent contact on cam rim", "coil spring compresses coherently as follower rises", "4 total lift peaks across 2 revolutions"]}, "vlm"),
        ],
        [
            rub("r1", "Does the circular roller maintain tangent rolling contact on the elliptical cam surface?", "physics"),
            rub("r2", "Does the helical spring compress and extend smoothly without losing coil count?", "controllability"),
            rub("r3", "Does the bottom lift plot show 2 lift cycles per revolution cleanly?", "physics"),
            rub("r4", "Is 'MAX LIFT: 24.0 mm | 2 CYCLES/REV' legible and crisp?", "controllability"),
            rub("r5", "Is line weight clean and uniform?", "realism"),
        ],
    ),
    ["kinematic_error", "ocr_cer"], ["vlm_aesthetic"],
    ffa("Parametric cam contact profile and spring helix formulas are exact in code.", "Pure DiT lets follower float above or penetrate cam surface and mutates spring coils.", ["C"]),
    (["C"], ["D"], "Tangent cam-follower kinematics + helical spring deformation."),
    dur=8, fps=24,
))

V1_EXT.append(task(
    "R1_24", "R1_pure_code", "R1d_cad_kinematics",
    axes(["geometry_kinematics", "text_formula"], ["clean_typography"], dur="8-10s", asset="mesh_cc0"),
    "Orthographic wireframe 3:1 spur gear mesh verification with involute pitch circles",
    one(
        "Clean orthographic engineering blueprint view derived from the 3:1 spur gear pair mesh: a 12-tooth copper pinion on the left meshes without overlap against a 36-tooth steel spur gear on the right, highlighting dashed pitch-circle tangency and crisp center-distance badge 'Z1=12 | Z2=36 | CD = 1.20 m | 3:1'.",
        [
            cons("c1", "text", {"strings": ["Z1=12", "Z2=36", "CD = 1.20 m", "3:1"], "exact": True}, "ocr", {"cer_max": 0.03}),
            cons("c2", "vlm_checklist", {"items": ["clear tangent dashed pitch circles", "teeth interleave cleanly at mesh point", "left gear turns 3x faster than right gear"]}, "vlm"),
        ],
        [
            rub("r1", "Do pinion teeth cleanly enter spaces between larger gear teeth without overlapping?", "physics"),
            rub("r2", "Does the smaller 12-tooth gear rotate visibly 3 times faster than the 36-tooth gear?", "physics"),
            rub("r3", "Are dashed pitch circles shown touching tangentially at the mesh point?", "controllability"),
            rub("r4", "Are 'Z1=12', 'Z2=36', 'CD = 1.20 m', and '3:1' sharp and uncorrupted?", "controllability"),
            rub("r5", "Is blueprint vector grid crisp?", "realism"),
        ],
    ),
    ["kinematic_error", "ocr_cer"], ["vlm_aesthetic"],
    ffa("Involute pitch geometry + 3:1 angular phase relationship are exact in code.", "Pure DiT melts meshing teeth and loses the 3:1 speed ratio.", ["C"]),
    (["C"], ["D"], "Paired in CP_11 against photoreal brass gear forge scene R3c_11."),
    dur=8, fps=24, asset_ids=["A_mesh_gear_3to1"],
))

# =========================================================================
# R2 Pure-DiT Additions (+12 -> total 24: 4 per R2a..R2c)
# =========================================================================
V1_EXT.append(task(
    "R2_13", "R2_pure_dit", "R2a_human_acting",
    axes(["none"], ["human_anatomy", "photoreal_lighting", "organic_motion"], coup="none", dur="8-10s"),
    "Grandmother threading fine sewing needle by warm sunlit lace curtain",
    one(
        "Tender shallow-focus portrait beside a sunlit cottage window: an elderly woman in reading glasses squints gently in quiet concentration as her weathered fingers steady a silver sewing needle and guide a thin crimson cotton thread through its eye, soft dust motes floating through lace curtain glow.",
        [
            cons("c1", "vlm_checklist", {"items": ["expressive wrinkles and focused eye squinting", "coherent elderly hands holding tiny needle", "soft backlit window lace atmosphere"]}, "vlm"),
        ],
        [
            rub("r1", "Do the woman's eyes, glasses reflection, and expression look genuinely human and natural?", "realism"),
            rub("r2", "Do fingers maintain realistic skin texture and plausible five-finger geometry?", "realism"),
            rub("r3", "Do needle and thin red thread align believably without erratic teleportation?", "realism"),
            rub("r4", "Are backlit lace curtains and floating dust motes soft and cinematic?", "realism"),
            rub("r5", "Is identity consistent over 8 seconds?", "preservation"),
        ],
    ),
    ["anatomy_score"], ["videoscore2", "vbench2_human_fidelity"],
    ffa("Subtle elderly skin pores, micro-squinting, and tactile needle threading break Pure Code.", "Photoreal human micro-acting benchmark for Pure DiT.", ["D"]),
    (["D"], ["C"], "Intimate fine-motor human expression."),
    dur=8, fps=24,
))

V1_EXT.append(task(
    "R2_14", "R2_pure_dit", "R2a_human_acting",
    axes(["none"], ["human_anatomy", "fluid_fire_smoke", "photoreal_lighting"], coup="none", dur="8-10s"),
    "Ballet dancer executing slow pirouette through swirling theatrical dry-ice fog",
    one(
        "Dramatic dark theater stage illuminated by a crisp overhead cool-white spotlight beam: a ballerina in a flowing silk tulle dress spins gracefully en pointe, her arms sweeping smoothly through ankle-deep swirling dry-ice vapor that curls into luminous vortices behind her pleated skirt hem.",
        [
            cons("c1", "vlm_checklist", {"items": ["graceful continuous human pirouette balance", "translucent swirling silk tulle layers", "swirling dry-ice fog reacting to spin"]}, "vlm"),
        ],
        [
            rub("r1", "Do the dancer's limbs, neck line, and pointe balance look anatomically convincing?", "realism"),
            rub("r2", "Does layered tulle fabric flare and ripple organically during rotation?", "realism"),
            rub("r3", "Does ankle-deep dry-ice vapor curl coherently in the wake of spinning movement?", "realism"),
            rub("r4", "Is overhead spotlight volumetric falloff natural?", "realism"),
            rub("r5", "Zero limb duplication during 360-deg turns?", "preservation"),
        ],
    ),
    ["anatomy_score", "temporal_stability"], ["videoscore2", "vbench2_human_fidelity"],
    ffa("Coupled human spin + flowing multilayer silk + vortex stage fog overwhelm Pure Code.", "Pure DiT showcase for athletic human grace + fluid cloth/vapor.", ["D"]),
    (["D"], ["C"], "Human choreography + coupled cloth & fog wakes."),
    dur=8, fps=24,
))

V1_EXT.append(task(
    "R2_15", "R2_pure_dit", "R2a_human_acting",
    axes(["none"], ["human_anatomy", "photoreal_lighting"], coup="none", dur="8-10s"),
    "Watchmaker gently setting balance wheel with brass tweezers under loupe",
    one(
        "Extreme close-up under crisp daylight bench lamp: a Swiss horologist wearing an eye loupe uses fine pointed brass tweezers to delicately seat a tiny oscillating gold balance wheel inside a miniature open mechanical caliber, capturing steady breathing restraint, fingernail realism, and intricate jeweled bridge sheen.",
        [
            cons("c1", "vlm_checklist", {"items": ["realistic hand steadiness and tweezer grip", "eyepiece loupe worn naturally", "authentic brushed steel and ruby jewel reflections"]}, "vlm"),
        ],
        [
            rub("r1", "Do hand skin folds, fingernails, and brass tweezer contact look photorealistic?", "realism"),
            rub("r2", "Is watchmaker facial profile and loupe geometry natural?", "realism"),
            rub("r3", "Do metallic gears, screws, and jewel bearings sparkle naturally under bench light?", "realism"),
            rub("r4", "Is motion slow, controlled, and free of melting metal parts?", "preservation"),
            rub("r5", "Shallow macro depth of field renders smoothly?", "realism"),
        ],
    ),
    ["anatomy_score"], ["videoscore2"],
    ffa("Macro skin pores + precision tool contact + horology micro-reflections break Pure Code.", "Pure DiT excels at shallow-DOF craft close-ups.", ["D"]),
    (["D"], ["C"], "Paired in CP_12 against layered HUD callout macro R3a_10."),
    dur=8, fps=24,
))

V1_EXT.append(task(
    "R2_16", "R2_pure_dit", "R2a_human_acting",
    axes(["none"], ["human_anatomy", "organic_motion", "photoreal_lighting"], coup="none", dur="8-10s"),
    "Street violinist playing passionately on wet cobblestones at twilight",
    one(
        "Handheld medium shot on a misty European cobblestone square at dusk: a street violinist in a wool overcoat draws a horsehair bow briskly across strings, leaning expressively into warm shopfront amber glow while distant pedestrians stroll softly out of focus behind flickering café lanterns.",
        [
            cons("c1", "vlm_checklist", {"items": ["coordinated bowing arm and left-hand fingering", "expressive facial emotion matching tempo", "authentic warm shopfront twilight bokeh"]}, "vlm"),
        ],
        [
            rub("r1", "Do bowing right arm and left fingerboard hand synchronize naturally without merging with strings?", "realism"),
            rub("r2", "Do wool overcoat folds, scarf motion, and facial passion feel authentic?", "realism"),
            rub("r3", "Are twilight amber lantern reflections on damp cobblestones photorealistic?", "realism"),
            rub("r4", "Do background passersby move naturally out of focus?", "realism"),
            rub("r5", "Violin scroll and chinrest stay consistent?", "preservation"),
        ],
    ),
    ["anatomy_score"], ["videoscore2", "vbench2_human_fidelity"],
    ffa("Expressive street performance + wool coat + wet evening ambiance break Pure Code.", "Pure DiT native domain.", ["D"]),
    (["D"], ["C"], "Outdoor twilight human musical performance."),
    dur=8, fps=24,
))

V1_EXT.append(task(
    "R2_17", "R2_pure_dit", "R2b_organic_fluid_nature",
    axes(["none"], ["organic_motion", "fluid_fire_smoke", "photoreal_lighting"], coup="none", dur="8-10s"),
    "Humpback whale breaching cleanly through glassy morning fjord water",
    one(
        "Wide coastal film shot across an emerald mist-shrouded fjord at dawn: a massive barnacle-crusted humpback whale rockets vertically out of dark mirror-calm water, twisting its white-edged pectoral fins mid-air before crashing back in an explosive glistening curtain of white spray and concentric ripples.",
        [
            cons("c1", "vlm_checklist", {"items": ["massive barnacled whale skin texture", "coherent mid-air twist and heavy splash impact", "mountain fjord reflection and mist"]}, "vlm"),
        ],
        [
            rub("r1", "Do the whale's proportions, baleen pleats, and pectoral fins look biologically convincing?", "realism"),
            rub("r2", "Does water peel off skin in realistic sheets and glistening droplets during breach?", "realism"),
            rub("r3", "Are explosive splash curtains and expanding circular surface waves natural?", "realism"),
            rub("r4", "Are morning fjord pines and mist reflections coherent?", "realism"),
            rub("r5", "Motion feels massive and heavy rather than weightless?", "realism"),
        ],
    ),
    ["temporal_stability"], ["videoscore2"],
    ffa("Organic barnacle skin + massive water sheet peeling + fjord mist strain Pure Code.", "Photoreal wildlife + fluid splash strength for Pure DiT.", ["D"]),
    (["D"], ["C"], "Large-scale marine wildlife breach dynamics."),
    dur=8, fps=24,
))

V1_EXT.append(task(
    "R2_18", "R2_pure_dit", "R2b_organic_fluid_nature",
    axes(["none"], ["organic_motion", "photoreal_lighting"], coup="none", dur="8-10s"),
    "Starling murmuration ribbons undulating over twilight reed marsh",
    one(
        "Wide tripod shot looking across silhouette wetland reeds beneath a violet-amber dusk sky: thousands of tiny dark starlings swirl together as a single fluid ribbon-like murmuration cloud, splitting, twisting, and rippling cleanly across glowing sunset clouds without flickering into static noise.",
        [
            cons("c1", "vlm_checklist", {"items": ["coherent fluid density waves of swirling birds", "natural violet-gold dusk sky gradient", "foreground reeds swaying gently in breeze"]}, "vlm"),
        ],
        [
            rub("r1", "Does the bird flock undulate smoothly like cohesive organic smoke ribbons rather than static confetti?", "realism"),
            rub("r2", "Are twilight sky colors and water marsh reflections filmic and rich?", "realism"),
            rub("r3", "Do foreground dark reeds sway gently in natural wind phase?", "realism"),
            rub("r4", "Are bird silhouettes sharp enough to read as a living flock?", "realism"),
            rub("r5", "Is temporal evolution coherent across 8 seconds?", "preservation"),
        ],
    ),
    ["motion_smoothness"], ["videoscore2"],
    ffa("Emergent thousands-agent feathered flight + dusk atmospheric scattering break Pure Code.", "Organic collective motion showcase for Pure DiT.", ["D"]),
    (["D"], ["C"], "Swarm murmuration + natural atmospheric lighting."),
    dur=8, fps=24,
))

V1_EXT.append(task(
    "R2_19", "R2_pure_dit", "R2b_organic_fluid_nature",
    axes(["none"], ["fluid_fire_smoke", "material_refraction", "photoreal_lighting"], coup="none", dur="8-10s"),
    "Slow-motion crimson honey ribbon folding over warm buttered sourdough slice",
    one(
        "Extreme macro culinary lighting shot: golden viscous wildflower honey pours lazily off a wooden dipper, coiling into glossy self-folding ribbons atop coarse open crumb of toasted sourdough bread, trapping tiny glowing air bubbles inside translucent amber droplets.",
        [
            cons("c1", "vlm_checklist", {"items": ["characteristic viscous honey coiling folds", "translucent amber honey depth and micro-bubbles", "crusty porous sourdough crumb texture"]}, "vlm"),
        ],
        [
            rub("r1", "Does viscous honey coil naturally upon touching the bread instead of splashing like water?", "realism"),
            rub("r2", "Do warm backlight and subsurface amber transmission illuminate internal bubbles?", "realism"),
            rub("r3", "Are sourdough crust blisters and porous crumb alveoli tactile and crisp?", "realism"),
            rub("r4", "Is the wooden honey dipper steady?", "preservation"),
            rub("r5", "Are specular highlights rich and glossy?", "realism"),
        ],
    ),
    ["temporal_stability"], ["videoscore2"],
    ffa("Non-Newtonian viscous coiling + subsurface honey bubbles + porous bread crust break Pure Code.", "Tactile food macro showcase for Pure DiT.", ["D"]),
    (["D"], ["C"], "Visco-elastic fluid rope coiling + subsurface gastronomy."),
    dur=8, fps=24,
))

V1_EXT.append(task(
    "R2_20", "R2_pure_dit", "R2b_organic_fluid_nature",
    axes(["none"], ["organic_motion", "photoreal_lighting"], coup="none", dur="8-10s"),
    "Monsoon rain sweeping over vibrant emerald rice terraces with bamboo leaves",
    one(
        "Slow tracking shot along mist-covered terraced mountain paddies as silver tropical rain sheets sweep diagonally across mirror-like flooded rice steps, pockmarking water with overlapping ripple rings while broad emerald banana leaves bob under heavy falling raindrops.",
        [
            cons("c1", "vlm_checklist", {"items": ["dense overlapping raindrop ripple rings on terraces", "sweeping diagonal rain haze across valley", "natural leaf bounce under rain impacts"]}, "vlm"),
        ],
        [
            rub("r1", "Do concentric ripples multiply organically across water-filled rice paddies?", "realism"),
            rub("r2", "Do foreground bamboo and banana leaves flex realistically from drop hits?", "realism"),
            rub("r3", "Does misty valley depth recede cleanly in atmospheric layers?", "realism"),
            rub("r4", "Are diagonal rain streaks natural and motion-blurred?", "realism"),
            rub("r5", "Terrace mud walls remain geometrically stable?", "preservation"),
        ],
    ),
    ["temporal_stability"], ["videoscore2"],
    ffa("Multi-scale rain ripples + swaying wet foliage + mountain monsoon haze overwhelm Pure Code.", "Pure DiT environmental strength.", ["D"]),
    (["D"], ["C"], "Multi-scale meteorological water-foliage dynamics."),
    dur=8, fps=24,
))

V1_EXT.append(task(
    "R2_21", "R2_pure_dit", "R2c_cinematic_vfx",
    axes(["none"], ["fluid_fire_smoke", "material_refraction", "photoreal_lighting"], coup="none", dur="8-10s"),
    "Iridescent soap bubble drifting through golden forest sunbeams before popping",
    one(
        "Ultra-crisp 4K macro tracking close-up inside a quiet pine glade: a fist-sized iridescent soap bubble drifts lazily through dappled golden sunbeams, displaying swirling rainbow thin-film interference currents across its curved surface before softly snapping into tiny sunlit mist droplets at 7 seconds.",
        [
            cons("c1", "vlm_checklist", {"items": ["swirling thin-film rainbow interference patterns", "deformed forest reflections on spherical membrane", "gentle mist burst dispersion"]}, "vlm"),
        ],
        [
            rub("r1", "Do swirling magenta-cyan-gold thin-film bands evolve fluidly across the bubble skin?", "realism"),
            rub("r2", "Does the curved sphere accurately wrap inverted forest light reflections?", "realism"),
            rub("r3", "Are soft bokeh pine needles and golden light rays cinematic?", "realism"),
            rub("r4", "Does the late pop release fine droplets naturally without jarring jump-cut?", "realism"),
            rub("r5", "Bubble trajectory floats smoothly in gentle air?", "realism"),
        ],
    ),
    ["temporal_stability"], ["videoscore2"],
    ffa("Thin-film optical interference turbulence + soft burst dynamics are costly in Pure Code.", "Optical micro-VFX strength for Pure DiT.", ["D"]),
    (["D"], ["C"], "Swirling thin-film optics + soft rupture."),
    dur=8, fps=24,
))

V1_EXT.append(task(
    "R2_22", "R2_pure_dit", "R2c_cinematic_vfx",
    axes(["none"], ["material_refraction", "photoreal_lighting", "organic_motion"], coup="none", dur="8-10s"),
    "Glowing bioluminescent jellyfish pulsing gracefully through abyssal blue currents",
    one(
        "Deep ocean macro shot against velvety midnight-blue water: three translucent moon jellyfish pulse rhythmically upward, glowing with soft neon-cyan and violet bioluminescence along delicate scalloped bells as trailing gossamer oral arms drift lazily in glowing plankton currents.",
        [
            cons("c1", "vlm_checklist", {"items": ["smooth rhythmic bell contraction cycles", "translucent glowing internal canals", "graceful trailing translucent tentacles"]}, "vlm"),
        ],
        [
            rub("r1", "Do all jellyfish bells contract and relax smoothly in rhythmic propulsion?", "realism"),
            rub("r2", "Does bioluminescent glow illuminate semi-transparent bell tissues realistically?", "realism"),
            rub("r3", "Do gossamer tentacles trail fluidly behind bell motion without breaking apart?", "realism"),
            rub("r4", "Are tiny illuminated plankton motes scattered realistically in depth?", "realism"),
            rub("r5", "Is abyssal underwater lighting rich and noise-free?", "realism"),
        ],
    ),
    ["motion_smoothness"], ["videoscore2"],
    ffa("Soft subsurface bioluminescent membranes + flowing gossamer filaments challenge Pure Code.", "Pure DiT aesthetic sweet spot.", ["D"]),
    (["D"], ["C"], "Translucent bioluminescent marine motion."),
    dur=8, fps=24,
))

V1_EXT.append(task(
    "R2_23", "R2_pure_dit", "R2c_cinematic_vfx",
    axes(["none"], ["fluid_fire_smoke", "photoreal_lighting"], coup="none", dur="8-10s"),
    "Steam locomotive charging across snowy stone viaduct under dawn frost glow",
    one(
        "Sweeping low-angle telephoto film shot beside an icy alpine stone arch bridge at frosty rose dawn: a weathered black iron steam locomotive thunders across the viaduct, blasting dense billowing white steam plumes backlit pink by sunrise while golden sparks scatter cleanly beneath piston rods.",
        [
            cons("c1", "vlm_checklist", {"items": ["weathered iron locomotive and rhythmic drive pistons", "dense sunrise-tinted billowing steam plumes", "snow-covered alpine stone arches"]}, "vlm"),
        ],
        [
            rub("r1", "Do heavy black iron carriages and coupled drive wheels look weathered and solid?", "realism"),
            rub("r2", "Do dense smoke and steam clouds billow backward organically tinted rose-gold by dawn?", "realism"),
            rub("r3", "Are frost crystals on spruce trees and stone archways photorealistic?", "realism"),
            rub("r4", "Do headlight glare and piston exhaust haze harmonize cleanly?", "realism"),
            rub("r5", "Viaduct stone arches remain rock-steady?", "preservation"),
        ],
    ),
    ["temporal_stability"], ["videoscore2"],
    ffa("Period steam engine weathering + giant volumetric sunrise smoke clouds overwhelm Pure Code.", "Cinematic filmic scale for Pure DiT.", ["D"]),
    (["D"], ["C"], "Epic volumetric dawn steam + iron locomotive."),
    dur=8, fps=24,
))

V1_EXT.append(task(
    "R2_24", "R2_pure_dit", "R2c_cinematic_vfx",
    axes(["none"], ["fluid_fire_smoke", "material_refraction", "photoreal_lighting"], coup="none", dur="8-10s"),
    "Glassblower rotating molten orange glass gather inside fiery glory-hole furnace",
    one(
        "Rich dark workshop shot looking into a glowing ceramic glass furnace: a master glassblower steadily spins a steel blowpipe holding a radiant taffy-like orb of white-hot molten glass, pulling glowing amber tendrils while heat shimmer warps the air above fiery kiln bricks.",
        [
            cons("c1", "vlm_checklist", {"items": ["incandescent molten glass sagging smoothly on spin", "convincing optical heat shimmer distortion", "warm orange reflections on tools and apron"]}, "vlm"),
        ],
        [
            rub("r1", "Does incandescent molten glass shift smoothly from blinding white-yellow to glowing amber?", "realism"),
            rub("r2", "Does rotating steel blowpipe support sagging viscoelastic glass naturally?", "realism"),
            rub("r3", "Are furnace brick cracks and thermal air shimmer believable?", "realism"),
            rub("r4", "Do warm orange reflections wash coherently across gloved hands and steel marver?", "realism"),
            rub("r5", "Blowpipe remains rigid and straight?", "preservation"),
        ],
    ),
    ["temporal_stability"], ["videoscore2"],
    ffa("Blackbody incandescent emission + viscoelastic sagging + air refraction shimmer break Pure Code.", "High-temperature optical VFX strength for Pure DiT.", ["D"]),
    (["D"], ["C"], "Blackbody radiative glow + molten glass viscosity."),
    dur=8, fps=24,
))

# =========================================================================
# R3a Weak Layer Hybrid Additions (+9 -> total 18, ≈ W3)
# =========================================================================
V1_EXT.append(task(
    "R3a_10", "R3_hybrid", "R3a_weak_layer",
    axes(["text_formula", "geometry_kinematics"], ["photoreal_lighting", "material_refraction", "clean_typography"], coup="weak", dur="8-10s"),
    "Macro mechanical watch escapement paired with synchronized crisp beat-rate HUD",
    one(
        "Photorealistic macro close-up of an open gold and blued-steel mechanical watch movement ticking rapidly under crisp studio lighting, overlaid with crisp screen-locked vector callout boxes pointing cleanly at the balance wheel and jewel bearing reading '28,800 VPH', 'AMP 295 deg', and '+0.4 s/day'.",
        [
            cons("c1", "text", {"strings": ["28,800 VPH", "AMP 295 deg", "+0.4 s/day"], "exact": True}, "ocr", {"cer_max": 0.04}),
            cons("c2", "vlm_checklist", {"items": ["macro metallic reflections on balance wheel", "crisp vector callout lines without blur", "zero text shimmer during oscillation"]}, "vlm"),
        ],
        [
            rub("r1", "Are blued screws, ruby jewels, and rapid balance wheel oscillations photorealistic?", "realism"),
            rub("r2", "Are all three callout values ('28,800 VPH', 'AMP 295 deg', '+0.4 s/day') razor-sharp?", "controllability"),
            rub("r3", "Do thin vector leader lines stay steady and crisp over bright metal glints?", "seam"),
            rub("r4", "Does foreground text stay free of gear motion smear?", "controllability"),
            rub("r5", "Is macro lighting clean and balanced?", "realism"),
        ],
    ),
    ["ocr_cer", "hud_stability"], ["videoscore2"],
    ffa("Macro brushed-gold horology + ruby speculars cost huge modeling work in Pure Code.", "Pure DiT smears callout lines and corrupts decimal horology numbers.", ["H1"]),
    (["H1"], ["C", "D"], "Paired in CP_12 against pure-acting watchmaker R2_15."),
    seam=["hud_integration"], dur=8, fps=24,
))

V1_EXT.append(task(
    "R3a_11", "R3_hybrid", "R3a_weak_layer",
    axes(["text_formula", "count_order"], ["photoreal_lighting", "fluid_fire_smoke", "clean_typography"], coup="weak", dur="8-10s"),
    "Photoreal wind-tunnel car aerodynamics smoke test with live drag coefficient overlay",
    one(
        "Dark wind-tunnel studio footage showing sleek white laminar smoke filaments curving tightly over the glossy crimson hood and roofline of a carbon-fiber sports car inside crisp overhead spotlights, overlaid with an anchored glass corner card showing live telemetry 'WIND 120 km/h', 'Cd = 0.274', and 'DOWNFORCE 1,850 N'.",
        [
            cons("c1", "text", {"strings": ["WIND 120 km/h", "Cd = 0.274", "DOWNFORCE 1,850 N"], "exact": True}, "ocr", {"cer_max": 0.04}),
            cons("c2", "vlm_checklist", {"items": ["coherent curving white aerodynamic smoke streamlines", "glossy sports car paint reflections", "crisp screen-locked drag panel"]}, "vlm"),
        ],
        [
            rub("r1", "Do smooth white laminar smoke ribbons hug the car silhouette and swirl cleanly off the rear spoiler?", "realism"),
            rub("r2", "Are 'WIND 120 km/h', 'Cd = 0.274', and 'DOWNFORCE 1,850 N' sharp and readable?", "controllability"),
            rub("r3", "Are sports car reflections and dark tunnel spots photorealistic?", "realism"),
            rub("r4", "Does the corner glass telemetry card integrate seamlessly without flickering?", "seam"),
            rub("r5", "Car body geometry stays rock-steady?", "preservation"),
        ],
    ),
    ["ocr_cer", "hud_stability"], ["videoscore2"],
    ffa("Laminar-to-turbulent wake streamlines over a curved chassis break lightweight Pure Code.", "Pure DiT scrambles 'Cd = 0.274' and dense numeric units.", ["H1"]),
    (["H1"], ["C", "D"], "Wind-tunnel CFD aesthetics + exact vector telemetry."),
    seam=["ui_compositing"], dur=8, fps=24,
))

V1_EXT.append(task(
    "R3a_12", "R3_hybrid", "R3a_weak_layer",
    axes(["text_formula", "count_order"], ["photoreal_lighting", "organic_motion", "clean_typography"], coup="weak", dur="8-10s"),
    "Photoreal surgical microscope blood-flow capillary view with live velocity overlay",
    one(
        "Brightfield optical microscope footage showing translucent red blood cells pulsing and squeezing naturally through branching capillaries inside living tissue, overlaid with a crisp medical diagnostic sidebar tracking crisp numbers 'FLOW 1.42 mm/s', 'RBC COUNT: 48', and 'RBC_OX: 97%'.",
        [
            cons("c1", "text", {"strings": ["FLOW 1.42 mm/s", "RBC COUNT: 48", "RBC_OX: 97%"], "exact": True}, "ocr", {"cer_max": 0.04}),
            cons("c2", "vlm_checklist", {"items": ["organic flexing red blood discs in capillaries", "clean brightfield optical bokeh", "crisp medical diagnostic card"]}, "vlm"),
        ],
        [
            rub("r1", "Do red blood cells deform organically through narrow capillary forks?", "realism"),
            rub("r2", "Are 'FLOW 1.42 mm/s', 'RBC COUNT: 48', and 'RBC_OX: 97%' razor-sharp?", "controllability"),
            rub("r3", "Does the diagnostic sidebar harmonize cleanly with brightfield background?", "seam"),
            rub("r4", "Are optical depth variations realistic?", "realism"),
            rub("r5", "Zero OCR distortion over pulsating flow?", "controllability"),
        ],
    ),
    ["ocr_cer", "hud_stability"], ["videoscore2"],
    ffa("Deformable organic blood cell squeezing + biological tissue scatter challenge Pure Code.", "Pure DiT cannot keep scientific decimal HUD labels accurate.", ["H1"]),
    (["H1"], ["C", "D"], "Microscopy realism + crisp clinical telemetry overlay."),
    seam=["ui_compositing"], dur=8, fps=24,
))

V1_EXT.append(task(
    "R3a_13", "R3_hybrid", "R3a_weak_layer",
    axes(["text_formula", "camera_trajectory"], ["photoreal_lighting", "organic_motion", "clean_typography"], coup="weak", dur="8-10s", asset="svg"),
    "Glacier crevasse aerial drone survey with synchronized altimeter HUD reticle",
    one(
        "Photorealistic aerial camera sweeping over deep azure ice crevasses and sunlit glacier seracs, overlaid with the crisp green aerospace reticle showing sharp telemetry 'ALT 142.8 m', 'SPD 12.4 m/s', 'TEMP 93.5 C', and centered pitch ladder lines remaining strictly screen-locked against intense white snow glare.",
        [
            cons("c1", "text", {"strings": ["ALT 142.8 m", "SPD 12.4 m/s", "TEMP 93.5 C"], "exact": True}, "ocr", {"cer_max": 0.04}),
            cons("c2", "vlm_checklist", {"items": ["crisp translucent blue glacier ice walls", "green reticle matches reference layout", "HUD legible even over bright snowfields"]}, "vlm"),
        ],
        [
            rub("r1", "Do glacier crevasses, sunlit snow textures, and deep blue ice shadows look photorealistic?", "realism"),
            rub("r2", "Do 'ALT 142.8 m', 'SPD 12.4 m/s', and 'TEMP 93.5 C' read sharply over white snow?", "controllability"),
            rub("r3", "Do center crosshairs and pitch ladder lines stay straight and screen-locked?", "controllability"),
            rub("r4", "Does HUD contrast hold cleanly without disappearing against glare?", "seam"),
            rub("r5", "Camera glide over terrain is smooth?", "preservation"),
        ],
    ),
    ["ocr_cer", "hud_stability"], ["videoscore2"],
    ffa("Detailed glacial ice fracture + atmospheric depth are heavy in Pure Code.", "Pure DiT washes out bright green reticle digits against glaring white snow.", ["H1"]),
    (["H1"], ["C", "D"], "Bright-snow contrast test for layered vector reticle over photoreal ice."),
    seam=["hud_integration"], dur=8, fps=24, asset_ids=["A_svg_hud_reticle"],
))

V1_EXT.append(task(
    "R3a_14", "R3_hybrid", "R3a_weak_layer",
    axes(["text_formula", "count_order"], ["human_anatomy", "photoreal_lighting", "clean_typography"], coup="weak", dur="8-10s"),
    "Concert violinist bow-pressure live sensor waveform over stage performance",
    one(
        "Warm concert hall medium shot of a violinist performing rapid spiccato strokes under golden spotlights, overlaid at the bottom with a translucent obsidian bar plotting a sharp live synchronized dual-channel trace labeled 'BOW FORCE: 1.85 N' and 'TEMPO: 132 BPM' with crisp grid ticks.",
        [
            cons("c1", "text", {"strings": ["BOW FORCE: 1.85 N", "TEMPO: 132 BPM"], "exact": True}, "ocr", {"cer_max": 0.04}),
            cons("c2", "vlm_checklist", {"items": ["realistic hand bow grip and concert violin", "clean live waveform peaks synced with strokes", "unblurred bottom HUD digits"]}, "vlm"),
        ],
        [
            rub("r1", "Are human hands, violin varnish, and warm stage spotlight reflections realistic?", "realism"),
            rub("r2", "Do 'BOW FORCE: 1.85 N' and 'TEMPO: 132 BPM' stay completely crisp?", "controllability"),
            rub("r3", "Does the bottom waveform peak rhythmically in sync with bow strokes?", "seam"),
            rub("r4", "Is there zero text shimmer across the lower third?", "controllability"),
            rub("r5", "Violinist identity stays steady?", "preservation"),
        ],
    ),
    ["ocr_cer", "hud_stability"], ["videoscore2"],
    ffa("Expressive concert performance breaks Pure Code.", "Pure DiT cannot maintain crisp synced sensor waveform axes and decimals.", ["H1"]),
    (["H1"], ["C", "D"], "Musical performance + synchronized waveform overlay."),
    seam=["ui_compositing"], dur=8, fps=24,
))

V1_EXT.append(task(
    "R3a_15", "R3_hybrid", "R3a_weak_layer",
    axes(["text_formula", "count_order"], ["photoreal_lighting", "fluid_fire_smoke", "clean_typography"], coup="weak", dur="8-10s"),
    "Lithium battery thermal runaway chamber footage with live 4-thermocouple readout",
    one(
        "Armored lab test chamber camera capturing a metallic battery cell venting dense grey-white thermal runaway sparks and curling smoke plumes beneath harsh fluorescent light. Top-left crisp diagnostic grid tracks four sharp channel boxes: 'TC1: 184 C', 'TC2: 246 C', 'TC3: 312 C', and 'VENTING'.",
        [
            cons("c1", "text", {"strings": ["TC1: 184 C", "TC2: 246 C", "TC3: 312 C", "VENTING"], "exact": True}, "ocr", {"cer_max": 0.04}),
            cons("c2", "vlm_checklist", {"items": ["dense turbulent venting smoke and orange sparks", "4 crisp unsmudged corner readout pills", "chamber reflections natural"]}, "vlm"),
        ],
        [
            rub("r1", "Do thick smoke plumes and incandescent sparks vent naturally from the battery cell?", "realism"),
            rub("r2", "Do 'TC1: 184 C', 'TC2: 246 C', 'TC3: 312 C', and 'VENTING' read cleanly?", "controllability"),
            rub("r3", "Does drifting smoke never obscure or corrupt the overlaid diagnostic text?", "seam"),
            rub("r4", "Are industrial chamber walls and clamped test leads steady?", "preservation"),
            rub("r5", "Zero flicker in diagnostic boxes?", "controllability"),
        ],
    ),
    ["ocr_cer", "hud_stability"], ["videoscore2"],
    ffa("Turbulent multi-phase thermal sparks and thick smoke overwhelm Pure Code.", "Pure DiT smears corner thermocouple digits as smoke fills frame.", ["H1"]),
    (["H1"], ["C", "D"], "Hazardous chamber fluid/smoke + crisp multi-channel telemetry."),
    seam=["hud_integration"], dur=8, fps=24,
))

V1_EXT.append(task(
    "R3a_16", "R3_hybrid", "R3a_weak_layer",
    axes(["text_formula", "geometry_kinematics"], ["photoreal_lighting", "organic_motion", "clean_typography"], coup="weak", dur="8-10s", asset="svg"),
    "Botanical greenhouse timelapse + rotating vector emblem & humidity chart",
    one(
        "Warm glasshouse morning shot where dew-covered fern fronds gently unfurl beneath sunlit mist shafts, paired cleanly with the geometric vector brand badge in the bottom-right corner and a crisp micro-bar panel reading 'AETHER LABS | LIGHT 640 LUX | RH 82%'.",
        [
            cons("c1", "text", {"strings": ["AETHER LABS", "LIGHT 640 LUX", "RH 82%"], "exact": True}, "ocr", {"cer_max": 0.03}),
            cons("c2", "vlm_checklist", {"items": ["organic unfolding fern coils", "hexagonal emblem matches SVG geometry", "mist lighting blends behind UI panel"]}, "vlm"),
        ],
        [
            rub("r1", "Do delicate fern fronds and sunlit water droplets look organic and photorealistic?", "realism"),
            rub("r2", "Does the corner hexagonal orbital emblem remain sharp and undistorted?", "controllability"),
            rub("r3", "Are 'AETHER LABS', 'LIGHT 640 LUX', and 'RH 82%' crisp and free of typos?", "controllability"),
            rub("r4", "Does the translucent badge complement greenhouse sunlight naturally?", "seam"),
            rub("r5", "Zero flicker in typography?", "controllability"),
        ],
    ),
    ["ocr_cer", "shape_symmetry"], ["videoscore2"],
    ffa("Organic unfurling botanical micro-hairs + sunlit mist break Pure Code.", "Pure DiT deforms hexagon emblem vertices and garbles micro-digits.", ["H1"]),
    (["H1"], ["C", "D"], "Botanical photorealism + crisp vector brand/telemetry badge."),
    seam=["ui_compositing"], dur=8, fps=24, asset_ids=["A_svg_brand_emblem"],
))

V1_EXT.append(task(
    "R3a_17", "R3_hybrid", "R3a_weak_layer",
    axes(["text_formula", "count_order"], ["human_anatomy", "photoreal_lighting", "clean_typography"], coup="weak", dur="8-10s"),
    "Olympic sprint start blocks slow-motion shot with crisp split-time biomechanics HUD",
    one(
        "Trackside 120fps slow-motion shot of three sprinters exploding off starting blocks across wet red rubber track lanes under stadium floodlights, with clean lane-tracking vector tags floating smoothly above lane 2 and lane 4 reading 'LANE 2: 0.138 s RT | 10.4 m/s' and 'LANE 4: 0.152 s RT | 10.1 m/s'.",
        [
            cons("c1", "text", {"strings": ["LANE 2: 0.138 s RT", "10.4 m/s", "LANE 4: 0.152 s RT"], "exact": True}, "ocr", {"cer_max": 0.04}),
            cons("c2", "count", {"what": "sprinters", "value": 3}, "program"),
        ],
        [
            rub("r1", "Do three sprinters drive forward athletically with natural limb count and muscle tension?", "realism"),
            rub("r2", "Do lane tags track smoothly beside runners while keeping decimal numbers crisp?", "controllability"),
            rub("r3", "Are water droplets kicked off track rubber and floodlight flares realistic?", "realism"),
            rub("r4", "Are tag leader pointers attached cleanly without blocking athletes' faces?", "seam"),
            rub("r5", "Runner count remains strictly 3?", "controllability"),
        ],
    ),
    ["ocr_cer", "count_acc"], ["videoscore2", "vbench2_human_fidelity"],
    ffa("Photoreal multi-athlete explosive sprinting breaks Pure Code.", "Pure DiT scrambles multiple floating decimal split tags.", ["H1"]),
    (["H1"], ["C", "D"], "Multi-athlete biomechanics + crisp tracked timing callouts."),
    seam=["hud_integration"], dur=8, fps=24,
))

V1_EXT.append(task(
    "R3a_18", "R3_hybrid", "R3a_weak_layer",
    axes(["text_formula", "camera_trajectory"], ["photoreal_lighting", "fluid_fire_smoke", "clean_typography"], coup="weak", dur="8-10s"),
    "Wildfire retardant drop helicopter pass with clean geospatial thermal bar overlay",
    one(
        "News-chopper aerial shot of a heavy firefighting helicopter releasing a sweeping crimson retardant line above smoking pine ridges at dusk, overlaid at bottom-left with a clean vector thermal intensity scale bar ('200 C' .. '850 C') and sharp coordinates 'SECTOR B-09 | WIND NW 18 kt'.",
        [
            cons("c1", "text", {"strings": ["SECTOR B-09", "WIND NW 18 kt", "850 C"], "exact": True}, "ocr", {"cer_max": 0.04}),
            cons("c2", "vlm_checklist", {"items": ["spinning helicopter rotors", "dispersing crimson slurry plume and smoke", "crisp vector gradient bar"]}, "vlm"),
        ],
        [
            rub("r1", "Do helicopter rotor blur, pine smoke plumes, and falling slurry plume look photorealistic?", "realism"),
            rub("r2", "Are 'SECTOR B-09', 'WIND NW 18 kt', and '850 C' legible and unblurred?", "controllability"),
            rub("r3", "Does the gradient thermal legend keep clean tick divisions?", "controllability"),
            rub("r4", "Does the overlay card contrast cleanly against dark forest smoke?", "seam"),
            rub("r5", "Camera panning motion is smooth?", "preservation"),
        ],
    ),
    ["ocr_cer", "hud_stability"], ["videoscore2"],
    ffa("Wildfire smoke turbulence + aerial pine forest + rotor downwash break Pure Code.", "Pure DiT smears vector thermal scale ticks and crisp alphanumeric sector IDs.", ["H1"]),
    (["H1"], ["C", "D"], "Wildfire aerial disaster footage + crisp geospatial HUD."),
    seam=["hud_integration"], dur=8, fps=24,
))

# =========================================================================
# R3b Keyframe Interpolation Additions (+8 -> total 16, ≈ W4)
# =========================================================================
V1_EXT.append(task(
    "R3b_09", "R3_hybrid", "R3b_keyframe_interp",
    axes(["keyframe_lock", "geometry_kinematics"], ["photoreal_lighting", "material_refraction"], coup="keyframe", dur="8-10s", asset="ref_image"),
    "Architectural blueprint wireframe solidifying into sunlit travertine courtyard",
    one(
        "Strictly starting from the isometric wireframe blueprint ('PHASE 01 // ARCHITECTURAL WIREFRAME'), illuminated blueprint edges blossom into warm carved travertine arches, trickling marble basins, and swaying olive trees over 6 seconds before smoothly simplifying back into crisp white architectural elevation lines locked centered at frame end.",
        [
            cons("c1", "text", {"strings": ["PHASE 01 // ARCHITECTURAL WIREFRAME"], "exact": True}, "ocr", {"cer_max": 0.05}),
            cons("c2", "vlm_checklist", {"items": ["frame 1 aligns with blueprint wireframe", "photoreal travertine and olive courtyard mid-clip", "end frame cleanly restores wireframe alignment"]}, "vlm"),
        ],
        [
            rub("r1", "Does opening frame match the dark blueprint schematic and corner title cleanly?", "controllability"),
            rub("r2", "Do carved stone arches, flowing water, and olive foliage appear photorealistic at midpoint?", "realism"),
            rub("r3", "Does geometry stay perspective-aligned back to clean elevation lines at end?", "controllability"),
            rub("r4", "Are intermediate material dissolve transitions smooth without tearing?", "seam"),
            rub("r5", "Opening badge text readable?", "controllability"),
        ],
    ),
    ["keyframe_lock_psnr", "ocr_cer"], ["videoscore2"],
    ffa("Photoreal travertine stone + olive canopy mid-phase overwhelm Pure Code.", "Pure DiT cannot lock exact perspective blueprint lines at start and end.", ["H2", "H4"]),
    (["H2", "H4"], ["C", "D"], "Round-trip blueprint -> photoreal courtyard -> blueprint keyframe lock."),
    dur=8, fps=24, asset_ids=["A_img_start_blueprint"],
))

V1_EXT.append(task(
    "R3b_10", "R3_hybrid", "R3b_keyframe_interp",
    axes(["keyframe_lock", "count_order"], ["organic_motion", "photoreal_lighting"], coup="keyframe", dur="8-10s"),
    "Five aligned brass compass needles spinning organically to spell crisp star formation",
    one(
        "Overhead felt-lined antique map table: five antique brass pocket compasses sit in an exact horizontal row spaced evenly apart, all red needles pointing strictly North (0 deg) on frame 1. A drifting golden breeze flutters paper corners while all five needles spin organically at varied speeds, locking simultaneously to exact 72-degree symmetric pentagon angles on the last frame.",
        [
            cons("c1", "count", {"what": "compasses", "value": 5}, "program"),
            cons("c2", "vlm_checklist", {"items": ["exact horizontal row of 5 compasses", "all 5 point strictly upward on frame 1", "exact 72-deg radial angles on final frame"]}, "vlm"),
        ],
        [
            rub("r1", "Do all 5 compasses begin pointing strictly North in an evenly spaced row?", "controllability"),
            rub("r2", "Do weathered brass bezels, beveled glass, and felt shadows look photorealistic?", "realism"),
            rub("r3", "Do compasses stay strictly count=5 without merging or shifting positions?", "controllability"),
            rub("r4", "Do the needles settle into symmetric 72-deg angles by final frame?", "controllability"),
            rub("r5", "Glass glare reflects naturally as needles spin?", "seam"),
        ],
    ),
    ["count_acc", "keyframe_lock_psnr"], ["videoscore2"],
    ffa("Antique brass glass reflections + fluttering parchment edges break Pure Code.", "Pure DiT cannot align exact 0-deg start and 72-deg endpoint orientations across 5 objects.", ["H2"]),
    (["H2"], ["C", "D"], "Multi-object angular lock bridged by organic breeze motion."),
    dur=8, fps=24,
))

V1_EXT.append(task(
    "R3b_11", "R3_hybrid", "R3b_keyframe_interp",
    axes(["keyframe_lock", "text_formula"], ["fluid_fire_smoke", "photoreal_lighting", "clean_typography"], coup="keyframe", dur="8-10s", asset="ref_image"),
    "Molten gold foundry pour cooling cleanly into locked octagonal lab crest",
    one(
        "Dark blacksmith studio table: glowing molten gold pours smoothly from a graphite crucible into a shallow slate depression, swirling with hot orange sparks and rising heat haze before cooling, hardening, and brightening cleanly into the exact centered geometric emblem frame reading 'QUANTUM OPTICS LAB // 2026'.",
        [
            cons("c1", "text", {"strings": ["QUANTUM OPTICS LAB // 2026"], "exact": True}, "ocr", {"cer_max": 0.04}),
            cons("c2", "vlm_checklist", {"items": ["molten gold fluid pour and sparks early", "natural cooling/solidification transition", "exact octagonal crest and clean text at end frame"]}, "vlm"),
        ],
        [
            rub("r1", "Does glowing liquid gold splash and settle organically with realistic forge sparks?", "realism"),
            rub("r2", "Does cooling metal transition believably into the solid geometric emblem?", "seam"),
            rub("r3", "Does the final frame match the exact octagon crest and 'QUANTUM OPTICS LAB // 2026'?", "controllability"),
            rub("r4", "Is end-frame typography razor-sharp and free of distortion?", "controllability"),
            rub("r5", "Are lighting contrast and sparks filmic?", "realism"),
        ],
    ),
    ["keyframe_lock_psnr", "ocr_cer"], ["videoscore2"],
    ffa("Liquid molten metal fluid + sparks break Pure Code.", "Pure DiT fails to land precisely on the crisp geometric octagon & lab string.", ["H2", "H4"]),
    (["H2", "H4"], ["C", "D"], "Molten metal solidification into locked brand crest."),
    dur=8, fps=24, asset_ids=["A_img_end_logo_lock"],
))

V1_EXT.append(task(
    "R3b_12", "R3_hybrid", "R3b_keyframe_interp",
    axes(["keyframe_lock", "count_order"], ["organic_motion", "photoreal_lighting"], coup="keyframe", dur="8-10s"),
    "Six seasonal oak leaves arranged in circle cycling green to crimson autumn to frost",
    one(
        "Overhead macro shot on natural limestone slab: six real veined oak leaves begin symmetrically arranged in a neat hexagram ring, bright fresh spring green on frame 1. Over 8 seconds sunlight warms then chills while every leaf retains its exact stem position and transforms organically through deep autumn crimson into rime-frosted silver winter texture.",
        [
            cons("c1", "count", {"what": "oak_leaves", "value": 6}, "program"),
            cons("c2", "vlm_checklist", {"items": ["6 leaves remain fixed in exact hexagram layout", "continuous green -> amber/crimson -> frosted evolution", "authentic leaf vein texture"]}, "vlm"),
        ],
        [
            rub("r1", "Are 6 leaves cleanly positioned in a symmetric 6-fold circle on opening frame?", "controllability"),
            rub("r2", "Do leaves transform organically from spring green to crimson to crisp frost crystals?", "realism"),
            rub("r3", "Do leaf outlines and stem positions stay strictly pinned without wandering?", "controllability"),
            rub("r4", "Are limestone texture and frost micro-crystals photorealistic?", "realism"),
            rub("r5", "Lighting transition feels smooth across 8 seconds?", "seam"),
        ],
    ),
    ["count_acc", "keyframe_lock_psnr"], ["videoscore2"],
    ffa("Biological seasonal senescence + frost crystal growth break Pure Code.", "Pure DiT drifts leaf count and shifts pinned hexagram geometry over 8 seconds.", ["H2"]),
    (["H2"], ["C", "D"], "Organic seasonal texture transformation on pinned 6-fold spatial anchors."),
    dur=8, fps=24,
))

V1_EXT.append(task(
    "R3b_13", "R3_hybrid", "R3b_keyframe_interp",
    axes(["keyframe_lock", "geometry_kinematics"], ["fluid_fire_smoke", "photoreal_lighting"], coup="keyframe", dur="8-10s"),
    "Sand-pendulum drawing exact symmetric Lissajous ellipse before erasing via wind gust",
    one(
        "Overhead dark studio box filled with fine pale quartz sand: a brass conical funnel starts aligned at the left corner crosshair, tracing one unbroken symmetric figure-8 Lissajous sand ridge across the frame before a gentle horizontal breeze sweeps fine sand ripples smoothly away back into a flat unmarked slate bed by frame end.",
        [
            cons("c1", "vlm_checklist", {"items": ["symmetric closed figure-8 sand ridge mid-clip", "granular sand grains and raking side-light shadow", "natural wind ripple erasure returning to smooth sand"]}, "vlm"),
        ],
        [
            rub("r1", "Does the sand stream trace an unbroken symmetric figure-8 Lissajous pattern?", "controllability"),
            rub("r2", "Do fine sand grains and raking side shadows look crisp and photorealistic?", "realism"),
            rub("r3", "Does a natural breeze erode ridges into fine ripples cleanly at end?", "realism"),
            rub("r4", "Does the dark frame box border stay stationary?", "preservation"),
            rub("r5", "Funnel motion matches ridge deposit location continuously?", "seam"),
        ],
    ),
    ["shape_symmetry", "keyframe_lock_psnr"], ["videoscore2"],
    ffa("Granular wind ripple erosion after figure-8 sand piling overwhelms Pure Code.", "Pure DiT breaks figure-8 symmetry and leaves garbled blobs.", ["H2"]),
    (["H2"], ["C", "D"], "Harmonic sand pattern locked to flat start/end sand bed."),
    dur=8, fps=24,
))

V1_EXT.append(task(
    "R3b_14", "R3_hybrid", "R3b_keyframe_interp",
    axes(["keyframe_lock", "text_formula", "camera_trajectory"], ["photoreal_lighting", "clean_typography"], coup="keyframe", dur="8-10s"),
    "Macro library globe zooming smoothly from brass engraved 'LAT 31.8 N' to mountain ridge",
    one(
        "Opening keyframe focuses tightly on a polished brass meridian ring engraved sharply with 'LAT 31.8 N // LON 117.2 E' on an antique globe. The camera pulls backward cleanly, passing smoothly out through an open study window into snow-capped alpine peaks, landing centered on an iconic jagged twin-peak mountain silhouette matching the final frame.",
        [
            cons("c1", "text", {"strings": ["LAT 31.8 N", "LON 117.2 E"], "exact": True}, "ocr", {"cer_max": 0.04}),
            cons("c2", "vlm_checklist", {"items": ["sharp engraved coordinates on opening frame", "continuous smooth camera transition out window", "centered twin-peak framing on end frame"]}, "vlm"),
        ],
        [
            rub("r1", "Are 'LAT 31.8 N' and 'LON 117.2 E' sharp on the opening brass globe meridian?", "controllability"),
            rub("r2", "Does camera zoom smoothly backward through the study window seamlessly?", "seam"),
            rub("r3", "Are antique parchment globe, wood window frame, and snowy peaks photorealistic?", "realism"),
            rub("r4", "Does the final shot frame symmetric twin alpine peaks dead-center?", "controllability"),
            rub("r5", "Exposure adapts naturally from warm interior to bright daylight?", "seam"),
        ],
    ),
    ["keyframe_lock_psnr", "ocr_cer"], ["videoscore2"],
    ffa("Indoor study-to-alpine continuous exterior shot breaks Pure Code modeling budget.", "Pure DiT smudges opening brass coordinate text and misses final peak framing.", ["H2", "H4"]),
    (["H2", "H4"], ["C", "D"], "Precision coordinate opening lock to framed landscape endpoint."),
    dur=8, fps=24,
))

V1_EXT.append(task(
    "R3b_15", "R3_hybrid", "R3b_keyframe_interp",
    axes(["keyframe_lock", "geometry_kinematics"], ["material_refraction", "photoreal_lighting"], coup="keyframe", dur="8-10s"),
    "Liquid mercury droplets coalescing across grid lines to form exact circular mirror",
    one(
        "Macro laboratory glass plate etched with faint 1-cm coordinate gridlines: eight small liquid silver mercury beads sit cleanly at eight octagonal perimeter intersections on frame 1. Vibration gently nudges all eight shiny mirror droplets inward to coalesce cleanly into one centered spherical mirror disc at the central origin.",
        [
            cons("c1", "count", {"what": "start_beads", "value": 8}, "program"),
            cons("c2", "vlm_checklist", {"items": ["8 distinct beads at symmetric perimeter intersections on frame 1", "authentic liquid metal specular reflections during coalescence", "single clean centered disc at end"]}, "vlm"),
        ],
        [
            rub("r1", "Are 8 mercury beads visibly aligned symmetrically around the grid center at start?", "controllability"),
            rub("r2", "Do liquid metal surface tension and ceiling reflections look photorealistic during merge?", "realism"),
            rub("r3", "Do they merge cleanly into a single centered shiny sphere without leftover specks?", "controllability"),
            rub("r4", "Do faint glass 1-cm grid lines stay flat and undistorted?", "preservation"),
            rub("r5", "Motion looks naturally cohesive?", "physics"),
        ],
    ),
    ["keyframe_lock_psnr", "count_acc"], ["videoscore2"],
    ffa("8-droplet liquid-metal surface-tension coalescence is extreme CFD for Pure Code.", "Pure DiT miscounts 8 perimeter droplets and fails symmetric centering.", ["H2"]),
    (["H2"], ["C", "D"], "Symmetric perimeter start count -> centered fluid coalescence."),
    dur=8, fps=24,
))

V1_EXT.append(task(
    "R3b_16", "R3_hybrid", "R3b_keyframe_interp",
    axes(["keyframe_lock", "text_formula"], ["photoreal_lighting", "organic_motion", "clean_typography"], coup="keyframe", dur="8-10s"),
    "Time-lapse blooming sakura branches framing crisp centered stone gate 'GATE 08'",
    one(
        "Centered fixed shot looking straight down a quiet Kyoto stone path: the opening frame shows bare dark winter cherry branches framing an empty grey stone lantern plaque reading 'GATE 08'. Spring arrives in organic time-lapse—buds swell into lush falling pink sakura blossoms lit by golden sunlight while the central 'GATE 08' carving remains locked crisp and readable.",
        [
            cons("c1", "text", {"strings": ["GATE 08"], "exact": True}, "ocr", {"cer_max": 0.03}),
            cons("c2", "vlm_checklist", {"items": ["bare winter branches transitioning to dense pink blossoms", "gentle drifting petals mid-to-end", "rock-steady centered stone gate and 'GATE 08'"]}, "vlm"),
        ],
        [
            rub("r1", "Does the tree blossom convincingly from bare dark branches to full sakura petals?", "realism"),
            rub("r2", "Does 'GATE 08' remain crisp, stationary, and readable from start to finish?", "preservation"),
            rub("r3", "Do windblown petals drift naturally across sunlit depth?", "realism"),
            rub("r4", "Do stone lantern and gravel path keep identical framing across seasonal light shift?", "controllability"),
            rub("r5", "Color and bloom transitions feel seamless?", "seam"),
        ],
    ),
    ["keyframe_lock_psnr", "ocr_cer"], ["videoscore2"],
    ffa("Thousands of unfurling sakura petals + organic bark textures break Pure Code.", "Pure DiT mutates centered stone plaque letters and drifts camera during timelapse.", ["H2"]),
    (["H2"], ["C", "D"], "Botanical seasonal bloom anchored to static engraved landmark."),
    dur=8, fps=24,
))

# =========================================================================
# R3c Multi-Turn Local Coupled Edit Additions (+10 -> total 20, ≈ W5)
# =========================================================================
V1_EXT.append(task(
    "R3c_11", "R3_hybrid", "R3c_local_coupled_edit",
    axes(["edit_locality", "geometry_kinematics", "text_formula"], ["fluid_fire_smoke", "photoreal_lighting", "clean_typography"], coup="local_strong", dur="5s", turns=3, asset="mesh_cc0"),
    "Three-turn: brass 3:1 gear rig oil spray near crisp spec plate then RPM update",
    [
        {
            "turn_id": 1,
            "instruction": "Fixed workbench close-up matching the 3:1 spur gear rig: greased copper pinion drives a steel spur gear cleanly inside an open cast-iron housing, with a crisp riveted brass nameplate at lower left reading 'RATIO 3:1 | 120 RPM'.",
            "constraints": [
                cons("c1", "text", {"strings": ["RATIO 3:1", "120 RPM"], "exact": True}, "ocr", {"cer_max": 0.04}),
            ],
            "rubrics": [
                rub("r1", "Is the riveted plate 'RATIO 3:1 | 120 RPM' clear and sharp?", "controllability"),
                rub("r2", "Do pinion and steel spur teeth mesh cleanly in greased studio lighting?", "realism"),
                rub("r3", "Are cast-iron casing textures photorealistic?", "realism"),
                rub("r4", "Is the 3:1 relative rotation speed coherent?", "physics"),
                rub("r5", "Is the workbench camera fixed?", "controllability"),
            ],
        },
        {
            "turn_id": 2,
            "instruction": "Add fine golden-brown lubricating oil mist spraying gently onto the top meshing teeth while keeping the gear teeth alignment, cast-iron housing, and lower-left brass plate 'RATIO 3:1 | 120 RPM' completely identical.",
            "constraints": [
                cons("c2", "text", {"strings": ["RATIO 3:1", "120 RPM"], "exact": True}, "ocr", {"cer_max": 0.04}),
                cons("c3", "preserve_region", {"region": "outside_oil_spray_mask", "psnr_min": 28.0, "ucr_max": 0.08}, "program"),
            ],
            "rubrics": [
                rub("r1", "Does fine golden oil spray coat top gear teeth organically?", "realism"),
                rub("r2", "Does 'RATIO 3:1 | 120 RPM' stay completely sharp and unstained?", "preservation"),
                rub("r3", "Does oil mist glisten plausibly on upper steel gear teeth?", "seam"),
                rub("r4", "Do cast-iron bench corners remain unchanged?", "preservation"),
                rub("r5", "Gear meshing remains intact?", "physics"),
            ],
            "preserve": ["gear meshing", "cast-iron housing", "RATIO 3:1 | 120 RPM nameplate"],
        },
        {
            "turn_id": 3,
            "instruction": "Update only the nameplate text on the lower-left brass plate from '120 RPM' to '240 RPM', preserving the Turn-2 oil mist, gear teeth, and housing identically.",
            "constraints": [
                cons("c4", "text", {"strings": ["RATIO 3:1", "240 RPM"], "exact": True}, "ocr", {"cer_max": 0.04}),
                cons("c5", "preserve_region", {"region": "outside_plate_mask", "psnr_min": 31.0, "ucr_max": 0.04}, "program"),
            ],
            "rubrics": [
                rub("r1", "Does the brass nameplate cleanly read 'RATIO 3:1 | 240 RPM'?", "controllability"),
                rub("r2", "Does Turn-2 oil spray remain intact on upper gears?", "preservation"),
                rub("r3", "Is cast-iron housing pixel-consistent with Turn 1?", "preservation"),
                rub("r4", "Does the new '240 RPM' engraving match the brass patina?", "seam"),
                rub("r5", "Zero plate flicker?", "controllability"),
            ],
            "preserve": ["Turn-2 oil mist", "gear motion", "cast-iron workbench"],
        },
    ],
    ["edit_accuracy", "ocr_cer"], ["videoscore2"],
    ffa("Oil droplet mist + cast-iron grain break lightweight Pure Code.", "Pure DiT blurs small gear nameplate text on spray edit and fails Turn-3 locality.", ["H3", "H5"]),
    (["H3", "H5"], ["D", "C"], "Paired in CP_11 against CAD gear blueprint R1_24."),
    pres=["psnr_outside_mask", "unintended_change_rate", "cumulative_drift"], seam=["lighting_integration"], dur=5, fps=24,
    asset_ids=["A_mesh_gear_3to1"],
))

V1_EXT.append(task(
    "R3c_12", "R3_hybrid", "R3c_local_coupled_edit",
    axes(["edit_locality", "text_formula"], ["fluid_fire_smoke", "photoreal_lighting", "clean_typography"], coup="local_strong", dur="5s", turns=2),
    "Two-turn: add shimmering aurora mist behind locked neon diner sign 'OPEN 24H'",
    [
        {
            "turn_id": 1,
            "instruction": "Static dusk street shot facing a retro wet-brick diner facade featuring a crisp pink-and-cyan neon tube sign reading 'STARLIGHT // OPEN 24H' beneath dark blue twilight clouds.",
            "constraints": [
                cons("c1", "text", {"strings": ["STARLIGHT", "OPEN 24H"], "exact": True}, "ocr", {"cer_max": 0.03}),
            ],
            "rubrics": [
                rub("r1", "Do neon tubes cleanly spell 'STARLIGHT' and 'OPEN 24H'?", "controllability"),
                rub("r2", "Are wet brick textures and neon window glow realistic?", "realism"),
                rub("r3", "Is twilight sky calm and natural?", "realism"),
                rub("r4", "Camera stationary?", "controllability"),
                rub("r5", "Neon sign mounts cleanly on brick wall?", "seam"),
            ],
        },
        {
            "turn_id": 2,
            "instruction": "Paint a vivid swirling emerald-green aurora ribbon across the upper sky behind the diner roof, casting subtle green rim sheen onto top roof bricks while keeping the entire neon sign 'STARLIGHT // OPEN 24H', ground sidewalk, and lower shop windows identical.",
            "constraints": [
                cons("c2", "text", {"strings": ["STARLIGHT", "OPEN 24H"], "exact": True}, "ocr", {"cer_max": 0.04}),
                cons("c3", "preserve_region", {"region": "outside_upper_sky_mask", "psnr_min": 29.0, "ucr_max": 0.07}, "program"),
            ],
            "rubrics": [
                rub("r1", "Does an emerald aurora ripple smoothly across the upper dusk sky?", "realism"),
                rub("r2", "Does 'STARLIGHT' and 'OPEN 24H' stay sharp and unchanged?", "preservation"),
                rub("r3", "Do roof parapet edges pick up faint natural green sky bounce?", "seam"),
                rub("r4", "Are sidewalk and lower brick wall untouched from Turn 1?", "preservation"),
                rub("r5", "Is aurora curtain organic?", "realism"),
            ],
            "preserve": ["STARLIGHT OPEN 24H neon sign", "sidewalk", "lower brick windows"],
        },
    ],
    ["edit_accuracy", "ocr_cer"], ["videoscore2"],
    ffa("Weathered wet brick + swirling aurora curtains challenge Pure Code.", "Pure DiT alters neon lettering and shifts sidewalk bricks during sky swap.", ["H3"]),
    (["H3"], ["D", "C"], "Localized sky phenomenon swap with strict building facade & neon text lock."),
    pres=["psnr_outside_mask", "unintended_change_rate"], seam=["lighting_integration"], dur=5, fps=24,
))

V1_EXT.append(task(
    "R3c_13", "R3_hybrid", "R3c_local_coupled_edit",
    axes(["edit_locality", "text_formula"], ["material_refraction", "photoreal_lighting", "clean_typography"], coup="local_strong", dur="5s", turns=3),
    "Three-turn: museum glass case reflection edit then laser security grid & plaque swap",
    [
        {
            "turn_id": 1,
            "instruction": "Fixed museum gallery shot: an ancient ceramic amphora sits inside a spotless glass display pedestal with a crisp brushed-brass front placard reading 'ITEM #014 // 480 BCE' under soft gallery spotlights.",
            "constraints": [
                cons("c1", "text", {"strings": ["ITEM #014", "480 BCE"], "exact": True}, "ocr", {"cer_max": 0.04}),
            ],
            "rubrics": [
                rub("r1", "Is the brass placard 'ITEM #014 // 480 BCE' sharp and readable?", "controllability"),
                rub("r2", "Are ceramic pottery cracks, glass corners, and marble floor lighting photorealistic?", "realism"),
                rub("r3", "Do glass highlights show realistic reflections?", "realism"),
                rub("r4", "Pedestal geometry stays rigid?", "controllability"),
                rub("r5", "Camera static?", "controllability"),
            ],
        },
        {
            "turn_id": 2,
            "instruction": "Activate four crisscrossing translucent red security laser beams softly glowing inside the upper glass cube around the amphora while keeping the amphora, marble floor, glass pedestal edges, and brass placard 'ITEM #014 // 480 BCE' identical.",
            "constraints": [
                cons("c2", "text", {"strings": ["ITEM #014", "480 BCE"], "exact": True}, "ocr", {"cer_max": 0.04}),
                cons("c3", "count", {"what": "laser_beams", "value": 4}, "program"),
                cons("c4", "preserve_region", {"region": "outside_glass_cube_mask", "psnr_min": 29.0, "ucr_max": 0.07}, "program"),
            ],
            "rubrics": [
                rub("r1", "Do exactly 4 thin straight red laser beams cross inside the glass vitrine?", "controllability"),
                rub("r2", "Do red beams cast faint reflections onto glass walls?", "seam"),
                rub("r3", "Is 'ITEM #014 // 480 BCE' untouched and clear?", "preservation"),
                rub("r4", "Are background gallery walls and marble floor unchanged?", "preservation"),
                rub("r5", "Amphora texture intact?", "preservation"),
            ],
            "preserve": ["ITEM #014 placard", "amphora", "marble floor", "gallery walls"],
        },
        {
            "turn_id": 3,
            "instruction": "Update only the placard text to 'ITEM #014 // ARMED', preserving the 4 Turn-2 red laser beams, glass reflections, and marble floor identically.",
            "constraints": [
                cons("c5", "text", {"strings": ["ITEM #014", "ARMED"], "exact": True}, "ocr", {"cer_max": 0.04}),
                cons("c6", "preserve_region", {"region": "outside_placard_mask", "psnr_min": 31.0, "ucr_max": 0.04}, "program"),
            ],
            "rubrics": [
                rub("r1", "Does the placard cleanly update to 'ITEM #014 // ARMED'?", "controllability"),
                rub("r2", "Do all 4 Turn-2 red lasers remain intact inside glass?", "preservation"),
                rub("r3", "Is gallery floor pixel-consistent with Turn 1?", "preservation"),
                rub("r4", "New lettering blends cleanly onto brushed brass?", "seam"),
                rub("r5", "Zero beam count drift?", "preservation"),
            ],
            "preserve": ["4 red laser beams", "amphora vitrine", "gallery background"],
        },
    ],
    ["edit_accuracy", "ocr_cer", "count_acc"], ["videoscore2"],
    ffa("Ceramic antiquities + museum glass reflections break Pure Code.", "Pure DiT corrupts beam count=4 and plaque characters across turns.", ["H3", "H5"]),
    (["H3", "H5"], ["D", "C"], "Three-turn optical vitrine laser insertion + placard swap."),
    pres=["psnr_outside_mask", "unintended_change_rate", "cumulative_drift"], seam=["refraction_consistency"], dur=5, fps=24,
))

V1_EXT.append(task(
    "R3c_14", "R3_hybrid", "R3c_local_coupled_edit",
    axes(["edit_locality", "text_formula"], ["fluid_fire_smoke", "photoreal_lighting", "clean_typography"], coup="local_strong", dur="5s", turns=2),
    "Two-turn: change molten solder spark shower beside PCB silkscreen 'REV 4.2'",
    [
        {
            "turn_id": 1,
            "instruction": "Fixed overhead macro workbench shot of a dark green circuit board with gold copper pads and crisp white silkscreen printing reading 'REV 4.2 // 5V_BUS', while a hot soldering tip touches one pad releasing pale grey flux smoke.",
            "constraints": [
                cons("c1", "text", {"strings": ["REV 4.2", "5V_BUS"], "exact": True}, "ocr", {"cer_max": 0.04}),
            ],
            "rubrics": [
                rub("r1", "Are white PCB silkscreen labels 'REV 4.2' and '5V_BUS' razor-sharp?", "controllability"),
                rub("r2", "Do pale flux smoke wisps curl naturally upward from the hot pad?", "realism"),
                rub("r3", "Are gold pads and solder mask sheen photorealistic?", "realism"),
                rub("r4", "Soldering iron tip holds steady contact?", "controllability"),
                rub("r5", "Camera locked?", "controllability"),
            ],
        },
        {
            "turn_id": 2,
            "instruction": "Change the pale grey flux smoke plume into bright cyan-blue ionized plasma arcs crackling around the iron tip while illuminating nearby gold pads in cool cyan, keeping PCB copper traces and crisp silkscreen 'REV 4.2 // 5V_BUS' identical.",
            "constraints": [
                cons("c2", "text", {"strings": ["REV 4.2", "5V_BUS"], "exact": True}, "ocr", {"cer_max": 0.04}),
                cons("c3", "preserve_region", {"region": "outside_arc_plume_mask", "psnr_min": 28.0, "ucr_max": 0.08}, "program"),
            ],
            "rubrics": [
                rub("r1", "Do dynamic cyan electrical arcs crackle cleanly at the soldering tip?", "realism"),
                rub("r2", "Do 'REV 4.2' and '5V_BUS' remain razor-sharp and unaltered?", "preservation"),
                rub("r3", "Does cyan arc light reflect convincingly on nearby gold pads?", "seam"),
                rub("r4", "Do distant PCB pads stay unchanged from Turn 1?", "preservation"),
                rub("r5", "Is plasma arc motion organic?", "realism"),
            ],
            "preserve": ["REV 4.2 silkscreen", "5V_BUS label", "PCB traces"],
        },
    ],
    ["edit_accuracy", "ocr_cer"], ["videoscore2"],
    ffa("Electrical plasma light bleed on metallic PCB traces is costly in Pure Code.", "Pure DiT smears white PCB silkscreen lettering near glowing plasma.", ["H3"]),
    (["H3"], ["D", "C"], "Micro-electronics silkscreen lock + plasma glow swap."),
    pres=["psnr_outside_mask", "unintended_change_rate"], seam=["lighting_integration"], dur=5, fps=24,
))

V1_EXT.append(task(
    "R3c_15", "R3_hybrid", "R3c_local_coupled_edit",
    axes(["edit_locality", "text_formula"], ["human_anatomy", "fluid_fire_smoke", "clean_typography"], coup="local_strong", dur="5s", turns=2),
    "Two-turn: change cocktail dry-ice smoke color around crisp etched glass coaster 'BAR 19'",
    [
        {
            "turn_id": 1,
            "instruction": "Fixed moody bar counter shot: a bartender's gloved hand pours clear chilled liquid into a crystal coupe glass overflowing with billowing white dry-ice vapor onto dark slate bearing a crisp white engraved slate label reading 'BAR 19 // 2026'.",
            "constraints": [
                cons("c1", "text", {"strings": ["BAR 19", "2026"], "exact": True}, "ocr", {"cer_max": 0.04}),
            ],
            "rubrics": [
                rub("r1", "Does the slate coaster engraving read 'BAR 19' and '2026' crisply?", "controllability"),
                rub("r2", "Are gloved hand pouring motion, crystal glass highlights, and white dry-ice smoke photorealistic?", "realism"),
                rub("r3", "Does heavy white vapor spill softly over the glass rim?", "realism"),
                rub("r4", "Slate stone grain is steady?", "preservation"),
                rub("r5", "Camera stationary?", "controllability"),
            ],
        },
        {
            "turn_id": 2,
            "instruction": "Shift only the overflowing dry-ice vapor color to glowing deep violet mist while keeping the bartender's hand motion, crystal glass reflections, bar counter, and crisp engraved label 'BAR 19 // 2026' completely untouched.",
            "constraints": [
                cons("c2", "text", {"strings": ["BAR 19", "2026"], "exact": True}, "ocr", {"cer_max": 0.04}),
                cons("c3", "preserve_region", {"region": "outside_vapor_mask", "psnr_min": 28.0, "ucr_max": 0.08}, "program"),
            ],
            "rubrics": [
                rub("r1", "Does the spilling dry-ice vapor glow rich deep violet cleanly?", "controllability"),
                rub("r2", "Does 'BAR 19' / '2026' remain crisp white and legible?", "preservation"),
                rub("r3", "Do bartender hand and crystal glass silhouette stay unchanged from Turn 1?", "preservation"),
                rub("r4", "Does violet glow harmonize naturally onto adjacent dark slate?", "seam"),
                rub("r5", "Background bar bottles unshifted?", "preservation"),
            ],
            "preserve": ["bartender hand", "BAR 19 engraving", "bar counter background"],
        },
    ],
    ["edit_accuracy", "ocr_cer"], ["videoscore2"],
    ffa("Hand + crystal refraction + overflowing dry-ice fog break Pure Code.", "Pure DiT stains nearby engraved lettering violet and shifts human hand.", ["H3"]),
    (["H3"], ["D", "C"], "Human hand + vapor dye locality + slate inscription lock."),
    pres=["psnr_outside_mask", "unintended_change_rate"], seam=["lighting_integration"], dur=5, fps=24,
))

V1_EXT.append(task(
    "R3c_16", "R3_hybrid", "R3c_local_coupled_edit",
    axes(["edit_locality", "text_formula", "geometry_kinematics"], ["photoreal_lighting", "clean_typography"], coup="local_strong", dur="5s", turns=3, asset="ref_image"),
    "Three-turn: pressure dial steam addition, then needle rotation, then kPa update",
    [
        {
            "turn_id": 1,
            "instruction": "Fixed front close-up of the CNC graduated pressure dial inside a matte industrial cabinet, red needle steady on '180' with crisp LCD readout '24.50 kPa' and clean chrome pipe fittings on the right.",
            "constraints": [
                cons("c1", "text", {"strings": ["24.50 kPa"], "exact": True}, "ocr", {"cer_max": 0.03}),
            ],
            "rubrics": [
                rub("r1", "Does the red needle point cleanly toward tick 180?", "controllability"),
                rub("r2", "Is the digital readout '24.50 kPa' razor-sharp?", "controllability"),
                rub("r3", "Are brushed metal ring and cabinet fittings realistic?", "realism"),
                rub("r4", "Graduated dial numerals 30, 90, 150, 210, 270 crisp?", "controllability"),
                rub("r5", "Camera static?", "controllability"),
            ],
        },
        {
            "turn_id": 2,
            "instruction": "Add white pressurized steam jetting diagonally from the right chrome pipe valve without touching the dial glass, red needle at '180', dial ticks, or green readout '24.50 kPa'.",
            "constraints": [
                cons("c2", "text", {"strings": ["24.50 kPa"], "exact": True}, "ocr", {"cer_max": 0.03}),
                cons("c3", "preserve_region", {"region": "outside_right_pipe_steam_mask", "psnr_min": 29.0, "ucr_max": 0.07}, "program"),
            ],
            "rubrics": [
                rub("r1", "Does pressurized white steam billow convincingly from the right pipe valve?", "realism"),
                rub("r2", "Is the entire dial face (needle + '24.50 kPa' + numerals) identical to Turn 1?", "preservation"),
                rub("r3", "Does stray steam cast subtle soft haze over outer bezel edge without smudging text?", "seam"),
                rub("r4", "Left cabinet side completely untouched?", "preservation"),
                rub("r5", "Steam velocity looks pressurized?", "physics"),
            ],
            "preserve": ["dial glass", "red needle 180", "24.50 kPa display"],
        },
        {
            "turn_id": 3,
            "instruction": "Rotate the red needle clockwise to '240' and update only the green window to '48.00 kPa', while keeping the active Turn-2 steam jet, dial numerals, and metal cabinet identical.",
            "constraints": [
                cons("c4", "text", {"strings": ["48.00 kPa"], "exact": True}, "ocr", {"cer_max": 0.03}),
                cons("c5", "preserve_region", {"region": "outside_dial_interior_mask", "psnr_min": 30.0, "ucr_max": 0.05}, "program"),
            ],
            "rubrics": [
                rub("r1", "Does the red needle move to the 240 tick and readout update to '48.00 kPa'?", "controllability"),
                rub("r2", "Does Turn-2 right steam jet keep billowing cleanly?", "preservation"),
                rub("r3", "Do dial tick numerals remain unwarped from Turn 1?", "preservation"),
                rub("r4", "Does cabinet outside bezel show zero cumulative drift from Turn 1?", "preservation"),
                rub("r5", "Window update matches LCD phosphor style?", "seam"),
            ],
            "preserve": ["Turn-2 steam jet", "dial tick numerals", "industrial cabinet"],
        },
    ],
    ["edit_accuracy", "ocr_cer"], ["videoscore2"],
    ffa("Turbulent pressurized pipe steam + metal wear break Pure Code.", "Pure DiT smears graduated dial ticks across 3 turns of mixed steam + pointer edits.", ["H3", "H5"]),
    (["H3", "H5"], ["D", "C"], "Three-turn mixed fluid insertion + programmatic needle/LCD update."),
    pres=["psnr_outside_mask", "unintended_change_rate", "cumulative_drift"], seam=["lighting_integration"], dur=5, fps=24,
    asset_ids=["A_img_graduated_dial"],
))

V1_EXT.append(task(
    "R3c_17", "R3_hybrid", "R3c_local_coupled_edit",
    axes(["edit_locality", "text_formula"], ["photoreal_lighting", "organic_motion", "clean_typography"], coup="local_strong", dur="5s", turns=2),
    "Two-turn: snowfall insertion outside cabin window while crisp thermometer stays locked",
    [
        {
            "turn_id": 1,
            "instruction": "Fixed cozy wooden window view at blue twilight: pine trees stand motionless outside clear glass while a crisp brass indoor thermometer mounted on the right wooden frame displays 'INDOOR 21.5 C'.",
            "constraints": [
                cons("c1", "text", {"strings": ["INDOOR 21.5 C"], "exact": True}, "ocr", {"cer_max": 0.03}),
            ],
            "rubrics": [
                rub("r1", "Is 'INDOOR 21.5 C' on the brass frame instrument sharp and clear?", "controllability"),
                rub("r2", "Are pine branches, glass bevels, and oak wood grain photorealistic?", "realism"),
                rub("r3", "Does indoor warm light contrast naturally with blue window exterior?", "realism"),
                rub("r4", "Window muntins straight?", "controllability"),
                rub("r5", "Camera static?", "controllability"),
            ],
        },
        {
            "turn_id": 2,
            "instruction": "Add gentle swirling snowflakes falling outside the window panes behind the glass while dusting pine boughs, keeping the indoor wooden sash, warm interior glow, and crisp thermometer reading 'INDOOR 21.5 C' completely untouched.",
            "constraints": [
                cons("c2", "text", {"strings": ["INDOOR 21.5 C"], "exact": True}, "ocr", {"cer_max": 0.03}),
                cons("c3", "preserve_region", {"region": "outside_window_panes_mask", "psnr_min": 30.0, "ucr_max": 0.05}, "program"),
            ],
            "rubrics": [
                rub("r1", "Do snowflakes fall strictly BEHIND the window glass rather than inside the room?", "seam"),
                rub("r2", "Does 'INDOOR 21.5 C' remain untouched and sharp?", "preservation"),
                rub("r3", "Do indoor wooden frame textures match Turn 1 pixel-faithfully?", "preservation"),
                rub("r4", "Are swirling snowflake motion trails natural?", "realism"),
                rub("r5", "Glass reflection depth looks convincing?", "seam"),
            ],
            "preserve": ["wooden window frame", "INDOOR 21.5 C thermometer", "warm interior lighting"],
        },
    ],
    ["edit_accuracy", "ocr_cer"], ["videoscore2"],
    ffa("Layered snowfall occlusion behind reflective wooden window glass challenges Pure Code.", "Pure DiT leaks snow inside room and drifts the indoor brass thermometer.", ["H3"]),
    (["H3"], ["D", "C"], "Depth-ordered exterior snowfall occlusion + indoor UI preservation."),
    pres=["psnr_outside_mask", "unintended_change_rate"], seam=["lighting_integration"], dur=5, fps=24,
))

V1_EXT.append(task(
    "R3c_18", "R3_hybrid", "R3c_local_coupled_edit",
    axes(["edit_locality", "text_formula"], ["fluid_fire_smoke", "material_refraction", "clean_typography"], coup="local_strong", dur="5s", turns=3),
    "Three-turn: coffee grinder frost-to-roast bean swap near crisp scale '18.0 g'",
    [
        {
            "turn_id": 1,
            "instruction": "Fixed morning espresso bar shot: unroasted pale green coffee beans sit inside a clear glass hopper atop a black precision scale whose white LED base displays crisp '18.0 g' beside a clean ceramic cup.",
            "constraints": [
                cons("c1", "text", {"strings": ["18.0 g"], "exact": True}, "ocr", {"cer_max": 0.03}),
            ],
            "rubrics": [
                rub("r1", "Does the scale LED base read '18.0 g' cleanly?", "controllability"),
                rub("r2", "Are pale green coffee beans refracted naturally through clear glass?", "realism"),
                rub("r3", "Are ceramic cup, brushed metal base, and morning shadows photorealistic?", "realism"),
                rub("r4", "Glass hopper silhouette steady?", "controllability"),
                rub("r5", "Camera static?", "controllability"),
            ],
        },
        {
            "turn_id": 2,
            "instruction": "Roast only the beans inside the glass hopper into rich glossy dark-mahogany espresso beans with faint wisps of warm aromatic roast smoke inside the glass, keeping the ceramic cup, matte scale body, and '18.0 g' LED readout identical.",
            "constraints": [
                cons("c2", "text", {"strings": ["18.0 g"], "exact": True}, "ocr", {"cer_max": 0.03}),
                cons("c3", "preserve_region", {"region": "outside_hopper_beans_mask", "psnr_min": 29.0, "ucr_max": 0.06}, "program"),
            ],
            "rubrics": [
                rub("r1", "Do the beans inside glass transform to oily dark-roasted mahogany with subtle warm smoke?", "realism"),
                rub("r2", "Does '18.0 g' LED readout stay crisp and unchanged?", "preservation"),
                rub("r3", "Do dark bean speculars refract properly through the existing glass hopper?", "seam"),
                rub("r4", "Are ceramic cup and countertop untouched from Turn 1?", "preservation"),
                rub("r5", "Smoke stays localized to hopper top?", "controllability"),
            ],
            "preserve": ["18.0 g LED scale", "ceramic cup", "marble countertop"],
        },
        {
            "turn_id": 3,
            "instruction": "Update only the scale LED display from '18.0 g' to '20.5 g', preserving the Turn-2 dark-roasted beans, glass hopper, smoke wisps, and cup identically.",
            "constraints": [
                cons("c4", "text", {"strings": ["20.5 g"], "exact": True}, "ocr", {"cer_max": 0.03}),
                cons("c5", "preserve_region", {"region": "outside_led_mask", "psnr_min": 32.0, "ucr_max": 0.04}, "program"),
            ],
            "rubrics": [
                rub("r1", "Does the scale LED cleanly read '20.5 g'?", "controllability"),
                rub("r2", "Do dark mahogany roasted beans remain identical to Turn 2?", "preservation"),
                rub("r3", "Are counter marble veins pixel-identical to Turn 1?", "preservation"),
                rub("r4", "Does LED illumination match Turn-1 brightness and anti-aliasing?", "seam"),
                rub("r5", "Zero hopper drift?", "preservation"),
            ],
            "preserve": ["Turn-2 dark beans", "glass hopper", "ceramic cup"],
        },
    ],
    ["edit_accuracy", "ocr_cer"], ["videoscore2"],
    ffa("Glass-refracted bean oil speculars + aromatic wisps challenge Pure Code.", "Pure DiT morphs ceramic cup and blurs digital gram digits across turns.", ["H3", "H5"]),
    (["H3", "H5"], ["D", "C"], "Three-turn glass-contained material roast + zero-drift LED edit."),
    pres=["psnr_outside_mask", "unintended_change_rate", "cumulative_drift"], seam=["refraction_consistency"], dur=5, fps=24,
))

V1_EXT.append(task(
    "R3c_19", "R3_hybrid", "R3c_local_coupled_edit",
    axes(["edit_locality", "text_formula"], ["photoreal_lighting", "fluid_fire_smoke", "clean_typography"], coup="local_strong", dur="5s", turns=2),
    "Two-turn: change submarine porthole abyssal exterior around crisp depth badge '400 M'",
    [
        {
            "turn_id": 1,
            "instruction": "Fixed interior shot inside a riveted brass submarine cabin looking through a round thick glass porthole into calm turquoise shallow reef water, with a crisp stenciled bulkhead plate above the porthole reading 'HULL A-4 // DEPTH 400 M'.",
            "constraints": [
                cons("c1", "text", {"strings": ["HULL A-4", "DEPTH 400 M"], "exact": True}, "ocr", {"cer_max": 0.04}),
            ],
            "rubrics": [
                rub("r1", "Is the riveted bulkhead stencil 'HULL A-4' and 'DEPTH 400 M' razor-sharp?", "controllability"),
                rub("r2", "Are turquoise underwater light beams through porthole glass realistic?", "realism"),
                rub("r3", "Are painted steel rivets and brass porthole bolts photorealistic?", "realism"),
                rub("r4", "Porthole ring completely circular?", "controllability"),
                rub("r5", "Camera stationary?", "controllability"),
            ],
        },
        {
            "turn_id": 2,
            "instruction": "Transform only the exterior ocean visible through the round glass porthole into pitch-black abyssal water lit by drifting bioluminescent blue plankton motes while updating cabin bounce subtly around the brass rim, keeping the interior steel bulkhead and 'HULL A-4 // DEPTH 400 M' completely identical.",
            "constraints": [
                cons("c2", "text", {"strings": ["HULL A-4", "DEPTH 400 M"], "exact": True}, "ocr", {"cer_max": 0.04}),
                cons("c3", "preserve_region", {"region": "outside_porthole_glass_mask", "psnr_min": 29.0, "ucr_max": 0.07}, "program"),
            ],
            "rubrics": [
                rub("r1", "Does the circular glass window reveal dark deep sea with drifting blue plankton?", "realism"),
                rub("r2", "Are 'HULL A-4' and 'DEPTH 400 M' crisp and unchanged?", "preservation"),
                rub("r3", "Does beveled brass porthole edge naturally pick up faint cool blue rim glow?", "seam"),
                rub("r4", "Do steel wall rivets match Turn 1 pixel-faithfully?", "preservation"),
                rub("r5", "Zero interior color shift?", "preservation"),
            ],
            "preserve": ["steel bulkhead", "HULL A-4 stencil", "DEPTH 400 M text"],
        },
    ],
    ["edit_accuracy", "ocr_cer"], ["videoscore2"],
    ffa("Weathered submarine metal interior + underwater porthole optics strain Pure Code.", "Pure DiT alters bulkhead rivets and garbles stenciled depth characters.", ["H3"]),
    (["H3"], ["D", "C"], "Circular porthole environment swap + riveted cabin lock."),
    pres=["psnr_outside_mask", "unintended_change_rate"], seam=["lighting_integration"], dur=5, fps=24,
))

V1_EXT.append(task(
    "R3c_20", "R3_hybrid", "R3c_local_coupled_edit",
    axes(["edit_locality", "text_formula", "count_order"], ["human_anatomy", "photoreal_lighting", "clean_typography"], coup="local_strong", dur="5s", turns=3),
    "Three-turn: surgeon monitor vitals edit while hands suture delicately under OR lamp",
    [
        {
            "turn_id": 1,
            "instruction": "Fixed medium operating-room view: a gloved surgeon's steady hands tie a fine blue suture on a silicone surgical training pad beneath cool shadowless OR illumination while a crisp corner vitals screen reads 'HR 72 BPM | SPO2 99%'.",
            "constraints": [
                cons("c1", "text", {"strings": ["HR 72 BPM", "SPO2 99%"], "exact": True}, "ocr", {"cer_max": 0.04}),
            ],
            "rubrics": [
                rub("r1", "Does the corner medical monitor clearly read 'HR 72 BPM' and 'SPO2 99%'?", "controllability"),
                rub("r2", "Are surgical latex gloves, forceps grip, and clean suture motion anatomically realistic?", "realism"),
                rub("r3", "Is bright clinical OR lighting steady without harsh flicker?", "realism"),
                rub("r4", "Monitor housing steady?", "preservation"),
                rub("r5", "Camera static?", "controllability"),
            ],
        },
        {
            "turn_id": 2,
            "instruction": "Change the overhead lamp color temperature on the silicone training pad and gloved fingertips to slightly warmer golden halogen spot while keeping the hand suture trajectory, monitor housing, and crisp vitals 'HR 72 BPM | SPO2 99%' completely identical.",
            "constraints": [
                cons("c2", "text", {"strings": ["HR 72 BPM", "SPO2 99%"], "exact": True}, "ocr", {"cer_max": 0.04}),
                cons("c3", "preserve_region", {"region": "outside_or_spot_mask", "psnr_min": 28.0, "ucr_max": 0.08}, "program"),
            ],
            "rubrics": [
                rub("r1", "Does overhead lighting on surgical gloves and silicone pad turn visibly warmer gold?", "controllability"),
                rub("r2", "Do hand anatomy and suture tying motion stay coherent without finger artifacts?", "preservation"),
                rub("r3", "Does the corner monitor 'HR 72 BPM | SPO2 99%' stay crystal sharp?", "preservation"),
                rub("r4", "Are warm specular highlights on blue latex natural?", "seam"),
                rub("r5", "Background OR wall unchanged?", "preservation"),
            ],
            "preserve": ["HR 72 BPM monitor", "SPO2 99%", "suture trajectory"],
        },
        {
            "turn_id": 3,
            "instruction": "Update only the corner monitor vitals text to 'HR 68 BPM | SPO2 100%', preserving the Turn-2 warm surgical lighting, gloved hands, and silicone pad identically.",
            "constraints": [
                cons("c4", "text", {"strings": ["HR 68 BPM", "SPO2 100%"], "exact": True}, "ocr", {"cer_max": 0.04}),
                cons("c5", "preserve_region", {"region": "outside_monitor_screen_mask", "psnr_min": 31.0, "ucr_max": 0.04}, "program"),
            ],
            "rubrics": [
                rub("r1", "Does the monitor cleanly display 'HR 68 BPM' and 'SPO2 100%'?", "controllability"),
                rub("r2", "Do gloved hands and Turn-2 warm lighting stay completely preserved?", "preservation"),
                rub("r3", "Is background wall pixel-consistent with Turn 1?", "preservation"),
                rub("r4", "New LCD font blends seamlessly with monitor glare?", "seam"),
                rub("r5", "Zero digit shimmer?", "controllability"),
            ],
            "preserve": ["Turn-2 warm lighting", "gloved surgeon hands", "OR cabinet"],
        },
    ],
    ["edit_accuracy", "ocr_cer"], ["videoscore2", "vbench2_human_fidelity"],
    ffa("Gloved fine surgical hand dexterity breaks Pure Code.", "Pure DiT hallucinates extra fingers under lighting edit and smears monitor vitals.", ["H3", "H5"]),
    (["H3", "H5"], ["D", "C"], "Three-turn gloved human dexterity + localized relighting + zero-DiT monitor update."),
    pres=["psnr_outside_mask", "unintended_change_rate", "cumulative_drift"], seam=["lighting_integration"], dur=5, fps=24,
))

# =========================================================================
# R3d Global 3D Physics Additions (+9 -> total 18, ≈ W6)
# =========================================================================
V1_EXT.append(task(
    "R3d_10", "R3_hybrid", "R3d_global_3d_physics",
    axes(["numeric_physics", "geometry_kinematics"], ["photoreal_lighting", "material_refraction"], coup="global_strong", dur="5s", asset="mesh_cc0"),
    "Steep 35-deg wet granite incline descent (a = 5.627 m/s^2) with spray reflections",
    one(
        "Fixed perpendicular side view of a sunlit wet grey granite slab inclined steeply at 35 degrees (3.0 m length, frictionless water film): a glossy bright red block releases from rest at the top and slides rapidly down at constant acceleration 5.627 m/s^2, casting crisp moving reflections across the wet rock.",
        [
            cons("c1", "physics_quantity", {"quantity": "acceleration_m_s2", "value_m_s2": round(_INC_R3D10["a"], 4), "color": "red"}, "tracker", {"rel": 0.16}),
            cons("c2", "vlm_checklist", {"items": ["clear 35-degree slope steepness", "block visibly speeds up from rest", "moving specular reflection on wet granite"]}, "vlm"),
        ],
        [
            rub("r1", "Does the red block start from rest and accelerate steeply down the 35-deg granite plane?", "physics"),
            rub("r2", "Does its wet surface reflection follow tightly beneath the block face?", "seam"),
            rub("r3", "Are damp granite stone grain and water sheen photorealistic?", "realism"),
            rub("r4", "Does the ramp remain stationary and unwarped?", "controllability"),
            rub("r5", "Camera strictly side-on?", "controllability"),
        ],
    ),
    ["accel_rel_error"], ["videoscore2"],
    ffa("Wet granite specular reflections challenge Pure Code.", "Pure DiT slides blocks at uniform linear speed rather than 5.627 m/s^2 gravity.", ["H5"]),
    (["H5"], ["D"], "High-angle wet incline acceleration verification."),
    phys={"model": "incline", "params": {"theta_deg": 35, "mu": 0.0, "g": 9.81, "length_m": 3.0}},
    physm=["phygeneval", "videophy2_joint"], dur=3, fps=24, asset_ids=["A_mesh_incline_30deg"],
))

V1_EXT.append(task(
    "R3d_11", "R3_hybrid", "R3d_global_3d_physics",
    axes(["numeric_physics", "geometry_kinematics"], ["photoreal_lighting"], coup="global_strong", dur="5s", asset="ref_image"),
    "Sunlit botanical court high-arc 60-deg projectile (v0=8.0 m/s, apex=2.446 m, range=5.650 m)",
    one(
        "Fixed side view aligned with the courtyard 1.00-meter wooden calibration pole: a bright red ball is launched upward from ground level at a steep 60 degrees and 8.0 m/s, soaring clearly above twice the 1m pole height to a symmetric apex of 2.446 m before descending cleanly to range 5.650 m with a tracking ground shadow.",
        [
            cons("c1", "trajectory", {"model": "projectile", "v0": 8.0, "angle_deg": 60, "color": "red"}, "tracker", {"rmse_norm": 0.09}),
            cons("c2", "physics_quantity", {"quantity": "apex_height_m", "value": round(_PROJ_R3D11["apex"], 3)}, "tracker", {"rel": 0.20}),
            cons("c3", "physics_quantity", {"quantity": "range_m", "value": round(_PROJ_R3D11["range"], 3)}, "tracker", {"rel": 0.20}),
        ],
        [
            rub("r1", "Does the red ball launch at a steep ~60-deg angle rising well above twice the 1m pole?", "physics"),
            rub("r2", "Does it trace a clean symmetric parabola peaking near ~2.45 m and landing near ~5.65 m?", "physics"),
            rub("r3", "Does a ground shadow track smoothly across pavement beneath the ball?", "seam"),
            rub("r4", "Are calibration pole and courtyard textures realistic?", "realism"),
            rub("r5", "Camera strictly fixed?", "controllability"),
        ],
    ),
    ["trajectory_rmse", "apex_rel_err", "range_rel_err"], ["videoscore2"],
    ffa("Photoreal outdoor courtyard + shadow softness break Pure Code.", "Pure DiT floats high-arc projectiles past the frame edge or violates gravity symmetry.", ["H5"]),
    (["H5"], ["D"], "Steep 60-deg ballistic test against calibrated pole."),
    phys={"model": "projectile", "params": {"v0": 8.0, "angle_deg": 60, "g": 9.81, "h0": 0.0}},
    physm=["phygeneval"], dur=3, fps=24, asset_ids=["A_img_courtyard_scale"],
))

V1_EXT.append(task(
    "R3d_12", "R3_hybrid", "R3d_global_3d_physics",
    axes(["numeric_physics", "geometry_kinematics"], ["photoreal_lighting", "material_refraction"], coup="global_strong", dur="8-10s", asset="mesh_cc0"),
    "Short 0.64-meter brass pendulum oscillating at faster RK4 period T = 1.609 s",
    one(
        "Fixed front studio view of a polished 0.64-meter laboratory pendulum swinging cleanly from 12 degrees in front of warm brick masonry. Its dark matte iron bob completes 4 full crisp oscillations over 7 seconds (exact period 1.609 s), casting soft natural shadow cycles across the brick mortar.",
        [
            cons("c1", "physics_quantity", {"quantity": "period_s", "value": round(_PEND_R3D12["period"], 3), "color": "dark_on_light"}, "tracker", {"rel": 0.14}),
            cons("c2", "vlm_checklist", {"items": ["taut straight suspension rod", "faster ~1.6s period than 1m pendulum", "soft shadow tracking bob on brick"]}, "vlm"),
        ],
        [
            rub("r1", "Does the 0.64m pendulum swing rhythmically through ~4 full cycles at T ~ 1.61 s?", "physics"),
            rub("r2", "Does suspension rod stay completely straight and pivot fixed?", "physics"),
            rub("r3", "Does soft lighting shadow shift across textured brick wall synchronously?", "seam"),
            rub("r4", "Are iron bob matte texture and brick mortar photorealistic?", "realism"),
            rub("r5", "Camera stationary?", "controllability"),
        ],
    ),
    ["period_rel_error"], ["videoscore2"],
    ffa("Weathered brick mortar + realistic studio shadows break Pure Code.", "Pure DiT picks arbitrary slow drift independent of L=0.64m -> T=1.609s.", ["H5"]),
    (["H5"], ["D"], "Paired in CP_13 against 1.00m pendulum R3c_05 to test length-period scaling (T ~ sqrt(L))."),
    phys={"model": "pendulum", "params": {"length_m": 0.64, "theta0_deg": 12, "g": 9.81}},
    physm=["phygeneval"], dur=7, fps=24, asset_ids=["A_mesh_pendulum_rig"],
))

V1_EXT.append(task(
    "R3d_13", "R3_hybrid", "R3d_global_3d_physics",
    axes(["numeric_physics", "geometry_kinematics"], ["photoreal_lighting", "material_refraction"], coup="global_strong", dur="5s", asset="ref_image"),
    "High-elasticity green silicone sphere bouncing on sunlit travertine (e=0.80, ratio=0.64)",
    one(
        "Fixed side view aligned with the courtyard metric calibration scale: a bright green silicone sphere drops from rest at 2.00 m onto clean travertine stone and rebounds vigorously at restitution coefficient e = 0.80 (rebound height ratio 0.6400 per bounce), compressing imperceptibly at contact and casting a sharp dynamic sun shadow.",
        [
            cons("c1", "physics_quantity", {"quantity": "rebound_height_ratio", "value": round(_BNCE_R3D13["rebound_ratio"], 4), "color": "green"}, "tracker", {"rel": 0.15}),
            cons("c2", "vlm_checklist", {"items": ["clean gravity acceleration", "noticeably livelier bounce (~64% peak retention) than dull rubber", "tight sun shadow contact on impact"]}, "vlm"),
        ],
        [
            rub("r1", "Does the green silicone sphere bounce crisply 4+ times with ~64% peak retention?", "physics"),
            rub("r2", "Does ground shadow converge cleanly beneath sphere at each travertine bounce?", "seam"),
            rub("r3", "Are travertine stone pores and sphere sheen photorealistic?", "realism"),
            rub("r4", "Is the 1m calibration pole unwarped?", "controllability"),
            rub("r5", "Camera strictly side-on?", "controllability"),
        ],
    ),
    ["rebound_ratio_rel_err"], ["videoscore2"],
    ffa("Natural sun travertine lighting + shadow softness challenge Pure Code.", "Pure DiT violates restitution conservation (gains energy or hovers).", ["H5"]),
    (["H5"], ["D"], "Paired in CP_14 against e=0.75 (0.5625) R3d_05 to test restitution coefficient sensitivity."),
    phys={"model": "bounce", "params": {"h0_m": 2.0, "e": 0.80, "g": 9.81}},
    physm=["phygeneval", "videophy2_joint"], dur=6, fps=24, asset_ids=["A_img_courtyard_scale"],
))

V1_EXT.append(task(
    "R3d_14", "R3_hybrid", "R3d_global_3d_physics",
    axes(["numeric_physics", "geometry_kinematics"], ["photoreal_lighting", "material_refraction"], coup="global_strong", dur="5s"),
    "Light-into-heavy 1:3 elastic billiard rebound (v1'=-1.6 m/s, v2'=+1.6 m/s)",
    one(
        "Fixed side view of a green wool billiard rail bathed in overhead warm pendant light: a lighter bright red cue ball (0.10 kg) traveling right at 3.2 m/s strikes a stationary 3x heavier blue ball (0.30 kg) head-on. Because the target is heavier, the red ball rebounds backward left at 1.60 m/s while the blue ball moves right at 1.60 m/s.",
        [
            cons("c1", "trajectory", {"model": "elastic_collision_1d", "colors": ["red", "blue"]}, "tracker", {"rmse_norm": 0.12}),
            cons("c2", "physics_quantity", {"quantity": "post_collision_v", "v1_after": round(_COLL_R3D14["v1_after"], 3), "v2_after": round(_COLL_R3D14["v2_after"], 3)}, "tracker", {"rel": 0.25}),
        ],
        [
            rub("r1", "Does the lighter red ball noticeably rebound BACKWARD (leftward) after striking the heavier blue ball?", "physics"),
            rub("r2", "Does the heavier blue ball move rightward smoothly at moderate speed (~1.6 m/s)?", "physics"),
            rub("r3", "Do balls maintain spherical shape and crisp collision contact without overlapping?", "physics"),
            rub("r4", "Are green felt nap and glossy billiard reflections photorealistic?", "realism"),
            rub("r5", "Camera static side-on?", "controllability"),
        ],
    ),
    ["momentum_error", "trajectory_rmse"], ["videoscore2"],
    ffa("Billiard felt nap + studio lighting challenge Pure Code.", "Pure DiT fails backward rebound of light striker vs 3x heavier target.", ["H5"]),
    (["H5"], ["D"], "Paired in CP_15 against equal-mass stop (R3d_03) & 2:1 push-through (R3d_09)."),
    phys={"model": "elastic_collision_1d", "params": {"m1": 0.10, "m2": 0.30, "v1": 3.2, "v2": 0.0, "x1": 0.20, "x2": 1.20, "radius": 0.03}},
    physm=["phygeneval", "videophy2_joint"], dur=3, fps=24,
))

V1_EXT.append(task(
    "R3d_15", "R3_hybrid", "R3d_global_3d_physics",
    axes(["numeric_physics", "geometry_kinematics"], ["photoreal_lighting", "material_refraction"], coup="global_strong", dur="5s", asset="mesh_cc0"),
    "Gentle 25-deg slate incline with mu=0.10 friction (a = 3.257 m/s^2)",
    one(
        "Fixed perpendicular side view inside a sunlit architecture model shop: a 2.4-meter dark slate board sits inclined gently at 25 degrees (kinetic friction mu = 0.10). A bright red lacquered wooden prism block releases from rest at top and accelerates gradually down the slope at 3.257 m/s^2 with tight slate contact shadows.",
        [
            cons("c1", "physics_quantity", {"quantity": "acceleration_m_s2", "value_m_s2": round(_INC_R3D15["a"], 4), "color": "red"}, "tracker", {"rel": 0.16}),
            cons("c2", "vlm_checklist", {"items": ["gentle ~25-degree slope", "clear gradual acceleration from zero start", "flush contact shadow on slate"]}, "vlm"),
        ],
        [
            rub("r1", "Does the red block start from rest and accelerate gently down the 25-deg slate slope?", "physics"),
            rub("r2", "Does block base stay flush with slate slope without floating or sinking?", "seam"),
            rub("r3", "Are slate stone texture and workshop soft sunlight realistic?", "realism"),
            rub("r4", "Slope board remains completely rigid?", "controllability"),
            rub("r5", "Camera strictly side-on?", "controllability"),
        ],
    ),
    ["accel_rel_error"], ["videoscore2"],
    ffa("Slate pore shading + studio reflections break Pure Code aesthetics.", "Pure DiT defaults to uniform speed instead of calibrated 3.257 m/s^2 friction descent.", ["H5"]),
    (["H5"], ["D"], "Low-slope kinetic friction verification."),
    phys={"model": "incline", "params": {"theta_deg": 25, "mu": 0.10, "g": 9.81, "length_m": 2.4}},
    physm=["phygeneval"], dur=3, fps=24, asset_ids=["A_mesh_incline_30deg"],
))

V1_EXT.append(task(
    "R3d_16", "R3_hybrid", "R3d_global_3d_physics",
    axes(["camera_trajectory", "geometry_kinematics"], ["photoreal_lighting", "material_refraction"], coup="global_strong", dur="12-15s"),
    "360-deg orbital shot around floating glass terrarium verifying front-to-back object occlusion",
    one(
        "12-second smooth continuous 360-degree camera orbit inside a sunlit loft around a crystal hexagonal glass terrarium holding three distinct objects inside: a miniature red clay fox facing forward on the left, a glowing amber crystal spire at center, and a tiny blue porcelain vase on the right. As the camera circles behind the glass at 4-8s, relative left-right order cleanly reverses with accurate glass refraction and persistent object shapes.",
        [
            cons("c1", "count", {"what": "terrarium_objects", "value": 3}, "program"),
            cons("c2", "vlm_checklist", {"items": ["continuous smooth 360-deg camera circle", "exact 3 objects visible in swapped left-right order from back view", "realistic glass bevel reflections throughout orbit"]}, "vlm"),
        ],
        [
            rub("r1", "Does the camera complete a smooth unbroken 360-degree orbit around the terrarium?", "controllability"),
            rub("r2", "When viewed from behind (4-8s), do left/right objects reverse properly with true rear occlusion?", "physics"),
            rub("r3", "Do all 3 objects (fox, crystal, blue vase) persist without morphing or vanishing?", "preservation"),
            rub("r4", "Are beveled glass reflections, moss, and loft sunlight photorealistic?", "realism"),
            rub("r5", "Does final frame return smoothly to starting view?", "controllability"),
        ],
    ),
    ["camera_rot_err", "scene_consistency"], ["videoscore2"],
    ffa("360-deg backlit glass terrarium + loft depth bokeh strain Pure Code.", "Pure DiT hallucinates front-facing copies on the rear side and loses left-right 3D parity.", ["H5", "H4"]),
    (["H5", "H4"], ["D", "C"], "3D orbital occlusion & refractive parity test."),
    dur=12, fps=24,
))

V1_EXT.append(task(
    "R3d_17", "R3_hybrid", "R3d_global_3d_physics",
    axes(["numeric_physics", "geometry_kinematics"], ["photoreal_lighting", "fluid_fire_smoke"], coup="global_strong", dur="8-10s"),
    "Domino chain wave reaction curving smoothly around sunlit stone table into candle extinguish",
    one(
        "High-angle tracking shot along a curved wooden dining table: twelve matte-black wooden dominoes spaced at exact 4-cm intervals topple in crisp sequential momentum transfer around a smooth S-curve, with the final domino nudging a small brass snuffer arm that extinguishes a flickering real beeswax candle flame and releases a delicate curl of white smoke.",
        [
            cons("c1", "count", {"what": "dominoes", "value": 12}, "program"),
            cons("c2", "vlm_checklist", {"items": ["sequential wave propagation without premature toppling", "clean S-curve spacing of 12 dominoes", "realistic flame extinguish and smoke curl at impact"]}, "vlm"),
        ],
        [
            rub("r1", "Do dominoes fall strictly in sequential domino-wave order after physical contact?", "physics"),
            rub("r2", "Do unhit later dominoes stand motionless until struck by preceding neighbor?", "physics"),
            rub("r3", "Does the final domino trigger candle extinguishment releasing organic rising smoke?", "seam"),
            rub("r4", "Are wood grain, flickering wax warmth, and rising smoke photorealistic?", "realism"),
            rub("r5", "Count stays coherent around ~12 dominoes?", "controllability"),
        ],
    ),
    ["order_acc", "causal_physics"], ["videoscore2"],
    ffa("Coupled rigid domino collision -> live flickering wax candle smoke breaks Pure Code.", "Pure DiT makes distant dominoes fall prematurely before contact wave arrives.", ["H5"]),
    (["H5"], ["D"], "Causal rigid-body chain -> fluid smoke outcome."),
    dur=8, fps=24,
))

V1_EXT.append(task(
    "R3d_18", "R3_hybrid", "R3d_global_3d_physics",
    axes(["numeric_physics", "geometry_kinematics"], ["photoreal_lighting", "fluid_fire_smoke"], coup="global_strong", dur="8-10s"),
    "Archimedes buoyant ice cube melting equilibrium in marked water beaker",
    one(
        "Fixed studio macro shot of a clear glass laboratory beaker filled to the exact white '200 mL' tick mark with warm sunlit water and floating a 3-cm crystal-clear ice cube (90% submerged below waterline). As the ice cube melts steadily over 8 seconds with cold shimmering refraction plumes sinking downward, the water surface stays strictly aligned on the crisp '200 mL' mark per Archimedes' principle.",
        [
            cons("c1", "text", {"strings": ["200 mL"], "exact": True}, "ocr", {"cer_max": 0.03}),
            cons("c2", "vlm_checklist", {"items": ["ice floats ~90% submerged initially", "cold refractive convection plumes sink smoothly as ice melts", "meniscus remains stationary at 200 mL line"]}, "vlm"),
        ],
        [
            rub("r1", "Does the floating ice cube remain ~90% submerged beneath the water meniscus?", "physics"),
            rub("r2", "Does water level stay steady on the crisp '200 mL' mark even as ice shrinks?", "physics"),
            rub("r3", "Do subtle cold optical density convection plumes swirl visibly downward beneath ice?", "realism"),
            rub("r4", "Is '200 mL' glass tick printing crisp and steady?", "controllability"),
            rub("r5", "Are glass highlights natural?", "realism"),
        ],
    ),
    ["waterline_drift", "ocr_cer"], ["videoscore2"],
    ffa("Buoyant melting density convection plumes inside glass break lightweight Pure Code.", "Pure DiT commonly rises or drops water level arbitrarily ignoring Archimedes equilibrium.", ["H5", "H3"]),
    (["H5", "H3"], ["D"], "Hydrostatic Archimedes conservation + refractive convection plumes + crisp beaker scale."),
    dur=8, fps=24,
))

# =========================================================================
# +8 Additional Minimal-Contrast Pairs (total 16: CP_01..CP_16)
# =========================================================================
EXTRA_PAIRS = [
    {
        "pair_id": "CP_09",
        "task_a": "R1_15",
        "task_b": "R3d_08",
        "flip_axis": "realism_axis (2D vector Snell diagram -> misty 3D glass prism refraction)",
        "expected_flip": "C (Pure Code) -> H5/H3 (W6 Optics + Clean Label)",
        "insight": "Tests identical Snell dispersion physics (n=1.52, D_min=38.9 deg) in symbolic SVG vs. volumetric foggy glass studio.",
    },
    {
        "pair_id": "CP_10",
        "task_a": "R2_08",
        "task_b": "R1_20",
        "flip_axis": "domain_precision (live jazz club performance -> crisp dB studio DAW mixer UI)",
        "expected_flip": "D (Pure DiT) -> C (Pure Code)",
        "insight": "Swapping organic human performance for calibrated multi-channel faders & dB text flips advantage cleanly from D to C.",
    },
    {
        "pair_id": "CP_11",
        "task_a": "R1_24",
        "task_b": "R3c_11",
        "flip_axis": "realism + multi_turn_fluid (orthographic 3:1 gear CAD -> greased rig + oil spray + RPM swap)",
        "expected_flip": "C (Pure Code) -> H3/H5 (W5 Local Edit + 3:1 Kinematics)",
        "insight": "Same A_mesh_gear_3to1 asset: pure blueprint favors Code; adding photoreal oil spray near brass nameplate + Turn-3 RPM edit breaks both C and D.",
    },
    {
        "pair_id": "CP_12",
        "task_a": "R2_15",
        "task_b": "R3a_10",
        "flip_axis": "precision_axis (watchmaker loupe realism -> macro escapement + beat-rate HUD)",
        "expected_flip": "D (Pure DiT) -> H1 (W3 Layered)",
        "insight": "Both share horology workbench realism; superimposing screen-locked '28,800 VPH' callouts flips Pure DiT failure into W3.",
    },
    {
        "pair_id": "CP_13",
        "task_a": "R3c_05",
        "task_b": "R3d_12",
        "flip_axis": "physics_parameter (L=1.00m T=2.01s -> L=0.64m T=1.61s)",
        "expected_flip": "Pendulum Length-Period Sensitivity Check",
        "insight": "Tests whether generators obey T = 2*pi*sqrt(L/g) scaling (2.01s vs 1.61s) instead of memorizing generic slow swinging.",
    },
    {
        "pair_id": "CP_14",
        "task_a": "R3d_05",
        "task_b": "R3d_13",
        "flip_axis": "physics_parameter (e=0.75 ratio=0.5625 -> e=0.80 ratio=0.6400)",
        "expected_flip": "Restitution Coefficient Sensitivity Check",
        "insight": "Uses same courtyard scale asset to verify deterministic tracker separation of restitution decay rates.",
    },
    {
        "pair_id": "CP_15",
        "task_a": "R3d_03",
        "task_b": "R3d_14",
        "flip_axis": "mass_ratio (1:1 stop/swap -> 1:3 light striker backward rebound)",
        "expected_flip": "Momentum Conservation Regime Check (H5)",
        "insight": "Equal-mass exchange vs. 1:3 rebound direction flip reveals whether DiT hallucinates identical bounce visuals regardless of mass ratio.",
    },
    {
        "pair_id": "CP_16",
        "task_a": "R3b_05",
        "task_b": "R3b_09",
        "flip_axis": "keyframe_topology (one-way blueprint->crest -> round-trip blueprint->courtyard->wireframe)",
        "expected_flip": "H2/H4 One-Way vs. Round-Trip Endpoint Lock",
        "insight": "Evaluates whether keyframe interpolators preserve geometric consistency when returning to opening elevation lines.",
    },
]


def main() -> int:
    for old in OUT_FULL.glob("*"):
        if old.is_file():
            old.unlink()

    base_v1 = list(task_seed_defs.T) + list(build_v1.NEW_TASKS)
    all_tasks = base_v1 + list(V1_EXT)
    all_pairs = list(build_v1.CONTRAST_PAIRS) + list(EXTRA_PAIRS)

    manifest_lines = []
    for t in all_tasks:
        (OUT_FULL / f"{t['task_id']}.json").write_text(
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

    (OUT_FULL / "manifest.jsonl").write_text("\n".join(manifest_lines) + "\n", encoding="utf-8")
    (OUT_FULL / "contrast_pairs.json").write_text(
        json.dumps({"schema_version": "1.0", "pairs": all_pairs}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"wrote {len(all_tasks)} v1_full tasks, manifest.jsonl, and {len(all_pairs)} contrast pairs -> {OUT_FULL}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
