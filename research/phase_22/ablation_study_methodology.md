# Phase 22: Ablation Study Methodology

## 1. Objective
Determine which components of `cosmos_discover` (`C0`) genuinely improve equation recovery, variable selection, generalization, and physical validity, and quantify their computational cost.

## 2. Experimental Controls
- **Identical Data & Seeds:** Every variant (`C0`, `A1`–`A5`, and interaction configs) is evaluated on identical datasets and 5 matched seeds (`[11, 22, 33, 44, 55]`).
- **Verified Bypass:** `tests/algorithm/test_phase22_ablation_flags.py` verifies that disabling each flag genuinely bypasses its module without silent fallbacks.
- **Independent OOD Evaluation:** Even `A5` (`ood_evaluation=false`) is evaluated post-hoc on the untouched OOD split so extrapolation impact can be measured without test leakage.
