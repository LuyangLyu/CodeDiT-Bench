# CodeDiT-Bench Capability Boundary Comparison

## 1. Regime x System (Track-1 Objective Pass / Joint Pass)

| Regime | Diag_Exact_Code | Diag_Drifted_Physics | Diag_Hybrid_Textured |
|---|---:|---:|---:|
| R3_hybrid | 100.0% / — (n=7) | 0.0% / — (n=7) | 100.0% / — (n=7) |

## 2. Subtask x System Breakdown (Track-1 Objective Pass)

| Subtask | Diag_Exact_Code | Diag_Drifted_Physics | Diag_Hybrid_Textured |
|---|---:|---:|---:|
| R3c_local_coupled_edit | 100.0% | 0.0% | 100.0% |
| R3d_global_3d_physics | 100.0% | 0.0% | 100.0% |

## 3. Standard Video Metrics (Flow / Sharpness / CLIP / DINOv2 / Anomalies)

| System | Flow Dyn | Flow Smooth | Sharpness | CLIP T-V | CLIP Temp | DINO Subj | DINO Turn | Anomalies (B/F/J) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Diag_Exact_Code | 0.00030 | 0.9357 | 311.2 | — | — | — | — | 0/0/0 |
| Diag_Drifted_Physics | 0.00100 | 0.9330 | 945.9 | — | — | — | — | 0/0/0 |
| Diag_Hybrid_Textured | 0.00030 | 0.9265 | 317.4 | — | — | — | — | 0/0/0 |

## 4. Deterministic Compute Proxy Summary (Network-Independent)

| System | Records | Mean DiT Calls | Mean DiT Pixel Frac | Mean Edit Reuse |
|---|---:|---:|---:|---:|
| Diag_Exact_Code | 7 | 0.00 | 0.00 | 100.0% |
| Diag_Drifted_Physics | 7 | 1.00 | 1.00 | 0.0% |
| Diag_Hybrid_Textured | 7 | 1.00 | 0.75 | 100.0% |

## 5. Paradigm Boundary & Paired Bootstrap (95% CI, seed=2026)

- **R3 Hybrid Synergy Gain (Delta_R3 = max_H - max(C, D))**: `+0.0%` (`max_H=100.0%` vs `best_single=100.0%`)
- **Dynamic Routing Oracle Upper Bound**: `100.0%` vs best static `Diag_Exact_Code` (`100.0%`, gain `+0.0%`)

| Pair | Regime | Common Turns | Delta (A - B) | 95% Bootstrap CI |
|---|---|---:|---:|---:|
| `Diag_Exact_Code` vs `Diag_Drifted_Physics` | `R3_hybrid` | 7 | +1.0000 | [+1.0000, +1.0000] |
| `Diag_Exact_Code` vs `Diag_Hybrid_Textured` | `R3_hybrid` | 7 | +0.0000 | [+0.0000, +0.0000] |
| `Diag_Drifted_Physics` vs `Diag_Hybrid_Textured` | `R3_hybrid` | 7 | -1.0000 | [-1.0000, -1.0000] |
