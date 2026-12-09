# Benchmark Comparison Summary

- **Track B (ODE):** `COSMOS` (`1.0000` recovery, `0.0212` val RMSE, `0.0169` OOD RMSE) > `SparsePolyODE` (`0.9667` recovery, `0.2435` RMSE) > `PySINDy` (`0.7333` recovery, `0.0239` RMSE); on 5% noisy `O01`–`O06`, `COSMOS` (`0.0549` RMSE) outperformed `SINDy_STLSQ` (`0.0735`), `SINDy_SR3` (`0.1321`), and `SINDy_Lasso` (`0.2959`).
- **Track A (Algebraic):** `COSMOS` (`0.4714` recovery, `0.0028` OOD RMSE, `3.93` complexity) outperformed `PolyLasso` (`0.0000` recovery, `0.8190` OOD RMSE) and `RandomForest` (`0.0000` recovery, `23.7818` OOD RMSE), while trailing standalone `PySR` on clean recovery (`0.7429` vs `0.9429`).
