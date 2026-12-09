# Bootstrap Analysis (`src/cosmos/uncertainty/bootstrap.py`)

- **Algebraic (`bootstrap_linear_coefficient`):** I.i.d. resampling (`n_bootstrap=400`) accurately tracks noise-induced slope SD (`0.00277` to `0.02079`).
- **ODE (`trajectory_bootstrap_ode`):** Resamples complete trajectories (`trajectory_id`) rather than individual time points, preserving temporal autocorrelation and yielding `k = 0.49948 +/- 0.00526` on 5% noisy `O01`.
