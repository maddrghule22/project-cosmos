# Phase 22 Key Research Findings

1. **Variable screening (`A1`) is indispensable under irrelevant features:** Statistically significant `+0.2498` Variable F1 gain ($p = 0.00009$).
2. **Multi-seed uncertainty (`A3`) is the strongest driver of recovery:** Statistically significant `+0.4000` recovery gain ($p = 0.00013$) and 10x better median OOD RMSE (`0.3067` vs `3.0789`).
3. **Complexity optimization (`A2`) cuts equation size by 44% (`8.93 -> 4.97`, $p < 10^{-5}$)**, though its knee threshold should be tuned so clean multivariable/mixed-operator laws are not underfitted.
4. **Physics validation (`A4`) and post-hoc OOD evaluation (`A5`) introduce zero false rejections** on valid benchmarks while guarding against invalid candidates (Phase 20) and overfitting.
