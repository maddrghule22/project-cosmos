# Phase 20 Computational Cost Report

From `results/phase_20/ablation/ablation_results.csv` and `results/phase_20/dimensional_analysis/dimensional_checks.csv`:
- **Dimensional analysis (`B1`):** `0.979 ms` mean per candidate.
- **Parameter constraints (`B2`):** `0.009 ms` mean per candidate.
- **Conservation check (`B3`):** `0.006 ms` mean per candidate.
- **Stability analysis (`B4`):** `2.470 ms` mean per candidate (symbolic differentiation).
- **Domain & numerical check (`B5`):** `6.482 ms` mean per candidate (`sympy.calculus.util` + `lambdify`).
- **Full combined validation (`B6_combined`):** `8.152 ms` mean per candidate — negligible compared to symbolic regression or ODE discovery runtime.
