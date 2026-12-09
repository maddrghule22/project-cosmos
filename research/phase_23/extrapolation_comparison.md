# Extrapolation Comparison (`ood_generalization_comparison.png`)

From `track_a_overall.csv` (median OOD RMSE across `A01`–`A07` & `FEYNMAN_KE`):
- `PySR`: **`0.0000`**
- `COSMOS`: **`0.0028`** (clean median `0.0000`, robust median `0.3679`)
- `PolyLasso`: `0.8190`
- `RandomForest`: `23.7818`

Symbolic methods (`PySR`, `COSMOS`) generalize orders of magnitude better than `PolyLasso` and `RandomForest` on unseen domains.
