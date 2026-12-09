# Missingness Mechanisms — PROJECT COSMOS (Phase 15)

**Table:** [mechanisms_comparison.csv](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/results/phase_15/metrics/mechanisms_comparison.csv) · **Plot:** [mechanisms_comparison.png](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/results/phase_15/plots/mechanisms_comparison.png)

At `20%` missingness on `A02` (5 seeds):
- **`observed_only`:** `clean_test_rmse` remained `~1e-7` across `MCAR` (`1.47e-7`), `Block` (`9.93e-8`), `MAR` (`1.55e-7`), and `MNAR` (`1.55e-7`).
- **`mean_imputed`:** `MCAR` (`2.748`), `Block` (`3.047`), `MAR` (`3.875`), and **`MNAR` (`14.712`)** — censoring the top 20% of $y$ values caused severe downward mean bias.
