# CodeDiT-Bench Quality Audit & Diagnostic Summary

## 1. Split Summary (v0 Seed vs. v1 Core vs. v1_full)

| Metric | v0 Seed | v1 Core | v1_full |
|---|---:|---:|---:|
| Total Tasks | 30 | 60 | 120 |
| Total Prompt Turns | 38 | 76 | 151 |
| Total Atomic Rubrics | 190 | 380 | 755 |
| Contrast Flip Pairs | — | 8 | 16 |
| Physics Simulator GT Tasks | 4 | 8 | 14 |
| Prompt Mean Words | 47.8 | 47.4 | 45.4 |
| Lexical Diversity (TTR) | 0.4452 | 0.3776 | 0.3085 |
| Max Turn-1 Jaccard | 0.2174 (R3d_01 vs R3d_02) | 0.4026 (R3d_02 vs R3d_06) | 0.4189 (R3d_02 vs R3d_11) |

## 2. Procedural Assets Integrity
- Registered: **12** | SHA-256 verified: **12** | By type: `{'image': 4, 'mesh': 4, 'svg': 4}`

## 3. Orthogonal Coverage (v1_full)
- Coupling levels: `{'global_strong': 18, 'keyframe': 16, 'local_strong': 18, 'none': 48, 'weak': 20}`
- Duration tiers: `{'12-15s': 10, '5s': 33, '8-10s': 77}`
- Asset types: `{'mesh_cc0': 9, 'ref_image': 12, 'svg': 8, 'text_only': 91}`
- Edit turns: `{'1': 100, '2': 9, '3': 11}`
- Verifier mix: `{'ocr': 104, 'program': 53, 'tracker': 26, 'vlm': 90}`
- Rubric dimensions: `{'controllability': 253, 'physics': 67, 'preservation': 115, 'realism': 245, 'seam': 75}`

## 4. Synthetic Evaluator Diagnostic Separation
| System Profile | Records | R3_hybrid Track-1 Pass | R3c Pass | R3d Pass |
|---|---:|---:|---:|---:|
| Diag_Drifted_Physics | 7 | 0.0% | 0.0% | 0.0% |
| Diag_Exact_Code | 7 | 85.7% | 100.0% | 75.0% |
| Diag_Hybrid_Textured | 7 | 85.7% | 100.0% | 75.0% |
