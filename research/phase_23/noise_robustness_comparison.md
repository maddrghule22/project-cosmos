# Noise Robustness Comparison

- **Track B (`noise_5pct` in `ode_aggregated.csv`):**
  - `COSMOS`: `0.0845` median RMSE, `0.0470` median OOD RMSE, **`1.0000` recovery**, `1.65` complexity.
  - `PySINDy`: `0.1198` median RMSE, `0.0746` median OOD RMSE, `0.7000` recovery, `2.15` complexity.
  - `SparsePolyODE`: `0.2703` median RMSE, `0.2061` median OOD RMSE, `0.9000` recovery, `2.60` complexity.
- **Track A (`robust_n10_d5`, 10% noise + 10% missing + 5 dummies):**
  - `COSMOS` and `PySR` tied at `0.2000` recovery, while `PolyLasso` (`0.0000`) and `RandomForest` (`0.0000`) failed to recover equations.
