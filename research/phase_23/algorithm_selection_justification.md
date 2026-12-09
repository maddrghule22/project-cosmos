# Algorithm Selection Justification

- **Track A (Algebraic):**
  - `PySR` (`2.7.3`): Primary evolutionary symbolic regression baseline.
  - `PolyLasso` (`sklearn`): Interpretable sparse polynomial (`degree=3`, `LassoCV`) baseline.
  - `RandomForest` (`sklearn`): Non-symbolic predictive benchmark (`n_estimators=100`).
  - `AI_Feynman`: Marked `status="unsupported"` (`aifeynman` package not installed in `.venv`).
- **Track B (ODE):**
  - `PySINDy` (`2.1.0`): Primary finite-difference sparse ODE baseline (`STLSQ(0.1)` + `PolynomialLibrary(2)`).
  - `SparsePolyODE`: Simpler finite-difference + `Lasso(0.02)` baseline.
  - `NeuralODE`: Marked `status="unsupported"` (`torch` / `torchdiffeq` not installed in `.venv`).
