# Evaluation Results — PROJECT COSMOS (Phase 11)

All results below are 5-seed averages from `results/phase_11/comparisons/`:

## 1. Track A Clean In-Domain vs. OOD (`algorithm_comparison.csv`)
- **Polynomial (`A01, A02, A06`):** Recovers exact quadratic/linear laws (`in_rmse ~ 1e-15`, `ood_rmse ~ 1e-14`), but fails on non-polynomial `A03` (`sin(x)`, `in_r2 = 0.1134`) and `A04` (`exp(-0.5x)`, `ood_r2 = -3518.9`).
- **Black-Box Models (`SVR`, `Random Forest`, `Gradient Boosting`):** Achieve `in_r2 >= 0.996` across all 6 benchmarks, including `A03` (`SVR in_rmse = 0.00671`, `in_r2 = 0.9999`), but fail OOD on `A02` (`ood_rmse = 85.26–93.78`).

## 2. Noise & Missingness Robustness on `A02` (`robustness_comparison.csv`)
- Under `0% -> 30%` noise, `Lasso` and `Polynomial` degrade smoothly (`in_rmse: 0.0013 -> 0.2929`; `ood_rmse: 0.0094 -> 1.2080`), outperforming `Random Forest` (`in_rmse: 0.171 -> 3.229`).
- Under `10% -> 30%` missingness (median-imputed), all models suffer (`in_rmse` rising to `7.34–11.92` for `Lasso`/`Polynomial` due to feature imputation distortion), showing naive median imputation harms polynomial feature regression.

## 3. Track B ODE Baselines (`ode_comparison.csv`)
- **Clean (`0%` noise):** `O01` (`deriv_rmse = 0.00143`, `traj_rmse = 0.00254`, `1` term), `O03` (`deriv_rmse = 0.00403`, `traj_rmse = 0.02405`, `2` terms), `O05` (`deriv_rmse = 0.00520`, `traj_rmse = 0.00414`, `3` terms).
- **Noisy `O03` (`5% -> 20%`):** Savitzky-Golay reduces `deriv_rmse` vs. finite differences (`0.09647` vs. `0.14992` at `20%`), but Lasso admits `10.6–11.4` spurious polynomial terms instead of `2`.
