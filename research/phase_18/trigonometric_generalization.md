# Trigonometric Generalization (G02)

## 1. Periodic Extrapolation on $y = \sin(x)$
- **Training domain:** $[-\pi, \pi]$ (one full period); **OOD domain:** $[-4\pi, -\pi) \cup (\pi, 4\pi]$.
- **PySR:** Recovered $\sin(x)$ with `5/5` exact symbolic equivalence across all 5 seeds (`0.00000` ID RMSE, `0.00000` OOD RMSE).
- **PolyDeg3:** Achieved `0.06527` ID RMSE via a cubic Taylor-like fit on $[-\pi, \pi]$, but exploded to `72.72025` OOD RMSE on $[-4\pi, 4\pi]$.
- **RandomForest & SVR_RBF:** Achieved `0.01248` and `0.07335` ID RMSE, but failed to capture periodicity (`0.73429` and `0.66902` OOD RMSE).

See `results/phase_18/plots/extrapolation_error.png` and `results/phase_18/algebraic/predictions/trig_predictions.csv`.
