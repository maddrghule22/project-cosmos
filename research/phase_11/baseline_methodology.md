# Baseline Methodology — PROJECT COSMOS (Phase 11)

PROJECT COSMOS evaluates seven traditional ML baselines for **Track A (Algebraic)** (`Linear`, `Polynomial`, `Ridge`, `Lasso`, `Random Forest`, `SVR`, `Gradient Boosting`) and polynomial-library sparse regression (`Lasso`, `Ridge`, `OLS` with `gradient` and `savgol` differentiation) for **Track B (ODE)** across 5 independent random seeds (`0..4`).

Predictive accuracy (`MAE`, `RMSE`, `R2`), model-specific complexity (`nonzero_terms`, `total_tree_nodes`, `support_vectors`), variable selection (`Precision`, `Recall`, `F1`), and OOD generalization are reported separately so high in-domain $R^2$ never masks structural or extrapolation failures.
