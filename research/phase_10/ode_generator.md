# ODE Generator Specification — PROJECT COSMOS (Phase 10)

Implemented in `src/cosmos/generators/ode.py`, `oscillators.py`, `mechanics.py`, and `growth_models.py`:
- Simulates `O01`–`O06` using `scipy.integrate.solve_ivp` (`DOP853`, `rtol=1e-9, atol=1e-11`) across multiple initial conditions (5 trajectories $\times$ 500 points in config-driven runs).
- Preserves both the **original higher-order equation** (e.g., $\ddot{x} = -\omega^2 x$) and the **first-order system** ($\dot{x}=v, \dot{v}=-\omega^2 x$) in `equation.json`.
- Keeps `ground_truth.csv` (`*_true`) strictly separate from noisy/masked `*_observed` columns, and splits strictly by `trajectory_id` (`60% / 20% / 20%`).
