# Multi-Objective Selection (`candidate_selection.py` & `pareto.py`)

COSMOS selects candidates using three sequential layers:
1. **Layer 1 (Hard Validation Gates):** Filter out candidates with `hard_gates_passed=False` (dimensional contradiction, domain singularity, numerical overflow, or parameter violation).
2. **Layer 2 (Pareto Frontier):** Extract non-dominated candidates minimizing `(validation_rmse, complexity)`.
3. **Layer 3 (Evidence Ranking):** Normalize `log10(validation_rmse)` and `complexity` to `[0, 1]`, and select the candidate minimizing:
   $$\sqrt{e_{\text{norm}}^2 + c_{\text{norm}}^2} + \text{physics\_penalty} - 0.25 \cdot \text{stability\_score}$$
Using `log10(validation_rmse)` prevents exact equations from being outranked by inaccurate low-complexity surrogates when high-error constants expand the linear error range.
