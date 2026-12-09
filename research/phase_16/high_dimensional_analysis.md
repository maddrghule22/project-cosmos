# High-Dimensional Analysis (`V01`–`V06`) — PROJECT COSMOS (Phase 16)

**Table:** [irrelevant_feature_scaling.csv](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/results/phase_16/robustness/irrelevant_feature_scaling.csv) · **Plots:** [variable_selection_f1.png](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/results/phase_16/plots/variable_selection_f1.png), [false_discovery_rate.png](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/results/phase_16/plots/false_discovery_rate.png)

Scaling $N_{\text{irrelevant}}$ from `0` to `50` on `A16-01`:
- `PermImportance` and `PySR` (with MI top-10 pre-screening at `N=50`) maintained `F1 = 1.0`, `FDR = 0.0`.
- `MutualInfo` FDR rose to `0.799` at `N=50`.
- Linear `Lasso`/`ElasticNet` at `N=50` dropped to `F1 = 0.282` / `0.246` because linear terms cannot represent $2x_2^2$.
