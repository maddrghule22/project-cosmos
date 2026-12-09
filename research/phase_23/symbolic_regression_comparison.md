# Symbolic Regression Comparison (`COSMOS` vs `PySR`)

From `track_a_overall.csv` (`n=70` paired runs):
- `PySR` achieved higher structural recovery (`0.5714` vs `0.4714`, $p=0.03381$), lower RMSE (`0.2286` vs `0.8809`, $p=0.00008$), and lower runtime (`2.2757 s` vs `12.0937 s`).
- `COSMOS` achieved significantly lower expression complexity (`3.9286` vs `5.9571`, $p < 10^{-5}$) and matched `PySR` (`0.2000` recovery) under `robust_n10_d5`, while attaching multi-seed stability and domain/numerical validation.
