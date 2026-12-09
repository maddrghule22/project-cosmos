# Random Missingness Results — PROJECT COSMOS (Phase 15)

**Table:** [imputation_vs_observed_a02.csv](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/results/phase_15/metrics/imputation_vs_observed_a02.csv) · **Plot:** [imputation_vs_observed.png](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/results/phase_15/plots/imputation_vs_observed.png)

On `A02` across `0%–50%` MCAR missingness (5 seeds):
- **`I01_observed_only`:** `100%` recovery (`1.0`) and `clean_test_rmse <= 1.92e-7` through `50%` missingness.
- **`I04_spline_interp`:** `80%` recovery at `10%–20%`, `60%` at `30%–50%` (`clean_test_rmse = 0.143–0.298`).
- **`I03_linear_interp`:** `20%` recovery at `5%–10%`, `0%` at `>= 20%`.
- **`I02_mean` / `I02b_median`:** `0%` recovery from `5%` onward (`clean_test_rmse` rising to `8.37–9.33` at `50%`).
