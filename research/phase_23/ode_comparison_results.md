# ODE Comparison Results (`experiments/phase_23/results/tables/track_b_overall.csv`)

Across `n=60` runs per algorithm (`O01`, `O03`, `O04`, `O05` $\times$ `clean`, `noise_5pct`, `long_horizon` $\times$ `5` seeds):

| Algorithm | Median Val RMSE | Median OOD RMSE | Recovery Rate | Mean Complexity | Mean Runtime (s) | Peak Mem (MB) |
|---|---|---|---|---|---|---|
| **`COSMOS`** | **`0.0212`** | **`0.0169`** | **`1.0000`** | **`1.5500`** | `1.8566` | `0.2526` |
| `PySINDy` | `0.0239` | `0.0237` | `0.7333` | `1.7167` | `0.0564` | `0.1588` |
| `SparsePolyODE` | `0.2435` | `0.2021` | `0.9667` | `2.3667` | **`0.0252`** | **`0.0926`** |

- **COSMOS Advantage:** Weak-form integral discovery + multi-threshold selection achieved **`100%` (`60/60`) recovery** across clean, 5% noise, and long-horizon regimes, outperforming `PySINDy` (`73.3%`, `0.7333`) and `SparsePolyODE` (`96.7%`, `0.9667`) with lower RMSE and sparser equations (`1.5500` active terms).
