# Final Statistical Analysis

All paired t-tests and 95% confidence intervals are preserved in:
- `results/final_release/ablations/statistical_tests.csv` (`n=30` matched pairs per variant vs `C0`)
- `results/final_release/benchmarks/statistical_tests.csv` (`n=70` matched pairs per comparator vs `COSMOS`)
Key significant effects ($\alpha=0.05$): Variable F1 loss on `A1` ($p=0.00009$), recovery collapse on `A3` ($p=0.00013$), complexity reduction vs `A2` and `PySR` ($p<10^{-5}$), and structural recovery advantage over `PolyLasso`/`RandomForest` ($p<10^{-5}$).
