# Scientific Validation Integration

`pipeline.py` integrates `PhysicsValidationEngine` directly into both tracks:
- **Track A:** Checks dimensional consistency (when `symbol_dims` is supplied), parameter constraints, symbolic domain validity (`NotImplementedError` safely falls back to grid numerical checks), and numerical stability over `domain_range`.
- **Track B:** Evaluates mechanical energy conservation over simulated validation trajectories (`oscillator_energy` + `check_conservation`) and flags energy-drifting fits with `Warning`.
