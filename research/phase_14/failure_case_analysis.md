# Failure Case Analysis — PROJECT COSMOS (Phase 14)

1. **Smoothing Spline Instability (`spline_stlsq` at 20% noise):** Overfitting noisy trajectories produced spurious quadratic/cubic terms that caused finite-time trajectory blow-up (`traj_rmse = 97,611.23` across `O01, O03, O04, O05`).
2. **Errors-in-Variables Attenuation (`N-X03`):** `5%` input $x$ noise degraded clean-target RMSE (`0.3144`) more severely than `10%` output $y$ noise (`0.2204`).
3. **Completed-Square Simplification Under Noise:** Under `>= 5%` noise, PySR dropped the `-0.125` constant in `2x^2 + 3x + 1` in favor of `2*(x+0.75)^2`.
