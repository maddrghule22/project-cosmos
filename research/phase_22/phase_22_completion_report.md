# Phase 22 Completion Report: Ablation Studies

## 1. Executive Summary
Phase 22 systematically ablated all five core components of `cosmos_discover` (`A1`–`A5`) plus four component-interaction variants across algebraic (`A02`, `A06`, `A07`) and ODE (`O01`, `O03`, `O04`) benchmarks over 5 matched seeds (`[11, 22, 33, 44, 55]`).

## 2. Completion Checklist (17/17)
- [x] Finalize ablation hypotheses and experimental protocol (`ablation_hypotheses.md`, `experimental_design.md`).
- [x] Prepare all six configurations (`experiments/phase_22/configs/*.yaml`).
- [x] Verify component flags actually disable their respective modules (`tests/algorithm/test_phase22_ablation_flags.py`: `1 passed`).
- [x] Run clean algebraic benchmarks (`E0_clean` in `algebraic_ablation_raw.csv`).
- [x] Run noisy and incomplete algebraic benchmarks (`E2_moderate` in `algebraic_ablation_raw.csv`).
- [x] Run ODE benchmarks (`ode_ablation_raw.csv`).
- [x] Evaluate variable-screening ablation (`A1`: `variable_f1` `0.9191 -> 0.6693`, $p=0.00009$).
- [x] Evaluate complexity ablation (`A2`: complexity `4.9667 -> 8.9333`, $p<10^{-5}$).
- [x] Evaluate uncertainty ablation (`A3`: recovery `0.4333 -> 0.0333`, $p=0.00013$).
- [x] Evaluate physics-validation ablation (`A4`: `physics_validation_ablation.md`).
- [x] Evaluate OOD-selection ablation (`A5`: `ood_selection_ablation.md`).
- [x] Calculate structural recovery and coefficient/prediction errors (`algebraic_aggregated.csv`).
- [x] Perform statistical comparisons (`statistical_comparisons.csv`).
- [x] Analyze computational overhead (`computational_cost_comparison.md`, `runtime_comparison.png`).
- [x] Investigate selected component interactions (`I_no_var_comp`, `I_no_comp_unc`, `I_no_phys_ood`, `I_no_var_unc`).
- [x] Document failures and limitations (`failure_case_analysis.md`).
- [x] Produce the Phase 22 research report (`research/phase_22/`).

## 3. Verification
- Flag bypass test: `.venv\Scripts\python.exe -m pytest tests/algorithm/test_phase22_ablation_flags.py -v` (`1 passed`).
- Full ablation suite: `experiments/phase_22/runners/run_algebraic.py`, `run_ode.py`, and `analysis/*.py` exited with code `0`.
