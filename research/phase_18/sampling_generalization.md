# Sampling Generalization (G09)

## 1. Experiment Setup
- `evaluate_sampling_generalization` fits `WeakFormODEDiscovery(degree=2, threshold=0.1)` on a single harmonic oscillator trajectory (`x0=1.0, v0=0.0`, 2% noise) across `n_train_points in {50, 100, 200, 400}` ($\Delta t \in [0.025, 0.204]$), and evaluates on a dense 400-point test trajectory from `(1.5, 0.0)`.

## 2. Observed Failure Mode (`results/phase_18/ode/sampling_generalization.csv`)
Across all four sampling counts (`50, 100, 200, 400`), single-trajectory training produced unstable nonlinear terms that diverged during integration (`trajectory_rmse` $\approx 3.42 \times 10^6$ to $5.27 \times 10^6$, `max_energy_drift` $\approx 1.25 \times 10^{14}$ to $2.23 \times 10^{14}$).

## 3. Root Cause
Unlike `G08` and `G10` (which trained on 3 diverse initial conditions `(1,0), (0,2), (1.5,-1)`), a single noisy trajectory traces only one ellipse in $(x, v)$ space. On a single level curve $E = \text{const}$, quadratic/linear combinations such as $x^2 + v^2/4$ are nearly collinear with a constant, causing STLSQ with `threshold=0.1` to admit spurious terms that blow up when integrated from a different amplitude `(1.5, 0.0)`.
