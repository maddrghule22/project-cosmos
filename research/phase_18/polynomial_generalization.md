# Polynomial Generalization (G01 & G06)

## 1. Extrapolation on $y = 2x^2 + 3x + 1$
- **Training domain:** $[-2, 2]$; **OOD domain:** $[-5, -2) \cup (2, 5]$.
- **PySR & PolyDeg3:** Both recover the exact quadratic structure (`0.00000` ID RMSE, `0.00000` OOD RMSE; PySR achieved `4/5` exact symbolic and `5/5` numeric equivalence across seeds `0..4`).
- **Random Forest & SVR_RBF:** Achieve `0.05010` and `0.08644` ID RMSE respectively, but suffer `22.04111` and `24.55407` OOD RMSE because tree leaves clamp at boundary values and RBF kernels decay to the bias term outside $[-2, 2]$.

## 2. Sample Efficiency (`G06`, 2% Noise)
From `results/phase_18/algebraic/predictions/sample_efficiency.csv`:
- Increasing `n_train` from `25` to `300` improves `PolyDeg3` OOD RMSE from `0.3974` to `0.1463`.
- Over the same range, `RandomForest` OOD RMSE barely changes (`23.9683` to `22.9056`), confirming that more in-domain samples cannot fix structural inability to extrapolate.
