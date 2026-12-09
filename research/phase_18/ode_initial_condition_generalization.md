# ODE Initial-Condition Generalization (G07)

## 1. Experiment Setup
- **System:** Exponential decay $\frac{dx}{dt} = -0.5x$ with 2% Gaussian observation noise.
- **Training initial conditions:** $x_0 \in \{1.0, 2.0, 3.0\}$ over $t \in [0, 8]$.
- **Unseen OOD initial conditions:** $x_0 \in \{0.5, 4.0, 5.0\}$ over $t \in [0, 10]$.
- **Discovery method:** `WeakFormODEDiscovery(degree=2, threshold=0.05)`.

## 2. Observed Results (`results/phase_18/ode/initial_condition_metrics.csv`)
Across 5 seeds (`0..4`):
- **In-domain initial conditions:** median trajectory RMSE `0.001919` (max `0.005408`).
- **Unseen OOD initial conditions:** median trajectory RMSE `0.003677` (max `0.009013`).

## 3. Conclusion
Because `WeakFormODEDiscovery` recovers the governing vector field $\dot{x} \approx -0.5x$ rather than memorizing a single trajectory $x(t)$, it generalizes cleanly to unseen initial conditions both below ($x_0=0.5$) and above ($x_0=4, 5$) the training envelope.
