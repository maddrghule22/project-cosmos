# Derivative Estimation Analysis — PROJECT COSMOS (Phase 14)

**Table:** [derivative_methods.csv](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/results/phase_14/derivative_analysis/derivative_methods.csv) · **Plot:** [ode_derivative_methods.png](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/results/phase_14/robustness_plots/ode_derivative_methods.png)

On `O01` ($\dot{x} = -0.5x$, $N=500$, 5-seed mean):
- **Finite Difference (`np.gradient`):** RMSE grows linearly from `0.00011` (`0%`) to `0.8667` (`10%`), `1.7334` (`20%`), and `2.6001` (`30%`).
- **Savitzky-Golay (`window=21`):** Reduces derivative RMSE by ~8× (`0.1091` at `10%`, `0.3273` at `30%`).
- **Smoothing Spline:** Sensitive to smoothing factor `s` — performs well at `10%` (`0.0094`) but overfits at `20%–30%` (`2.599–4.082`).
- **Weak-Form Integral Estimator:** Recovers $k=0.5$ with error `0.0085` at `10%` and `0.0256` at `30%` without pointwise differentiation.
