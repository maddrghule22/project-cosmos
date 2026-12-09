# Equation Normalization — PROJECT COSMOS (Phase 12)

Implemented in `src/cosmos/equations/normalization.py` (`normalize_equation`, `compare_equations`, `compare_equations_numeric`):
- **Why Both Symbolic & Numeric Equivalence Are Needed:**
  - `A04` ($e^{-0.5x}$) was discovered as `sqrt(1.0 / exp(x))` $\rightarrow$ `1.0*sqrt(exp(-x))`, which differs syntactically and has floating-point `1.0`, so `compare_equations_numeric` over the valid domain (`[0, 6]`) correctly confirms equivalence (`test_rmse = 2.61e-17`).
  - `A02` was discovered with `1.000000075` instead of `1`, also handled cleanly by tolerant domain-aware verification.
- **Domain Restriction Guardrail:** Numeric equivalence is evaluated strictly within each benchmark's valid domain (never across singularities or negative radicands).
