# Search Space Ablation — PROJECT COSMOS (Phase 12)

**Table:** [search_space_ablation.csv](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/results/phase_12/metrics/search_space_ablation.csv)

- **On `A02` ($2x^2 + 3x + 1$):** All 6 search spaces (`S01_arithmetic` through `S06_all`) recovered the quadratic (`test_rmse <= 3.49e-07`), since `+` and `*` suffice to express $x^2$.
- **On `A03` ($\sin(x)$):** Only `S03_trigonometric` and `S06_all` (which include `sin`) recovered `sin(x)` (`test_rmse = 0.0`, `complexity = 2`). Without `sin`, `S01/S02/S04/S05` fell back to polynomial/radical approximations (`test_rmse = 0.441–0.633`, `equiv = False`).
- **Runtime:** Individual search-space runs completed in `0.69s–4.10s` after Julia JIT warmup.
