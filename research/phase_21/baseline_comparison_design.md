# Baseline Comparison Results (B0–B2 vs C0)

## 1. Track A: Algebraic Discovery (`results/phase_21/track_a_comparison.csv`, 5 Seeds)
| Method | Complexity | Test RMSE | OOD RMSE | Variable F1 | Runtime (s) |
|---|---|---|---|---|---|
| `B0_baseline` | `9.0` | `0.4148` | `0.1417` | `0.5000` | `1.436` |
| `B1_var_screen` | `8.0` | `0.4148` | `0.1681` | **`1.0000`** | `1.244` |
| `B2_complexity` | `4.0` | `2.7018` | `38.1208` | `0.5000` | `1.210` |
| **`C0_full_cosmos`** | **`6.0`** | `0.4535` | `0.9319` | **`1.0000`** | `2.155` |

- **Findings:** Variable screening (`B1`, `C0`) raised variable-selection F1 from `0.5000` to `1.0000` by eliminating `dummy_1` and `dummy_2`. Complexity-only Pareto knee (`B2`) underfitted (`2.7018` test RMSE, `38.1208` OOD RMSE) on noisy data, whereas `C0_full_cosmos` reduced complexity by 33% (`6.0` vs `9.0` for `B0`) while keeping test RMSE near the 5% noise floor (`0.4535`).

## 2. Track B: ODE Discovery (`results/phase_21/track_b_comparison.csv`, 5 Seeds)
| Method | Complexity | Val RMSE | OOD RMSE | Status | Runtime (s) |
|---|---|---|---|---|---|
| `B0_baseline` | `2.0` | `0.1529` | `0.0503` | `5/5 Pass` | `0.626` |
| `C0_full_cosmos` | `2.0` | `0.1529` | `0.0503` | `4/5 Pass, 1/5 Warning` | `0.762` |

On Track B, `C0_full_cosmos` matched baseline accuracy and complexity while surfacing an energy-drift `Warning` on `1/5` noisy seed.
