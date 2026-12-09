# Missing-Data Comparison (`robust_n10_d5`)

Under 10% missing target observations combined with 10% noise and 5 irrelevant variables (`algebraic_aggregated.csv`):
- `COSMOS` achieved `0.3679` median OOD RMSE (`0.2000` recovery, `3.5714` complexity), outperforming `PolyLasso` (`1.0470` OOD RMSE, `0.0000` recovery) and `RandomForest` (`24.2190` OOD RMSE, `0.0000` recovery), while `PySR` achieved `0.0537` median OOD RMSE (`0.2000` recovery, `5.4857` complexity).
