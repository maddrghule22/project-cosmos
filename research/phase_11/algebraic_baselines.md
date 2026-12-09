# Algebraic Baselines — PROJECT COSMOS (Phase 11)

Implemented in `src/cosmos/models/baselines/algebraic.py` with YAML configs in `configs/algorithms/`:
- **Linear, Polynomial (deg 2, validation-selectable 1..5), Ridge ($\alpha=1.0$), Lasso ($\alpha=0.001$):** Interpretable basis models with `StandardScaler` and optional `SimpleImputer(strategy="median")` for missing data.
- **Random Forest (`n_estimators=100, max_depth=12`), SVR (`rbf, C=10`), Gradient Boosting (`n_estimators=100, lr=0.05`):** Nonlinear black-box baselines.
- **Plot:** [actual_vs_predicted.png](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/results/phase_11/algebraic/plots/actual_vs_predicted.png) and [residual_analysis.png](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/results/phase_11/algebraic/plots/residual_analysis.png).
