# Algebraic Generator Specification — PROJECT COSMOS (Phase 10)

Implemented in `src/cosmos/generators/algebraic.py` and `sampling.py`:
- Supports 8 core families (`A01`–`A08`): linear, polynomial, trigonometric, exponential, rational, multivariable, mixed polynomial-trig, and domain-restricted radical.
- Samples inputs uniformly or on a grid over validated domain bounds (rejecting invalid ranges/non-finite outputs).
- Saves `y_true` in `ground_truth.csv` separately from `y_observed`, `observed_mask`, irrelevant variables (`z1, z2, ...`), and `split` in `observations.csv`.
