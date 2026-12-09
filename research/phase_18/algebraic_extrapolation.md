# Algebraic Extrapolation Results (G01–G04, G13)

## 1. Summary Table (Median RMSE across 5 Seeds)
From `results/phase_18/algebraic/extrapolation_metrics.csv`:

| Benchmark | Model | ID RMSE | OOD RMSE | Generalization Gap |
|-----------|-------|---------|----------|--------------------|
| Polynomial | LinearRegression | 2.39325 | 25.93635 | 23.71925 |
| Polynomial | PolyDeg3 | 0.00000 | 0.00000 | 0.00000 |
| Polynomial | RandomForest | 0.05010 | 22.04111 | 21.99436 |
| Polynomial | SVR_RBF | 0.08644 | 24.55407 | 24.45950 |
| Polynomial | **PySR** | **0.00000** | **0.00000** | **0.00000** |
| Trigonometric | PolyDeg3 | 0.06527 | 72.72025 | 72.65364 |
| Trigonometric | RandomForest | 0.01248 | 0.73429 | 0.72156 |
| Trigonometric | SVR_RBF | 0.07335 | 0.66902 | 0.59595 |
| Trigonometric | **PySR** | **0.00000** | **0.00000** | **0.00000** |
| Exponential | PolyDeg3 | 0.00048 | 0.34548 | 0.34497 |
| Exponential | RandomForest | 0.00227 | 0.62074 | 0.61790 |
| Exponential | SVR_RBF | 0.07274 | 0.88334 | 0.81060 |
| Exponential | **PySR** | **0.00000** | **0.00000** | **0.00000** |
| Rational | RandomForest | 0.00370 | 0.13624 | 0.13270 |
| Rational | SVR_RBF | 0.07991 | 0.38304 | 0.30313 |
| Rational | PySR | 0.10332 | 3.30445 | 3.20113 |

## 2. Key Conclusions
- **Symbolic recovery enables exact extrapolation:** PySR achieved `0.00000` OOD RMSE on Polynomial (`5/5` numeric recovery), Trigonometric (`5/5` exact symbolic), Exponential (`5/5` numeric recovery), and the unseen family $x\sin(x)$ (`5/5` numeric recovery in `G13`).
- **Black-box ML cannot extrapolate:** Random Forest and SVR achieve low in-domain error (`0.002`–`0.086`) but collapse outside the training range.
- **Rational failure case:** Under a 20-iteration budget, PySR approximated $1/(x^2+1)$ with a polynomial surrogate (`3.30445` OOD RMSE, `0/5` recovery).

See `results/phase_18/plots/in_domain_vs_ood.png` and `results/phase_18/plots/generalization_gap.png`.
