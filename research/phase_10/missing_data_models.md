# Missing Data Models — PROJECT COSMOS (Phase 10)

Implemented in `src/cosmos/generators/missingness.py`:
1. **Random Missingness (MCAR):** Independent Bernoulli masking (`observed_mask`), replacing masked entries with `np.nan` while preserving clean `ground_truth.csv`.
2. **Block Missingness:** Contiguous block masking (`block_length` configurable) to simulate sensor dropouts in time series or tabular experiments.
