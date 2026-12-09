# Weak-Form ODE Discovery — PROJECT COSMOS (Phase 14)

**Modules:** [weak_form.py](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/src/cosmos/discovery/ode/weak_form.py) · [ode_noise_comparison.csv](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/results/phase_14/ode/ode_noise_comparison.csv) · **Plot:** [ode_weak_vs_fd_trajectory.png](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/results/phase_14/robustness_plots/ode_weak_vs_fd_trajectory.png)

- **Single-Interval Estimator (`estimate_decay_constant_weak`):** Recovers $k=0.5$ on `O01` within `4e-6` (`0%` noise) and `0.0256` (`30%` noise).
- **Multi-Interval Candidate Library (`WeakFormODEDiscovery`):** Integrates candidate library columns $\Theta(X)$ over sliding sub-intervals $[t_a, t_b]$ against $X(t_b) - X(t_a)$ and solves via STLSQ.
- **Comparison (`O01, O03, O04, O05`):** Avoids spline blow-up at `20%` noise (`spline_stlsq` blew up to `traj_rmse = 97,611.23` vs `weak_form_stlsq = 0.4818`).
