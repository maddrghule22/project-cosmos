# Trajectory & Derivative Analysis Report — PROJECT COSMOS (Phase 09)

**Source:** `06_ode_trajectory_analysis.ipynb`, `07_phase_space_analysis.ipynb`, `08_derivative_sensitivity.ipynb` · [derivative_sensitivity.csv](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/results/phase_09/tables/derivative_sensitivity.csv) · [ode_derivative_sensitivity.png](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/results/phase_09/figures/ode_derivative_sensitivity.png)

## Numerical Derivative Sensitivity on `O01` ($\dot{x} = -0.5x$)

| `n_points` | $\Delta t$ (s) | Noise % | Finite-Diff RMSE | Savitzky-Golay RMSE |
| --- | --- | --- | --- | --- |
| `100` | `0.1010` | `0%` | `0.01243` | `0.00163` |
| `100` | `0.1010` | `10%` | `1.40795` | `0.39496` |
| `100` | `0.1010` | `20%` | `2.81876` | `0.79043` |
| `200` | `0.0503` | `0%` | `0.00441` | `0.00016` |
| `200` | `0.0503` | `10%` | `3.14090` | `0.77101` |
| `200` | `0.0503` | `20%` | `6.28245` | `1.54206` |
| `500` | `0.0200` | `0%` | `0.00112` | `0.00001` |
| `500` | `0.0200` | `10%` | `8.36524` | `2.04492` |
| `500` | `0.0200` | `20%` | `16.73057` | `4.08985` |

**Key Takeaway:** Increasing sampling density (`dt: 0.101 -> 0.02`) improves clean derivative accuracy (`0.01243 -> 0.00112`) but **amplifies noisy finite-difference error by ~6x** (`2.81876 -> 16.73057` at 20% noise). This directly motivates Weak SINDy (integral weak form) in COSMOS's ODE engine.
