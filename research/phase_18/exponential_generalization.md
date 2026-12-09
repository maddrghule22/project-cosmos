# Exponential Generalization (G03)

## 1. Benchmark Setup
- **True equation:** $y = e^{-0.5x}$.
- **Training domain:** $[0, 3]$; **OOD domain:** $[-2, 0) \cup (3, 8]$ (testing both decay for $x > 3$ and rapid growth for $x < 0$).

## 2. Observed Results (`results/phase_18/algebraic/extrapolation_metrics.csv`)
- **PySR:** `0.00000` ID RMSE, `0.00000` OOD RMSE (`5/5` numeric recovery, `1/5` exact symbolic).
- **PolyDeg3:** `0.00048` ID RMSE, `0.34548` OOD RMSE (polynomial divergence outside $[0, 3]$).
- **RandomForest:** `0.00227` ID RMSE, `0.62074` OOD RMSE.
- **LinearRegression:** `0.04203` ID RMSE, `0.64766` OOD RMSE.
- **SVR_RBF:** `0.07274` ID RMSE, `0.88334` OOD RMSE.

## 3. Takeaway
Only symbolic discovery captures the exponential law across both the decaying tail $x \in (3, 8]$ and the growing negative regime $x \in [-2, 0)$.
