# Physical Validity Comparison

Only `COSMOS` attaches `PhysicsValidationEngine` checks (domain singularities, numerical overflow, and mechanical energy conservation on Track B) to every discovered candidate, flagging energy-drifting or domain-invalid equations before final reporting—a capability absent from `PySR`, `PolyLasso`, `RandomForest`, `PySINDy`, and `SparsePolyODE`.
