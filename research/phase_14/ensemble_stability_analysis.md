# Ensemble Stability Analysis — PROJECT COSMOS (Phase 14)

**Table:** [O03_ensemble_10pct.csv](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/results/phase_14/coefficient_stability/O03_ensemble_10pct.csv)

Across 5 random seeds on `O03` ($\dot{x} = v, \dot{v} = -4.0x$) at **10% Gaussian noise** using `WeakFormODEDiscovery`:
- **True terms:**
  - $\dot{x} \leftarrow v$: `inclusion_prob = 1.0`, `mean = 1.0015 ± 0.0084`
  - $\dot{v} \leftarrow x$: `inclusion_prob = 1.0`, `mean = -3.9915 ± 0.0314`
- **Spurious noise term (`x v`):** `inclusion_prob = 0.2` (`-0.0310 ± 0.0621`) in $\dot{x}$ and `0.4` (`-0.0101 ± 0.1269`) in $\dot{v}$.
- **All other terms (`1`, `x^2`, `v^2`):** `inclusion_prob = 0.0`.

Ensemble inclusion probabilities (`1.0` vs `<= 0.4`) cleanly separate true governing dynamics from noise artifacts.
