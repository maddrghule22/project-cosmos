# Algebraic Comparison Results (`experiments/phase_23/results/tables/track_a_overall.csv`)

Across `n=70` runs per algorithm (`7` benchmarks $\times$ `2` conditions $\times$ `5` seeds):

| Algorithm | Mean RMSE | Median OOD RMSE | Structural Recovery | Variable F1 | Mean Complexity | Mean Runtime (s) | Peak Mem (MB) |
|---|---|---|---|---|---|---|---|
| `COSMOS` | `0.8809` | `0.0028` | `0.4714` | `0.9344` | **`3.9286`** | `12.0937` | `1.3573` |
| `PySR` | **`0.2286`** | **`0.0000`** | **`0.5714`** | **`1.0000`** | `5.9571` | `2.2757` | `0.3056` |
| `PolyLasso` | `0.2323` | `0.8190` | `0.0000` | `0.6772` | `11.5143` | **`0.8008`** | `0.3599` |
| `RandomForest` | `0.4300` | `23.7818` | `0.0000` | `1.0000` | `2000.0000` | `2.1416` | **`0.2469`** |

- **COSMOS Advantage vs `PolyLasso` & `RandomForest`:** `0.4714` structural recovery vs `0.0000`, `0.0028` median OOD RMSE vs `0.8190` / `23.7818`, and `3.9286` complexity vs `11.5143` / `2000.0`.
- **COSMOS Limitation vs `PySR`:** Standalone `PySR` outperformed `COSMOS` on clean recovery (`0.9429` vs `0.7429`) and RMSE (`0.2286` vs `0.8809`) because `COSMOS` used a smaller 60% train split and an overly aggressive Pareto-knee complexity penalty.
