# Domain Coverage Report — PROJECT COSMOS (Phase 09)

**Source:** `03_domain_coverage.ipynb` · [domain_coverage.csv](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/results/phase_09/tables/domain_coverage.csv) · [domain_coverage_histograms.png](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/results/phase_09/figures/domain_coverage_histograms.png)

## Findings

- **Uniformity Across 20 Bins:** All 8 algebraic benchmarks (`A01`–`A08`) have **`0` empty bins** out of 20, with bin counts between `16` and `44` (`bin_cv = 0.191–0.2517`), confirming full domain coverage without sampling gaps.
- **Singularity & Domain Boundary Safety:** `A05` ($1/(x+2)$) is bounded to `[-1.5, 5.0]` (safely away from the pole at $x=-2$); `A08` ($\sqrt{x+3}$) is bounded to `[-2.5, 6.0]` (strictly $x > -3$).
- **Narrow-Domain Identifiability Check:** Comparing $\sin(x)$ vs. $x$ on `[-0.1, 0.1]` yields `RMSE = 0.000065`, whereas on `[-6.28, 6.28]` it rises to `RMSE = 3.9857` — confirming why full-domain and OOD coverage are mandatory.
