# Mutual Information Analysis — PROJECT COSMOS (Phase 16)

Implemented in [mutual_information.py](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/src/cosmos/feature_selection/mutual_information.py):
- Detected nonlinear dependencies (`x2^2` in `A16-01`, `sin(x1)` in `A16-03` with `Recall = 1.0`).
- At a fixed `0.05` threshold, `FDR` climbed steadily with dimensionality: `0.067` (`N=2`) $\rightarrow$ `0.387` (`N=10`) $\rightarrow$ `0.620` (`N=20`) $\rightarrow$ `0.799` (`N=50`), confirming MI is best used as a **top-$k$ pre-screener** rather than a standalone selector.
