# Long-Horizon ODE Validation & Energy Conservation (G08)

## 1. Experiment Setup
- **System:** Harmonic oscillator $\dot{x} = v$, $\dot{v} = -\omega^2 x$ with $\omega = 2.0$ and 2% observation noise.
- **Training:** 3 trajectories over $t \in [0, 10]$ using `WeakFormODEDiscovery(degree=2, threshold=0.1)`.
- **Evaluation:** Unseen initial state $(x_0=1.2, v_0=0.5)$ integrated over $t \in [0, 10]$ (in-horizon), $[0, 20]$, and $[0, 30]$ (3x training horizon).
- **Conserved quantity:** $E(t) = \frac{1}{2}v(t)^2 + \frac{1}{2}\omega^2 x(t)^2$.

## 2. Observed Results (`results/phase_18/ode/long_horizon_metrics.csv`)
| Horizon $t_{\text{end}}$ | Median Trajectory RMSE | Median Max Energy Drift $|\Delta E|$ |
|---|---|---|
| 10.0 (in-horizon) | 0.02275 | 0.01225 |
| 20.0 (2x horizon) | 0.04411 | 0.01225 |
| 30.0 (3x horizon) | 0.06703 | 0.01225 |

## 3. Interpretation
- Trajectory RMSE grows linearly with horizon (`0.02275 -> 0.04411 -> 0.06703`) due to minor frequency estimation error ($\hat{\omega} \approx \omega + \delta\omega$) causing gradual phase shift.
- Crucially, `max_energy_drift` remains bounded at `0.01225` across all 30 seconds, confirming that the discovered linear oscillator does not suffer secular energy blow-up or artificial damping.

See `results/phase_18/plots/long_horizon_trajectories.png` and `results/phase_18/plots/energy_conservation.png`.
