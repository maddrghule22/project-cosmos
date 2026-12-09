# Variable Dependency Report — PROJECT COSMOS (Phase 09)

**Source:** `05_variable_dependencies.ipynb` · [variable_dependencies.csv](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/results/phase_09/tables/variable_dependencies.csv) · [variable_correlation_heatmap.png](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/results/phase_09/figures/variable_correlation_heatmap.png)

## Empirical Proof of Nonlinear Screening Pitfall (`A06`: $y = x_1^2 + 2x_2$ + 5 Dummy Vars)

| Variable | True Role | Pearson $r$ | Spearman $\rho$ | Spearman $p$-value |
| --- | --- | --- | --- | --- |
| `x2` | **Active** ($2x_2$) | `0.8187` | `0.8236` | `0.0000` |
| `x1` | **Active** ($x_1^2$) | `-0.0769` | `-0.0677` | `0.1303` |
| `dummy_1` | Irrelevant | `0.0356` | `0.0397` | `0.3754` |
| `dummy_2` | Irrelevant | `-0.0941` | `-0.0934` | `0.0368` |
| `dummy_3..5` | Irrelevant | `0.0246..-0.0354` | `0.0190..-0.0350` | `0.43..0.67` |

**Key Takeaway:** Because $x_1^2$ is symmetric around $0$ on $[-3, 3]$, `x1` exhibits near-zero linear/monotonic correlation (`|r| = 0.0769`), appearing weaker than random `dummy_2` (`|r| = 0.0941`). COSMOS must **not** rely on Pearson/Spearman pre-filtering to prune variables; nonlinear/symbolic or tree-based importance is required.
