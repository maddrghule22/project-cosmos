# Elastic Net Comparison — PROJECT COSMOS (Phase 16)

Implemented in [elasticnet_selector.py](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/src/cosmos/feature_selection/elasticnet_selector.py):
- Matched Lasso (`F1 = 1.0`) up to `N=20` on `A16-01`.
- Under correlated features (`V07`), ElasticNet's L2 term grouped correlated copies together (`group_recovered = 1.0`, `exact_f1 = 0.667`, `exact_fdr = 0.500`), trading exact-variable precision for group stability.
