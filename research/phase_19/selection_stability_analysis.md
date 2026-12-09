# Selection Stability Analysis (`U02`, `U05`, `U11`)

From `results/phase_19/stability/multi_seed_stability.csv` (5 seeds across `0%`, `5%`, `20%` noise on $2x^2+3x+1$):
- At the exact SymPy string level, small floating-point variations (e.g. `(x + 0.99999994)*(2*x + 1.0)` vs `1.9739*(x + 0.7519)**2`) produced `unique_structures = 5` and `selection_frequency = 0.2`.
- Meanwhile, term-level `term_selection_frequency` tracked `x` (`1.0` across all noise levels) and `x^2` (`0.4` at 0% noise, `0.2` at 5% noise).

See `results/phase_19/plots/structural_stability.png`.
