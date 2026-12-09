# Variable Selection Comparison

From `algebraic_aggregated.csv` and `track_a_overall.csv`:
- **Clean (`0` dummies):** All four algorithms achieved `1.0000` Variable F1.
- **Robust (`5` dummies, 10% noise, 10% missing):**
  - `PySR`: `1.0000` Variable F1.
  - `RandomForest`: `1.0000` Variable F1 (importance > 0.05).
  - `COSMOS`: `0.8687` Variable F1 (mutual-information screening).
  - `PolyLasso`: `0.3544` Variable F1 (CV Lasso retained spurious dummy polynomial terms, inflating complexity to `19.9143`).
