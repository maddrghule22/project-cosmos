# Parameter Generalization (G10)

## 1. Experiment Setup
- `WeakFormODEDiscovery(degree=2, threshold=0.1)` is fitted on harmonic oscillator trajectories generated at `train_omega = 2.0` (2% noise).
- The discovered fixed-coefficient ODE is then simulated against reference trajectories generated at `test_omega in {1.0, 2.0, 3.0}`.

## 2. Observed Results (`results/phase_18/ode/parameter_generalization.csv`)
| `test_omega` | Median Trajectory RMSE | Median Max Energy Drift |
|---|---|---|
| 1.0 | 1.70042 | 2.16300 |
| 2.0 (matched) | 0.02275 | 0.01225 |
| 3.0 | 2.41410 | 3.59680 |

## 3. Scientific Limitation
A standard ODE discovery model learns fixed numerical coefficients (e.g. $\dot{v} = -4.0 x$) and therefore **cannot** generalize when a physical parameter $\omega$ changes unless $\omega$ is explicitly included as an observed input/bifurcation parameter during discovery.
