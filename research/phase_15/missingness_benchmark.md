# Missingness Benchmark — PROJECT COSMOS (Phase 15)

**Table:** [six_benchmarks_20pct_missing.csv](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/results/phase_15/metrics/six_benchmarks_20pct_missing.csv)

Across `A01, A02, A03, A04, A05, A07` at `20%` MCAR missingness (5 seeds):
- **`observed_only`:** Recovered `100%` on `A01, A02, A03, A04` and `60%` on `A07` (`clean_test_rmse <= 0.0257`).
- **`mean_imputed`:** Failed (`0%` recovery) on `5/6` benchmarks (`A01, A02, A04, A05, A07`), succeeding only on zero-mean symmetric `A03` ($\sin(x)$).
