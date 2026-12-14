# CodeDiT-Bench Capability Boundary Comparison

## 1. Regime x System (Track-1 Objective Pass / Joint Pass)

| Regime | Diag_Exact_Code | Diag_Drifted_Physics | Diag_Hybrid_Textured |
|---|---:|---:|---:|
| R3_hybrid | 85.7% / — (n=7) | 0.0% / — (n=7) | 85.7% / — (n=7) |

## 2. Subtask x System Breakdown (Track-1 Objective Pass)

| Subtask | Diag_Exact_Code | Diag_Drifted_Physics | Diag_Hybrid_Textured |
|---|---:|---:|---:|
| R3c_local_coupled_edit | 100.0% | 0.0% | 100.0% |
| R3d_global_3d_physics | 75.0% | 0.0% | 75.0% |

## 3. Deterministic Compute Proxy Summary (Network-Independent)

| System | Records | Mean DiT Calls | Mean DiT Pixel Frac | Mean Edit Reuse |
|---|---:|---:|---:|---:|
| Diag_Exact_Code | 7 | 0.00 | 0.00 | 100.0% |
| Diag_Drifted_Physics | 7 | 1.00 | 1.00 | 0.0% |
| Diag_Hybrid_Textured | 7 | 1.00 | 0.75 | 100.0% |

## 4. Paradigm Boundary & Hybrid Synergy Summary

- **R3 Hybrid Synergy Gain (Delta_R3 = max_H - max(C, D))**: `+0.0%` (`max_H=85.7%` vs `best_single=85.7%`)
- **Dynamic Routing Oracle Upper Bound**: `87.5%` vs best static `Diag_Exact_Code` (`87.5%`, gain `+0.0%`)
