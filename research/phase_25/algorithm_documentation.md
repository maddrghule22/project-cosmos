# Algorithm Documentation

`cosmos.algorithm.cosmos_discover(dataset, track, config)` (`src/cosmos/algorithm/pipeline.py`) dispatches validated datasets to `_run_track_a_algebraic` or `_run_track_b_ode`, returning a `DiscoveryResult` with `EquationCandidate` and `CandidateEvaluation` objects and `format_report_markdown` summaries.
