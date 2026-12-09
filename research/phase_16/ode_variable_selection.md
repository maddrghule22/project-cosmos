# ODE Variable Selection — PROJECT COSMOS (Phase 16)

**Table:** [selected_state_variables.csv](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/results/phase_16/ode/selected_state_variables.csv)

On `O01` and `O03` (`5%` noise + `z1, z2` random sensors + `z3` correlated proxy):
- `WeakFormODEDiscovery` achieved **`Recall = 1.0`** on both systems (never missing true states `x` or `v`).
- Correlated proxy `z3` caused false discoveries (`Precision = 0.383` on `O01`, `0.500` on `O03`, `F1 = 0.547–0.667`).
