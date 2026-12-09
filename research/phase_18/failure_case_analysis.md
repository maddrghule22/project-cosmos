# Phase 18 Failure Case Analysis

Three genuine failure modes were observed during `G01`–`G14` and documented below:

1. **Rational Extrapolation (`G04`, $y = 1/(x^2 + 1)$):**
   - With a 20-iteration PySR budget and `maxsize=16`, PySR failed (`0/5` recovery) to discover $1/(x^2 + 1)$, settling on local polynomial approximations (`0.10332` ID RMSE -> `3.30445` OOD RMSE). Rational functions require either larger search budgets or rational-specific basis/Pade parameterizations.
2. **Single-Trajectory ODE Sampling (`G09`):**
   - Fitting `WeakFormODEDiscovery(degree=2, threshold=0.1)` on a single noisy harmonic trajectory (`(1, 0)`) produced collinearity along a single energy level curve $E = \text{const}$, admitting spurious nonlinear terms that diverged (`~3.4e6`–`5.3e6` RMSE) when simulated from `(1.5, 0.0)`. Multi-trajectory initial-condition diversity (as in `G08` and `G10`) resolves this completely.
3. **Parameter Shift (`G10`):**
   - Fixed-coefficient ODE discovery at $\omega = 2.0$ (`0.02275` RMSE) degrades to `1.70042` RMSE at $\omega = 1.0$ and `2.41410` RMSE at $\omega = 3.0$ because the physical parameter $\omega$ is baked into numeric constants.
