# Generalization Comparison

- **Track A OOD Extrapolation:** `PySR` (`0.0000` median OOD RMSE) and `COSMOS` (`0.0028` median OOD RMSE) generalize accurately beyond the training domain, whereas `PolyLasso` (`0.8190`) and `RandomForest` (`23.7818`) fail.
- **Track B OOD & Long Horizon:** `COSMOS` achieved `0.0169` overall median OOD RMSE (`0.0093` on `long_horizon`) and `1.0000` recovery, outperforming `PySINDy` (`0.0237` OOD RMSE, `0.7333` recovery) and `SparsePolyODE` (`0.2021` OOD RMSE).
