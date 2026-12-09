# Phase 21 Experiment Protocol

`experiments/phase_21/run_phase21.py` evaluates both tracks across 5 independent seeds (`0..4`):
- **Track A (Algebraic):** $y = 2x^2 + 3x + 1$ with 5% Gaussian noise and 2 irrelevant variables (`dummy_1`, `dummy_2`), evaluated on untouched in-domain test and OOD `[5, 8]` splits.
- **Track B (ODE):** Harmonic oscillator ($\dot{x}=v, \dot{v}=-4x$) with 5% noise across 3 trajectories (`(1,0), (0,2), (1.5,-1)`), evaluated on unseen OOD initial condition `(1.2, 0.5)`.
- **Measured metrics:** complexity, validation/test/OOD RMSE, structural score, variable-selection F1, stability score, physical status, and wall-clock runtime.
