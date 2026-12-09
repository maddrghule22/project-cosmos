# Identifiability Analysis — PROJECT COSMOS (Phase 15)

1. **MNAR Censoring:** When high values are systematically missing (`mnar_missingness`), mean imputation biases the distribution and destroys identifiability (`clean_test_rmse = 14.712`).
2. **Block Outages:** Long contiguous gaps in oscillating ODEs (`O03`) can span an entire half-period, making linear interpolation invalid and requiring multi-trajectory / weak-form integration.
3. **Observed-Subset Advantage:** When missingness is `MCAR`/`MAR` on low-noise data, fitting PySR strictly on observed rows (`I01_observed_only`) avoids imputation bias entirely.
