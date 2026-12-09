# Reliability Estimation (`src/cosmos/algorithm/reliability.py`)

`compute_multi_seed_stability(normalized_expressions, total_seeds)` measures how consistently a symbolic structure is rediscovered across independent random seeds:
- Each raw candidate is simplified via `sp.simplify`.
- Recurrence frequency `stability_score = min(1.0, seed_count / total_seeds)` is attached to `CandidateEvaluation` and rewarded during Layer 3 evidence ranking.
