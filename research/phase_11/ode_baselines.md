# ODE Baselines — PROJECT COSMOS (Phase 11)

Implemented in `src/cosmos/models/baselines/ode.py` (`SparseODEBaseline`) and `feature_library.py`:
- Estimates $\dot{X}$ via central finite differences (`np.gradient`) or Savitzky-Golay (`savgol_filter`), fits `Lasso`/`Ridge`/`OLS` on standardized degree-2 polynomial features, and **unscales coefficients back to original physical coordinates** before thresholding.
- Evaluates both **derivative prediction** and **forward trajectory integration** (`solve_ivp`) on held-out `trajectory_id == 4`.
- **Plot:** [ode_trajectory_comparison.png](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/results/phase_11/ode/plots/ode_trajectory_comparison.png).
