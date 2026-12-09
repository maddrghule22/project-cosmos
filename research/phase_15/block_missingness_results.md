# Block Missingness Results — PROJECT COSMOS (Phase 15)

At `20%` contiguous block missingness on `A02`:
- `observed_only` preserved exact recovery (`clean_test_rmse = 9.93e-8`).
- `mean_imputed` distorted the missing block into a flat horizontal shelf (`clean_test_rmse = 3.047`), preventing polynomial recovery.
