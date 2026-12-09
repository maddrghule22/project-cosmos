# Long-Horizon ODE Comparison (`ode_aggregated.csv`)

Under `long_horizon` ($t_{\text{end}}=20.0$, unseen initial state):
- `COSMOS`: `0.0093` median OOD RMSE, **`1.0000` recovery**, `1.50` complexity.
- `PySINDy`: `0.0132` median OOD RMSE, `0.7500` recovery, `1.50` complexity.
- `SparsePolyODE`: `0.2493` median OOD RMSE, `1.0000` recovery, `2.25` complexity.
