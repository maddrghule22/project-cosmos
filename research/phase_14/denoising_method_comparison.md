# Denoising Method Comparison — PROJECT COSMOS (Phase 14)

**Table:** [strategy_comparison.csv](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/results/phase_14/algebraic/strategy_comparison.csv)

Comparing `direct_l2`, `savgol_15`, and `huber_loss` (`HuberLoss(1.0)`) on `A02` (5 seeds):
- **At `10%` Gaussian noise:** `huber_loss` (`0.2458`) slightly outperformed `direct_l2` (`0.2610`) and `savgol_15` (`0.2791`).
- **At `20%` Gaussian noise:** `direct_l2` (`0.4668`) outperformed `savgol_15` (`0.5462`) and `huber_loss` (`0.8113`), showing that fixed-window smoothing and Huber thresholds can hurt when noise exceeds the threshold scale.
