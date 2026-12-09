# Outlier Noise Results — PROJECT COSMOS (Phase 14)

**Table:** [outlier_noise_results.csv](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/results/phase_14/algebraic/outlier_noise_results.csv)

Under `5%` Gaussian background noise + `5%` extreme outlier contamination (`magnitude = 5.0 * std(y)`) on `A02` across 5 seeds:
- **`L2DistLoss()`:** `test_rmse = 6.9096`, `runtime = 2.521 s`
- **`HuberLoss(1.0)`:** `test_rmse = 4.0740`, `runtime = 0.902 s`

Robust Huber loss reduced clean-target error by `41%` and search runtime by `64%` by down-weighting extreme outlier residuals.
