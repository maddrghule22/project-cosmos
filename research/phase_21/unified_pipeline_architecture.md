# Unified 9-Stage Pipeline Architecture

Implemented in `src/cosmos/algorithm/pipeline.py`:
1. **Data validation (`_validate_dataset`):** Verifies track (`algebraic` or `ode`), non-empty DataFrame, and required columns (`y` for algebraic; `trajectory_id`, `time` for ODE).
2. **Leakage-safe splitting:** Train/validation/test split for algebraic; trajectory-level train/validation split for ODE.
3. **Variable analysis (`_analyze_variables_algebraic`):** Mutual-information screening on training data only to eliminate irrelevant variables (`dummy_1`, `dummy_2`).
4. **Candidate discovery:** Multi-seed `COSMOSPySREngine` (Track A) or multi-threshold `WeakFormODEDiscovery` (Track B).
5. **Normalization & deduplication:** SymPy simplification to collapse algebraically equivalent expressions across seeds.
6. **Reliability estimation (`compute_multi_seed_stability`):** Cross-seed recurrence frequency.
7. **Scientific validation (`PhysicsValidationEngine`):** Dimensional, parameter-constraint, domain/numerical, and conservation checks.
8. **3-layer selection (`select_best_candidate`):** Hard gates -> Pareto frontier -> Evidence-based ranking.
9. **Untouched test/OOD evaluation & reporting (`build_discovery_report`).**
