# Experiment Protocol — PROJECT COSMOS (Phase 11)

Implemented in `experiments/phase_11/run_phase11.py` across 5 random seeds (`0, 1, 2, 3, 4`):
1. **Stage 1 (Clean):** `A01, A02, A03, A04, A06, A07` and `O01, O03, O04, O05`.
2. **Stage 2 (Noise):** `0%, 1%, 5%, 10%, 20%, 30%` on `A02`; `0%, 5%, 10%, 20%` on `O03` (`gradient` vs `savgol`).
3. **Stage 3 (Missingness):** `10%, 20%, 30%` on `A02` with median imputation.
4. **Stage 4 (Irrelevant Variables):** `2` and `5` dummy variables on `A06` ($y=x_1^2+2x_2$).
5. **Stage 5 (Generalization):** Track A held-out OOD domain; Track B held-out trajectory `4`.
