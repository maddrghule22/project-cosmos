# Equation Representation — PROJECT COSMOS (Phase 13)

Implemented in [representation.py](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/src/cosmos/equations/representation.py) via `EquationRepresentation`:
- Unifies algebraic and ODE equations under a single dataclass (`equation_id`, `expression`, `variables`, `constants`, `operators`, `equation_type`, `domain_restrictions`, `metadata`).
- Preserves ODE-specific structure (`state_variables`, `independent_variable`, `derivative_order`, `initial_conditions`, `parameters`, `is_system`) without flattening differential equations into plain algebraic strings.
