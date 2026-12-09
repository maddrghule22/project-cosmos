# Complexity Optimization Ablation (`A2` vs `C0`)

- **RQ22.2:** *Does complexity optimization reduce overfitting?*
- **Observed impact:** Disabling complexity selection (`A2`) significantly increased expression size from `4.9667` (`C0`) to `8.9333` ($\Delta = +3.9667$, $p < 10^{-5}$).
- **Important nuance:** On clean benchmarks (`E0_clean`), `A2` achieved `1.0000` numeric recovery and `0.0000` test/OOD RMSE, whereas `C0`'s Pareto-knee selection achieved `0.7333` recovery (`0.5155` test RMSE) because `C0` occasionally favored an overly simple surrogate on `A06`/`A07`.
- **Recommendation:** Complexity optimization is essential for parsimony (`-44%` equation size), but its knee penalty should be relaxed (e.g. tolerance-based selection when `val_rmse` is near zero) to avoid underfitting clean multivariable/mixed-operator laws.
