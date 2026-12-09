# Structural Recovery Results — PROJECT COSMOS (Phase 14)

- On clean `A02` (`0%` noise), PySR achieved `SRR = 1.0` (`5/5` seeds, `test_rmse = 1.78e-07`).
- Under `1%–30%` noise, strict `1e-3`-tolerance structural recovery dropped to `0.0` as PySR preferred lower-complexity completed-square approximations (`complexity = 6.0–6.8` vs `13.8` clean), confirming the gap between low `test_rmse` (`0.0445` at `1%`) and exact symbolic recovery.
