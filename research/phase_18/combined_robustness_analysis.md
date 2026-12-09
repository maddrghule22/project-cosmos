# Combined Robustness Analysis: Noise + OOD & Missingness + OOD (G11–G12)

## 1. Noise + OOD (`G11`, `results/phase_18/combined_robustness/noise_ood.csv`)
Median RMSE on polynomial $2x^2 + 3x + 1$ (train $[-2, 2]$, OOD $[-5, -2) \cup (2, 5]$) across 5 seeds:

| Noise Level | Model | ID RMSE | OOD RMSE |
|---|---|---|---|
| 0.00 | PolyDeg3 / PySR | 0.0000 | 0.0000 |
| 0.05 | PolyDeg3 | 0.0257 | 0.4060 |
| 0.05 | PySR | 0.0948 | 0.5249 |
| 0.10 | PolyDeg3 | 0.0514 | 0.8119 |
| 0.10 | **PySR** | 0.1013 | **0.7421** |
| 0.20 | PolyDeg3 | 0.1029 | 1.6239 |
| 0.20 | **PySR** | 0.1218 | **0.4147** |
| 0.20 | RandomForest | 0.5876 | 22.2431 |
| 0.20 | SVR_RBF | 0.1409 | 24.5897 |

At 20% noise, PySR's parsimonious symbolic form resists fitting spurious cubic terms (`0.4147` OOD RMSE vs `1.6239` for `PolyDeg3`).

## 2. Missingness + OOD (`G12`, `results/phase_18/combined_robustness/missingness_ood.csv`)
Across missing rates `0.00`, `0.10`, `0.25`, `0.40`:
- `PySR` and `PolyDeg3` maintain `0.0000` ID and `0.0000` OOD RMSE up to `40%` missingness.
- `RandomForest` (`22.4251` OOD RMSE at 40% missingness) and `SVR_RBF` (`24.5807` OOD RMSE) remain unable to extrapolate.
