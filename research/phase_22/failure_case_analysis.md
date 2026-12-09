# Phase 22 Failure Case Analysis

1. **Aggressive Complexity Underfitting (`C0` vs `A2` on `A06`, `A07`):**
   - On clean `A06` ($x_1^2 + 2x_2$) and `A07` ($x^2 + 0.5\sin x$), `C0`'s Pareto-knee criterion occasionally selected an overly simple surrogate (`test_rmse = 0.5155` vs `0.0000` for `A2`), lowering `E0_clean` recovery from `1.0000` (`A2`) to `0.7333` (`C0`).
2. **Single-Seed Collapse (`A3` and `I_no_var_unc`):**
   - Without multi-seed uncertainty estimation, `A3` dropped to `0.0333` recovery (`1/30`), and `I_no_var_unc` dropped to `0.0000` (`0/30`).
3. **Noisy ODE Instability (`1/30` runs in Track B):**
   - One noisy `O04` run failed to produce a stable trajectory across all 3 STLSQ thresholds (`FAILED_NO_STABLE_CANDIDATE`), logged explicitly in `ode_ablation_raw.csv`.
