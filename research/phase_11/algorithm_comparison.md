# Algorithm Comparison — PROJECT COSMOS (Phase 11)

**Table:** [generalization_comparison.csv](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/results/phase_11/comparisons/generalization_comparison.csv) · **Plot:** [algorithm_comparison.png](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/results/phase_11/algebraic/plots/algorithm_comparison.png)

| Model | Mean In-Domain RMSE | Mean In-Domain $R^2$ | Mean OOD RMSE | Interpretability |
| --- | --- | --- | --- | --- |
| **Linear** | `3.7786` | `0.4672` | `26.2920` | High (1–2 terms) |
| **Polynomial (deg 2)** | `0.1690` | `0.8502` | `0.3750` | High (explicit basis) |
| **Ridge** | `0.1814` | `0.8500` | `0.4247` | Medium (dense) |
| **Lasso** | `0.1699` | `0.8500` | `0.3580` | High (sparse) |
| **Random Forest** | `0.1169` | `0.9982` | `23.4884` | Low (`43k–50k` tree nodes) |
| **SVR (RBF)** | `0.0650` | `0.9997` | `26.4633` | Low (`24–300` SVs) |
| **Gradient Boosting** | `0.1675` | `0.9968` | `23.5580` | Low (`~1,500` tree nodes) |
