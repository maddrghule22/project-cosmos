# Software Interface Specification

- Entry point: `cosmos.algorithm.cosmos_discover(dataset: dict, track: str, config: COSMOSConfig | None) -> DiscoveryResult`
- Configuration: `COSMOSConfig` with toggles `use_variable_screening`, `use_complexity_selection`, `use_uncertainty_estimation`, `use_physics_validation`, `use_ood_evaluation` (enabling clean ablation in Phase 22).
- Report formatter: `format_report_markdown(result: DiscoveryResult) -> str`.
- Test suite: `tests/algorithm/` (`test_pareto.py`, `test_candidate_selection.py`, `test_reliability.py`, `test_pipeline.py`, `test_end_to_end.py`).
