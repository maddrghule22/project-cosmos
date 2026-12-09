# Domain Validation — PROJECT COSMOS (Phase 13)

Implemented in [domains.py](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/src/cosmos/validation/domains.py):
- Evaluates symbolic expressions across target 1D or multivariable domains, detecting division-by-zero, negative square-root/log arguments, complex values, and overflows (`NaN`/`Inf`).
- Verified by detecting the singularity in `1 / (x - 1)` on `[0.0, 2.0]`.
