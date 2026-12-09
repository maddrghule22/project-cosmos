# Data Quality & Validation Protocol — PROJECT COSMOS (Phase 08)

Every dataset must pass all 8 checks (verified automatically in `tests/data/`):

1. **Ground-Truth Validation:** Clean values match SymPy re-evaluation (`atol=1e-10`) or analytical/high-precision `solve_ivp` (`rtol=1e-9, atol=1e-9`).
2. **Finite-Value Validation:** No unexpected `NaN` or `Inf` in clean observations.
3. **Domain Validation:** Singularities and invalid domains (e.g., $x=-2$ in `A05`, $x<-3$ in `A08`) are excluded from sampling bounds.
4. **Unit Validation:** Physical units and dimensions are recorded in `equation.json` / `metadata.json`.
5. **Trajectory Validation:** Strictly increasing time stamps (`np.diff(t) > 0`) and `sol.success == True`.
6. **Metadata Validation:** Parameters, variables, units, and seeds are present.
7. **Reproducibility Validation:** Identical `seed` + `generation_config.yaml` reproduces byte-identical DataFrames.
8. **Leakage Validation:** ODEs are split by `trajectory_id` / initial condition, never by random time-point shuffling.
