# Phase 22 Ablation Hypotheses

| Hypothesis | Component Removed | Tested Outcome |
|---|---|---|
| **H1** (`A1`) | Variable screening | **Confirmed:** `variable_f1` dropped from `0.9191` to `0.6693` ($p=0.00009$). |
| **H2** (`A2`) | Complexity optimization | **Partially confirmed:** Complexity rose from `4.9667` to `8.9333` ($p<10^{-5}$), though `A2` achieved lower `test_rmse` (`0.2211` vs `0.7410`) because `C0` slightly over-penalized complexity on `A06`/`A07`. |
| **H3** (`A3`) | Uncertainty estimation | **Confirmed:** Numeric recovery dropped from `0.4333` to `0.0333` ($p=0.00013$) and median OOD RMSE degraded from `0.3067` to `3.0789`. |
| **H4** (`A4`) | Physics validation | **Neutral on valid benchmarks:** On `A02`/`A06`/`A07` without injected invalid equations, `A4` matched `C0` (`delta=0.0`); Phase 20 already showed `FAR: 1.0 -> 0.0` on invalid equations. |
| **H5** (`A5`) | OOD evaluation | **Neutral:** Post-hoc OOD evaluation does not alter selection, confirming zero OOD leakage. |
