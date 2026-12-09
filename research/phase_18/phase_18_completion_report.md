# Phase 18 Completion Report: Out-of-Distribution Generalization

## 1. Executive Summary
Phase 18 established a leakage-free out-of-distribution (OOD) evaluation framework for PROJECT COSMOS across algebraic extrapolation (`G01`–`G06`, `G11`–`G14`) and ODE dynamical generalization (`G07`–`G10`), plus active domain expansion via candidate disagreement.

## 2. Completion Checklist (13/13)
- [x] Implement algebraic in-domain and OOD splitting (`src/cosmos/evaluation/ood_splits.py`).
- [x] Implement polynomial, trigonometric and exponential benchmarks (`src/cosmos/evaluation/extrapolation.py`).
- [x] Implement rational-function domain tests (`1/(x**2 + 1)` in `G04`).
- [x] Implement ODE initial-condition generalization (`src/cosmos/evaluation/ode_generalization.py`, `G07`).
- [x] Implement long-horizon trajectory evaluation (`G08`, $t \in [0, 30]$ + energy conservation).
- [x] Implement parameter and sampling generalization experiments (`parameter_generalization.py`, `sampling_generalization.py`, `G09`–`G10`).
- [x] Calculate in-domain and OOD metrics separately (`generalization_metrics.py`).
- [x] Measure equation structural recovery under OOD conditions (`results/phase_18/algebraic/equation_recovery.csv`).
- [x] Evaluate noise plus OOD and missingness plus OOD (`G11`–`G12`, `results/phase_18/combined_robustness/`).
- [x] Investigate narrow-domain identifiability failures (`G05`, `identifiability_analysis.md`).
- [x] Implement candidate disagreement analysis (`src/cosmos/discovery/generalization/`).
- [x] Run experiments `G01`–`G14` across 5 random seeds (`0..4`).
- [x] Document results, limitations and completion report (`research/phase_18/`).

## 3. Verification
- Unit tests: `.venv\Scripts\python.exe -m pytest tests/evaluation/test_phase18_generalization.py -v` (`3 passed`).
- Experiment suite: `.venv\Scripts\python.exe experiments\phase_18\run_phase18.py` (exit code 0, all 5 seeds `0..4`).
- Plots generated in `results/phase_18/plots/`: `in_domain_vs_ood.png`, `extrapolation_error.png`, `long_horizon_trajectories.png`, `energy_conservation.png`, `generalization_gap.png`.
