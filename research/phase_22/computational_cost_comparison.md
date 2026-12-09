# Computational Cost Comparison

From `variant_comparison_algebraic.csv` and `variant_comparison_ode.csv`:
- **Track A (`C0`):** `3.2531 s` mean per run.
  - Removing multi-seed uncertainty (`A3`) saves `2.0493 s` (`1.2038 s` mean, $p = 0.00243$) because only 1 PySR search runs instead of 2, but destroys recovery (`0.4333 -> 0.0333`).
  - Removing physics validation (`A4`) saves `0.9393 s` (`2.3138 s` mean) due to SymPy domain checks.
- **Track B (`C0`):** `0.8530 s` mean per run vs `0.2545 s` for `A5` (which skips post-hoc OOD trajectory integration).

See `experiments/phase_22/results/plots/runtime_comparison.png`.
