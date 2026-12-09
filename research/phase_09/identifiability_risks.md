# Identifiability Risks & Dataset Limitations — PROJECT COSMOS (Phase 09)

1. **Symmetric Nonlinearity Masking (`A06`):** Even-powered terms like $x_1^2$ over symmetric intervals $[-3, 3]$ yield near-zero Pearson/Spearman correlation (`-0.0769`), risking false rejection by linear feature screeners.
2. **Narrow-Domain Ambiguity (`A03`, `A07`):** Over small intervals around zero, $\sin(x) \approx x$ gives negligible in-domain error while failing catastrophically on OOD extrapolation.
3. **High-Resolution Derivative Amplification (`O01`–`O06`):** Finer time grids ($\Delta t = 0.02\,\text{s}$) severely amplify measurement noise in pointwise numerical derivatives (`FD RMSE = 16.73` at 20% noise).
4. **Pole & Domain Boundaries (`A05`, `A08`):** Observations near $x \to -2^+$ in `A05` or $x \to -3^+$ in `A08` exhibit high local sensitivity; candidate expressions must respect domain restrictions during OOD testing.
5. **Single-Trajectory Non-Identifiability (`O01`–`O06`):** A single ODE trajectory (especially near equilibrium) can be under-informative; COSMOS retains 5 independent initial conditions per ODE system and splits strictly by `trajectory_id`.
