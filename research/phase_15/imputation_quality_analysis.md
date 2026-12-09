# Imputation Quality Analysis — PROJECT COSMOS (Phase 15)

Evaluated strictly on masked indices $M$ via `evaluate_imputation_quality`:
- On `A02` (`5%–50%` missingness), `I02_mean` (`imp_rmse = 16.18–19.25`) and `I02b_median` (`17.62–20.63`) introduced massive reconstruction error because a constant cannot approximate a parabola.
- `I03_linear_interp` and `I04_spline_interp` reduced `imp_rmse` to `1.66–2.94` (`10%–50%`) and `2.84e-15` (spline at `5%`), directly explaining why spline imputation preserved `60%–80%` symbolic recovery while mean/median dropped to `0%`.
