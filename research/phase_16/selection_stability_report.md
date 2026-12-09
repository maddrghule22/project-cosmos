# Selection Stability Report (`V12`) — PROJECT COSMOS (Phase 16)

**Table:** [seed_stability.csv](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/results/phase_16/robustness/seed_stability.csv) · **Plot:** [selection_stability.png](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/results/phase_16/plots/selection_stability.png)

Mean pairwise Jaccard similarity across 5 seeds (`V01`–`V06`):
- `PySR` & `PermImportance`: **`1.0000`** across all `0..50` distractors.
- `Lasso` & `ElasticNet`: `1.0000` for `0..20` distractors, dropping to `0.1205` / `0.1213` at `N=50`.
- `MutualInfo`: `1.0000` (`0`) $\rightarrow$ `0.7600` (`5`) $\rightarrow$ `0.4590` (`10`) $\rightarrow$ `0.2001` (`50`).
