# Statistical Significance Analysis (`experiments/phase_22/results/tables/statistical_comparisons.csv`)

Paired t-tests (`n=30` matched benchmark $\times$ condition $\times$ seed pairs) against `C0`:

| Variant | Metric | $\Delta$ vs `C0` | 95% CI Half-Width | $p$-value | Significant ($\alpha=0.05$)? |
|---|---|---|---|---|---|
| `A1` | `variable_f1` | `-0.2498` | `0.1073` | `0.00009` | **Yes** |
| `A2` | `complexity` | `+3.9667` | `1.1257` | `0.00000` | **Yes** |
| `A2` | `test_rmse` | `-0.5199` | `0.4641` | `0.03627` | **Yes** |
| `A3` | `complexity` | `-1.3000` | `0.6721` | `0.00070` | **Yes** |
| `A3` | `numeric_equivalent` | `-0.4000` | `0.1783` | `0.00013` | **Yes** |
| `A3` | `runtime_sec` | `-2.0493` | `1.2096` | `0.00243` | **Yes** |
| `A4` / `A5` | all accuracy/recovery | `0.0000` | `0.0000` | `1.00000` | No |
