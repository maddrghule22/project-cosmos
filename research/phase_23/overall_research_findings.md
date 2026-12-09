# Overall Research Findings

| Comparison Area | Classification | Evidence |
|---|---|---|
| Track B ODE Discovery (`COSMOS` vs `PySINDy`, `SparsePolyODE`) | **COSMOS advantage** | `1.0000` recovery vs `0.7333` (`PySINDy`) & `0.9667` (`SparsePolyODE`), lowest val/OOD RMSE (`0.0212` / `0.0169`), lowest complexity (`1.5500`). |
| Track A vs `PolyLasso` & `RandomForest` | **COSMOS advantage** | `0.4714` structural recovery vs `0.0000`, `0.0028` OOD RMSE vs `0.8190` / `23.7818`, `3.93` complexity vs `11.51` / `2000`. |
| Track A vs standalone `PySR` | **COSMOS limitation** | `PySR` achieved higher recovery (`0.5714` vs `0.4714`, $p=0.03381$), lower RMSE (`0.2286` vs `0.8809`), and lower runtime (`2.28s` vs `12.09s`), though `COSMOS` produced simpler expressions (`3.93` vs `5.96`, $p<10^{-5}$). |
| Robustness under 10% noise + 10% missing + 5 dummies | **Competitive** | `COSMOS` and `PySR` tied at `0.2000` structural recovery. |
