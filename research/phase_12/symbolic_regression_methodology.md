# Symbolic Regression Methodology — PROJECT COSMOS (Phase 12)

PROJECT COSMOS uses **PySR (`SymbolicRegression.jl`)** via `COSMOSPySREngine` (`src/cosmos/discovery/algebraic/pysr_engine.py`) to search over mathematical expression trees, optimize continuous constants (`BFGS`), and output a Pareto frontier of accuracy vs. complexity.

To prevent test-set leakage, all datasets are split `60% train / 20% validation / 20% test`. Discovery runs solely on `train`; candidate selection uses `validation` (`select_validation_candidate`, $\text{RMSE} \le 1.05 \times \text{RMSE}_{\text{best}}$); final reporting uses `test` alongside SymPy normalization (`src/cosmos/equations/normalization.py`).
