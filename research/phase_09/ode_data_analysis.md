# ODE Data Analysis — PROJECT COSMOS (Phase 09)

**Source:** `06_ode_trajectory_analysis.ipynb`, `07_phase_space_analysis.ipynb` · [ode_statistics.csv](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/results/phase_09/tables/ode_statistics.csv) · [ode_trajectories_all.png](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/results/phase_09/figures/ode_trajectories_all.png) · [ode_phase_portraits.png](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/results/phase_09/figures/ode_phase_portraits.png)

## Key Findings Across `O01`–`O06`

- **Sampling & Completeness:** Each system has `5` independent initial-condition trajectories $\times$ `200` points over $t \in [0, 10]\,\text{s}$ ($\Delta t = 0.05025\,\text{s}$), with `0` missing values and `0` duplicate timestamps.
- **Phase Portraits & Equilibria:**
  - `O03` (Simple Harmonic Oscillator) forms closed elliptical orbits in $(x, v)$ with maximum relative mechanical energy drift `1.41e-08` (mean `1.20e-08`) under `RK45` (`rtol=1e-9, atol=1e-9`).
  - `O04` (Damped Harmonic Oscillator) spirals inward toward the stable equilibrium $(0, 0)$ (mean radius contracting from `2.1189` to `0.1548`, ratio `0.0731`).
  - `O05` (Logistic Growth) approaches $K=10.0$ from both below ($x_0 \in \{0.5, 1.0, 2.0\}$) and above ($x_0 \in \{12.0, 15.0\}$), covering both sides of the stable equilibrium.
  - `O06` (Coupled Linear System) exhibits coupled decaying spiral trajectories in $(x_1, x_2)$.
