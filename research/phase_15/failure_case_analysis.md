# Failure Case Analysis — PROJECT COSMOS (Phase 15)

1. **Mean/Median Imputation Collapse (`I02`, `I02b`):** `0%` symbolic recovery across `5%–50%` missingness on `A02` and `5/6` benchmarks at `20%` missingness.
2. **MNAR Bias:** `mean_imputed` under `20%` MNAR reached `14.712` RMSE (vs `2.748` MCAR).
3. **Linear Interpolation Under Smooth Curvature (`I03`):** Drops to `0%` recovery at `>= 20%` missingness on `A02` because piecewise-linear segments flatten quadratic curvature.
