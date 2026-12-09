# Phase 18: Out-of-Distribution Generalization Methodology

## 1. Objective
In scientific equation discovery, strong in-domain accuracy does not guarantee that a model has recovered the underlying mathematical law. Phase 18 establishes a rigorous evaluation framework to test whether equations discovered by COSMOS generalize across four distribution-shift axes:
1. **Input Extrapolation:** Predicting outside the training domain $P_{\text{train}}(X)$.
2. **Initial-Condition Generalization:** Simulating ODE trajectories from unseen initial states $(x_0, v_0)$.
3. **Parameter Generalization:** Evaluating fixed discovered equations under shifted physical parameters ($\omega$).
4. **Sampling Generalization:** Evaluating ODE discovery across varying observation frequencies ($\Delta t$).

## 2. Leakage-Free OOD Protocol
- **Strict Separation:** OOD splits (`X_ood`, unseen initial conditions, extended horizons $t > 10$) are never used for model fitting, hyperparameter tuning, feature selection, or candidate selection.
- **Metrics:** We report training RMSE, in-domain test RMSE ($\text{RMSE}_{\text{ID}}$), OOD RMSE ($\text{RMSE}_{\text{OOD}}$), Generalization Gap $G = \text{RMSE}_{\text{OOD}} - \text{RMSE}_{\text{ID}}$, and ratio $R_G = \text{RMSE}_{\text{OOD}} / (\text{RMSE}_{\text{ID}} + \epsilon)$.
- **Multi-Seed Reproducibility:** All experiments `G01`–`G14` are evaluated across 5 random seeds (`0..4`).
