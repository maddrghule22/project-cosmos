# Lasso Comparison — PROJECT COSMOS (Phase 16)

Implemented in [lasso_selector.py](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/src/cosmos/feature_selection/lasso_selector.py) (validation-tuned `alpha`):
- Achieved `F1 = 1.0` on polynomial `A16-01` up to `N=20` with degree-2 features.
- Degraded sharply on non-polynomial laws (`A16-03`: `F1 = 0.575`, `A16-04`: `F1 = 0.442`), under `10%` noise (`V10`: `F1 = 0.372`, `FDR = 0.770`), and when restricted to linear features at `N=50` (`F1 = 0.282`).
