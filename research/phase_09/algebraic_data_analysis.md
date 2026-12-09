# Algebraic Data Analysis — PROJECT COSMOS (Phase 09)

**Source:** `02_algebraic_statistics.ipynb` · [algebraic_statistics.csv](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/results/phase_09/tables/algebraic_statistics.csv) · [algebraic_distributions.png](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/results/phase_09/figures/algebraic_distributions.png)

## Summary of `A01`–`A08` (500 Samples Each)

- **Completeness:** `0` missing values, `0` infinite values, and `0` duplicate rows across all 8 baseline synthetic datasets.
- **Target Dynamic Ranges:** Span from narrow bounded targets (`A03`: `[-1.00, 1.00]`, `std=0.721`; `A04`: `[0.050, 0.984]`, `std=0.256`) to wide polynomial ranges (`A02`: `[-0.125, 65.794]`, `std=16.315`).
- **Implication:** Because noise scales with $\sigma s_y$, datasets with small $s_y$ (`A04`, `A05`) and those with sharp local curvature (`A05` near $x=-1.5$, `A08` near $x=-2.5$) require careful normalization and OOD testing.
