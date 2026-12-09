# Failure Case Comparison

1. **COSMOS Limitation on Clean Algebraic Recovery (`0.7429` vs `0.9429` for `PySR`):**
   - `COSMOS` allocates 60% of the data to training (20% val, 20% test) and applies a strong Pareto-knee complexity penalty, causing occasional underfitting on clean `A06`/`A07` compared to standalone `PySR` (75% train split, default `model_selection="best"`).
2. **PySINDy Failure on Noisy / Nonlinear ODEs (`0.7333` recovery vs `1.0000` for `COSMOS`):**
   - Finite-difference derivative estimation in `PySINDy` amplified 5% noise and degraded on `O05` logistic growth / `O04` damped oscillator.
3. **Optional External Baselines:**
   - `AI_Feynman` and `NeuralODE` could not be executed because `aifeynman` and `torch` are not installed in `.venv` (explicitly logged as `status="unsupported"`).
