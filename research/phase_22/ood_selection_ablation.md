# OOD Evaluation Ablation (`A5` vs `C0`)

- **RQ22.5:** *Does OOD evaluation improve generalization-aware selection?*
- **Observed impact:** Because `cosmos_discover` strictly prohibits using OOD observations for model fitting or candidate selection (to prevent test leakage), disabling `use_ood_evaluation` (`A5`) produces identical selected equations to `C0` (`delta = 0.0000` across all metrics).
- **Role in COSMOS:** OOD evaluation is a diagnostic verification stage (detecting overfitting post-selection) rather than a selection heuristic, confirming that the pipeline has zero OOD leakage.
