# Noise Robustness (5 Seeds) — PROJECT COSMOS (Phase 12)

**Table:** [noise_robustness_5seeds.csv](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/results/phase_12/metrics/noise_robustness_5seeds.csv) · **Plot:** [noise_recovery_and_rmse.png](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/results/phase_12/plots/noise_recovery_and_rmse.png)

Tested on `A02` ($2x^2 + 3x + 1$) across `0%, 5%, 10%, 20%, 30%` Gaussian noise $\times$ 5 seeds (`0..4`):
- **0% Noise:** `5/5` seeds (`100%`) recovered $2x^2+3x+1$ (`test_rmse <= 4.76e-07`).
- **5%–30% Noise:** Clean-target `test_rmse` remained low (`0.034–0.108` at 5%, `0.136–0.210` at 10%, `0.148–0.390` at 20%, `0.330–0.423` at 30%), demonstrating strong noise resilience.
- **Structural Shift Under Noise:** Because $2x^2 + 3x + 1 = 2(x + 0.75)^2 - 0.125$, under $\ge 5\%$ noise the `1.05` validation-tolerance selector consistently preferred the complexity-6 completed-square form `2*(x + 0.75)^2` (omitting `-0.125`) over the complexity-9 full 3-term quadratic.
