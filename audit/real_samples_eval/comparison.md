# CodeDiT-Bench Capability Boundary Comparison

## 1. Regime x System (Track-1 Objective Pass / Joint Pass)

| Regime | MiniMax_H3_PureDiT | MiniMax_H3_Phase2_Hybrid |
|---|---:|---:|
| R1_pure_code | 50.0% / 50.0% (n=2) | 0.0% / 0.0% (n=1) |
| R2_pure_dit | — / 100.0% (n=1) | — |
| R3_hybrid | 0.0% / 0.0% (n=1) | — |

## 2. Subtask x System Breakdown (Track-1 Objective Pass)

| Subtask | MiniMax_H3_PureDiT | MiniMax_H3_Phase2_Hybrid |
|---|---:|---:|
| R1a_stem_derivation | 0.0% | — |
| R1d_cad_kinematics | 100.0% | 0.0% |
| R2a_human_acting | — | — |
| R3a_weak_layer | 0.0% | — |

## 3. Standard Video Metrics (Flow / Sharpness / CLIP / DINOv2 / Anomalies)

| System | Flow Dyn | Flow Smooth | Sharpness | CLIP T-V | CLIP Temp | DINO Subj | DINO Turn | Anomalies (B/F/J) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| MiniMax_H3_PureDiT | 0.00150 | 0.8450 | 652.3 | — | — | — | — | 0/0/0 |
| MiniMax_H3_Phase2_Hybrid | 0.00060 | 0.9477 | 511.5 | — | — | — | — | 0/0/0 |

## 4. Deterministic Compute Proxy Summary (Network-Independent)

| System | Records | Mean DiT Calls | Mean DiT Pixel Frac | Mean Edit Reuse |
|---|---:|---:|---:|---:|
| MiniMax_H3_PureDiT | 4 | 1.00 | 1.00 | — |
| MiniMax_H3_Phase2_Hybrid | 1 | 1.00 | 1.00 | — |

## 5. Paradigm Boundary & Paired Bootstrap (95% CI, seed=2026)

- **Dynamic Routing Oracle Upper Bound**: `33.3%` vs best static `MiniMax_H3_PureDiT` (`33.3%`, gain `+0.0%`)

| Pair | Regime | Common Turns | Delta (A - B) | 95% Bootstrap CI |
|---|---|---:|---:|---:|
| `MiniMax_H3_PureDiT` vs `MiniMax_H3_Phase2_Hybrid` | `R1_pure_code` | 1 | +0.6728 | [+0.6728, +0.6728] |

## 7. Pairwise Arena Bradley-Terry Elo Leaderboard (95% Bootstrap CI)

| System | Ctrl-Elo (95% CI) | Real-Elo (95% CI) | Overall-Elo (95% CI) |
|---|---:|---:|---:|
| `MiniMax_H3_PureDiT` | **1800.0** [1800, 1800] | **200.0** [200, 200] | **1800.0** [1800, 1800] |
| `MiniMax_H3_Phase2_Hybrid` | **200.0** [200, 200] | **1800.0** [1800, 1800] | **200.0** [200, 200] |
