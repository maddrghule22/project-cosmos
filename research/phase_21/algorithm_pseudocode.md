# COSMOS Algorithm Execution Flow

Implemented in `src/cosmos/algorithm/cosmos_discovery.py` and `pipeline.py`:
1. `cosmos_discover(dataset, track, config)` validates inputs via `_validate_dataset`.
2. Track A calls `_run_track_a_algebraic(dataset, config)`; Track B calls `_run_track_b_ode(dataset, config)`.
3. Both tracks perform leakage-safe splitting, multi-candidate generation, deduplication, validation-only scoring, `PhysicsValidationEngine` gating, `select_best_candidate`, post-hoc test/OOD evaluation, and `build_discovery_report`.
