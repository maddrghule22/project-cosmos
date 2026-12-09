# Validation Scoring Design

## 1. Why Weighted Averages Alone Fail
A naive weighted sum $S(E) = w_d S_d + w_c S_c + w_s S_s + w_m S_m$ can allow a dimensionally invalid equation ($S_d = 0$) to pass if its other subscores are `1.0`.

## 2. Two-Stage Design (`src/cosmos/validation/validation_engine.py`)
1. **Stage A (Hard Gates):** Any definite dimensional mismatch, domain singularity/NaN/overflow on the required interval, or violated parameter constraint sets `hard_gates_passed = False` and forces `status = "Fail"`.
2. **Stage B (Scientific Evidence):** Soft checks (conservation drift tolerance, equilibrium stability) produce `status = "Warning"` when violated without a hard contradiction, and `status = "Pass"` when all checks succeed.

Unspecified checks are omitted cleanly rather than penalized, preventing false rejections when a conservation law does not apply.
