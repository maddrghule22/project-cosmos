# Stability Analysis (V06)

## 1. Scalar & Jacobian Stability (`src/cosmos/validation/stability.py`)
- `scalar_equilibrium_analysis` evaluates $f'(x^*)$ to classify scalar equilibria.
- `jacobian_stability_analysis` computes the symbolic Jacobian $J = \partial \mathbf{f} / \partial \mathbf{x}$ and evaluates its eigenvalues numerically at the equilibrium point.

## 2. Observed Results (`results/phase_20/stability/stability_checks.csv`)
| System | Equilibrium | Slope / Eigenvalue | Stability |
|---|---|---|---|
| `decay_x0` | `0` | `-0.5` | `locally asymptotically stable` |
| `growth_x0` | `0` | `0.5` | `unstable` |
| `double_well_0` | `0` | `1` | `unstable` |
| `double_well_1` | `1` | `-2` | `locally asymptotically stable` |
| `damped_oscillator_2d` | `(0, 0)` | `max_Re=-0.2000` | `locally asymptotically stable` |
