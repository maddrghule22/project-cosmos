# Physical Constraint Validation — PROJECT COSMOS (Phase 13)

Implemented in [constraints.py](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/src/cosmos/validation/constraints.py) and [physical.py](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/src/cosmos/validation/physical.py):
- `validate_parameter_constraints` evaluates `positive`, `nonnegative`, and `nonzero` rules and explicitly reports missing parameters as `unknown` (never `passed`).
- `interpret_and_validate_equation` strictly separates `mathematical_validity`, `dimensional_validity`, and `physical_plausibility` so an equation like $\dot{x} = -kx$ with $k < 0$ is flagged as violating a decay-prior without falsely claiming mathematical invalidity.
