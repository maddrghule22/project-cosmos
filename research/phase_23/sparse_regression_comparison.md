# Sparse Regression Comparison (`COSMOS` vs `SINDy_STLSQ`, `SINDy_SR3`, `SINDy_Lasso`)

From `experiments/phase_23/results/tables/sindy_optimizers_comparison.csv` across `O01`, `O03`, `O04`, `O05`, `O06` (5% noise, 5 seeds):

| Algorithm | Median Val RMSE | Median Complexity | Median Runtime (s) |
|---|---|---|---|
| **`COSMOS` (Weak-Form)** | **`0.0549`** | **`2.0`** | `0.4020` |
| `SINDy_STLSQ` | `0.0735` | `2.0` | `0.0136` |
| `SINDy_SR3` | `0.1321` | `3.0` | `0.0088` |
| `SINDy_Lasso` | `0.2959` | `3.0` | **`0.0071`** |

`COSMOS`'s integral weak formulation outperforms all three finite-difference SINDy optimizers (`STLSQ`, `SR3`, `Lasso`) on noisy trajectory accuracy while maintaining minimal sparsity (`2.0` terms).
