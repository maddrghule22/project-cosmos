# Limitations and Failure Cases

1. **Track A Clean Recovery Gap vs `PySR`:** `COSMOS` (`0.7429` clean recovery) trailed standalone `PySR` (`0.9429`) due to a smaller 60% train split and an aggressive Pareto-knee complexity penalty.
2. **Track A Runtime Overhead:** Running multi-seed PySR + SymPy domain checks takes `~5.3x` longer than single-run `PySR` (`12.09 s` vs `2.28 s`).
3. **Optional Dependencies:** `AI_Feynman` and `NeuralODE` are absent from `.venv` and logged as `unsupported`.
