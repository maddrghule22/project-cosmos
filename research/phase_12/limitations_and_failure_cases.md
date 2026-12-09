# Limitations and Failure Cases — PROJECT COSMOS (Phase 12)

1. **Rational Function Failure (`A05`: $1/(x+2)$):** Over the unrestricted `S06_all` operator library with `niterations=25`, PySR converged to `0.03898*sin(x) + 0.17806 + 0.33208*exp(-x)` (`test_rmse = 0.03359`) instead of `1/(x+2)`. Larger operator spaces dilute evolutionary budget away from simple rational forms unless iterations increase or division is prioritized.
2. **Completed-Square Constant Drop Under Noise:** On `A02` at `5%–30%` noise, validation-tolerance (`1.05x`) complexity selection dropped the `-0.125` offset in favor of `2*(x+0.75)^2`.
3. **Syntactic Representation Variance:** Equivalent expressions (`sqrt(exp(-x))` vs `exp(-0.5*x)`, `square(x)` vs `x*x`) require SymPy normalization and domain-aware numeric checks to avoid false negatives in recovery scoring.
