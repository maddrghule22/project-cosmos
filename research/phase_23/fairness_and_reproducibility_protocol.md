# Fairness and Reproducibility Protocol

- Identical datasets, matched seeds (`0..4`), and trajectory-level splits for ODEs.
- Hyperparameter/threshold selection uses validation data only; final test and OOD sets remain untouched until post-selection evaluation.
- Ground-truth equations are never exposed to `COSMOS` during discovery.
- Software versions recorded: `pysr 2.7.3`, `pysindy 2.1.0`, `scikit-learn 1.9.1`, `scipy 1.17.1`, `sympy 1.14.0`.
