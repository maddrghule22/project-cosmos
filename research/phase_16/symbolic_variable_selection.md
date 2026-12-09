# Symbolic Variable Selection — PROJECT COSMOS (Phase 16)

Implemented in [symbolic_selector.py](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/src/cosmos/feature_selection/symbolic_selector.py) (PySR + SymPy partial derivative check):
- Achieved **`F1 = 1.0`, `FDR = 0.0`, `Jaccard = 1.0`** across `V01`–`V06` (using MI top-10 screening at `N=50`), `V07`–`V09`, and `V10` (`10%` noise + 10 irrelevant vars).
- Across `A16-01..A16-05` with 10 distractors: `F1 = 1.0` (`A16-01..03`), `0.933` (`A16-04`), and `0.900` (`A16-05`).
