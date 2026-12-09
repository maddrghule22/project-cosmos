# Interpretability Analysis — PROJECT COSMOS (Phase 11)

- **Complexity Disparity:** `Linear`/`Polynomial`/`Lasso` use `1–2` active terms on `A01`/`A02`/`A06`, whereas `Random Forest` uses `42,940–50,481` tree nodes and `SVR` uses `24–300` support vectors—offering no closed-form scientific law.
- **Irrelevant Variable Leakage (`dummy_variable_f1.csv`):** On `A06` ($y=x_1^2+2x_2$) with 5% noise, `Lasso` (`alpha=0.001`) achieves `Recall = 1.0`, but Precision drops as dummy variables are added (`F1 = 0.733` mean with 2 dummies; `F1 = 0.456` mean with 5 dummies).
- **ODE Sparsity Breakdown Under Noise:** On `O03`, noisy numerical derivatives cause `Lasso` to jump from `2.0` active terms (clean) to `10.6–11.4` terms (`5%–20%` noise).
