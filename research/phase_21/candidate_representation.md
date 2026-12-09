# Candidate Representation (`src/cosmos/algorithm/cosmos_discovery.py`)

Three standardized dataclasses unify Track A and Track B outputs:
- **`EquationCandidate`:** `equation_id`, `expression`, `variables`, `constants`, `track`, `complexity`, and `metadata` (raw expression, seed or threshold, AST node count).
- **`CandidateEvaluation`:** `equation_id`, `validation_rmse`, `test_rmse`, `ood_rmse`, `structural_score`, `physical_status`, `stability_score`, and `uncertainty`.
- **`DiscoveryResult`:** `track`, `candidates`, `evaluations`, `selected_candidate_id`, `warnings`, and `experiment_metadata`.
