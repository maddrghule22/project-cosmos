# Denoising Method Comparison (`D00`–`D03`) — PROJECT COSMOS (Phase 14)

**Tables:** [denoising_d00_d03_results.csv](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/results/phase_14/algebraic/denoising_d00_d03_results.csv) · [strategy_comparison.csv](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/results/phase_14/algebraic/strategy_comparison.csv)

On `A02` at `10%` Gaussian noise (5-seed mean):
- `D01_moving_avg` (`window=7`): `test_rmse = 0.1770`, `complexity = 6.6`
- `D03_spline`: `test_rmse = 0.1910`, `complexity = 6.0`
- `D02_savgol` (`window=15, poly=2`): `test_rmse = 0.2290`, `complexity = 7.4`
- `D00_none` (Direct PySR): `test_rmse = 0.3009`, `complexity = 6.6`

All three denoising preprocessors (`D01`–`D03`) improved clean-target RMSE at `10%` noise, while at `20%` noise `direct_l2` (`0.4668`) outperformed `savgol_15` (`0.5462`) and `HuberLoss(1.0)` (`0.8113`).
