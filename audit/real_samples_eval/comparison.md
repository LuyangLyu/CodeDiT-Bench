# CodeDiT-Bench Capability Boundary Comparison

## 1. Regime x System (Track-1 Objective Pass / Joint Pass)

| Regime | MiniMax_H3_PureDiT | MiniMax_H3_Phase2_Hybrid |
|---|---:|---:|
| R1_pure_code | 50.0% / — (n=2) | 0.0% / — (n=1) |
| R2_pure_dit | — / — (n=1) | — |
| R3_hybrid | 0.0% / — (n=3) | 0.0% / — (n=2) |

## 2. Subtask x System Breakdown (Track-1 Objective Pass)

| Subtask | MiniMax_H3_PureDiT | MiniMax_H3_Phase2_Hybrid |
|---|---:|---:|
| R1a_stem_derivation | 0.0% | — |
| R1d_cad_kinematics | 100.0% | 0.0% |
| R2a_human_acting | — | — |
| R3a_weak_layer | 0.0% | — |
| R3c_local_coupled_edit | 0.0% | 0.0% |

## 3. Standard Video Metrics (Flow / Sharpness / CLIP / DINOv2 / Anomalies)

| System | Flow Dyn | Flow Smooth | Sharpness | CLIP T-V | CLIP Temp | DINO Subj | DINO Turn | Anomalies (B/F/J) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| MiniMax_H3_PureDiT | 0.00200 | 0.8427 | 465.5 | — | — | — | — | 0/0/0 |
| MiniMax_H3_Phase2_Hybrid | 0.00120 | 0.9256 | 236.7 | — | — | — | — | 0/0/0 |

## 4. Deterministic Compute Proxy Summary (Network-Independent)

| System | Records | Mean DiT Calls | Mean DiT Pixel Frac | Mean Edit Reuse |
|---|---:|---:|---:|---:|
| MiniMax_H3_PureDiT | 6 | 1.00 | 1.00 | 0.0% |
| MiniMax_H3_Phase2_Hybrid | 3 | 1.00 | 0.83 | 52.0% |

## 5. Paradigm Boundary & Paired Bootstrap (95% CI, seed=2026)

- **R3 Hybrid Synergy Gain (Delta_R3 = max_H - max(C, D))**: `+0.0%` (`max_H=0.0%` vs `best_single=0.0%`)
- **Dynamic Routing Oracle Upper Bound**: `25.0%` vs best static `MiniMax_H3_PureDiT` (`25.0%`, gain `+0.0%`)

| Pair | Regime | Common Turns | Delta (A - B) | 95% Bootstrap CI |
|---|---|---:|---:|---:|
| `MiniMax_H3_PureDiT` vs `MiniMax_H3_Phase2_Hybrid` | `R1_pure_code` | 1 | +1.0000 | [+1.0000, +1.0000] |
| `MiniMax_H3_PureDiT` vs `MiniMax_H3_Phase2_Hybrid` | `R3_hybrid` | 2 | +0.0000 | [+0.0000, +0.0000] |
