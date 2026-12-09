# Failure Case Analysis — PROJECT COSMOS (Phase 16)

1. **Basis Mismatch in Lasso (`A16-03`, `A16-04`, `N=50`):** When the true law contains non-polynomial operators (`sin`, `exp`) or when degree-2 expansion is omitted at `N=50`, Lasso compensates by selecting spurious distractors (`F1 = 0.282–0.575`).
2. **Noise + Distractor Collapse (`V10`):** Adding `10%` noise with 10 distractors caused Lasso's FDR to jump to `0.770` (`F1 = 0.372`), whereas PySR remained at `F1 = 1.000`.
3. **ODE Correlated Proxy Leakage (`V11`):** Weak-form SINDy admitted correlated proxy `z3 = x + eps` (`Precision = 0.383–0.500`).
