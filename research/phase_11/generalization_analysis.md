# Generalization Analysis — PROJECT COSMOS (Phase 11)

1. **Tree & Kernel Extrapolation Failure:** On `A02` ($y = 2x^2+3x+1$), `Random Forest`, `Gradient Boosting`, and `SVR` achieve `in_r2 >= 0.9997` but fail completely on `[5, 10]` (`ood_r2 = -2.39` to `-3.09`, `ood_rmse = 85.26–93.78`) because tree leaves saturate to constants and RBF kernels decay to zero outside training support.
2. **Basis Extrapolation Fragility:** `Polynomial` and `Lasso` extrapolate to machine precision when the true law lies in their basis (`A01, A02, A06`), but diverge catastrophically when it does not (`A04` `exp(-0.5x)` gives `ood_r2 = -3518.9`).
3. **ODE Trajectory Drift:** In `O03`, even small derivative errors under 5–20% noise accumulate into trajectory drift (`traj_rmse = 0.026–0.374`) during forward integration.
