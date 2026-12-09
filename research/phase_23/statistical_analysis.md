# Statistical Analysis (`experiments/phase_23/results/tables/statistical_tests.csv`)

Paired t-tests (`n=70` pairs per comparator on Track A):

| Comparator | Metric | `COSMOS - Comp` | 95% CI | $p$-value |
|---|---|---|---|---|
| `PySR` | `rmse` | `+0.6523` | `0.3050` | `0.00008` |
| `PySR` | `structural_recovery` | `-0.1000` | `0.0905` | `0.03381` |
| `PySR` | `complexity` | `-2.0286` | `0.5682` | `0.00000` |
| `PySR` | `runtime_seconds` | `+9.8180` | `2.0489` | `0.00000` |
| `PolyLasso` | `structural_recovery` | `+0.4714` | `0.1178` | `0.00000` |
| `PolyLasso` | `variable_f1` | `+0.2572` | `0.0693` | `0.00000` |
| `RandomForest` | `structural_recovery` | `+0.4714` | `0.1178` | `0.00000` |
| `RandomForest` | `complexity` | `-1996.0714` | `0.4657` | `0.00000` |
