# Pareto Analysis — PROJECT COSMOS (Phase 12)

**Plot:** [A02_pareto_front.png](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/results/phase_12/plots/A02_pareto_front.png) · **Module:** `src/cosmos/discovery/algebraic/pareto.py`

- `extract_pareto_front` filters dominated candidates using **validation RMSE** (never test RMSE).
- On `A02`, `select_validation_candidate(..., tolerance=1.05)` balances validation error against expression complexity, avoiding bloated high-complexity trees when a simpler candidate achieves near-identical validation RMSE.
