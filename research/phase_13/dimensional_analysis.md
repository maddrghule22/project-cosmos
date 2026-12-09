# Dimensional Analysis — PROJECT COSMOS (Phase 13)

Implemented in [dimensions.py](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/src/cosmos/validation/dimensions.py):
- `Dimension(mass, length, time)` supports multiplication, division, and integer/divisible powers.
- `propagate_dimensions` recursively propagates dimensions through SymPy ASTs, enforcing identical dimensions for `Add`/`Sub` and dimensionless arguments for `sin, cos, tan, exp, log`.
- Verified: $F = ma$ passes (`[1, 1, -2]`), while $F = m + a$ is rejected (`Incompatible dimensions`).
