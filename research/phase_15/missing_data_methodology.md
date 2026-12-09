# Missing-Data Methodology — PROJECT COSMOS (Phase 15)

Evaluates equation discovery under incomplete observations (`0%–50%` missingness) across both **Track A (PySR)** and **Track B (STLSQ & Weak-Form ODEs)** over 5 random seeds (`0..4`). Every experiment preserves the clean ground truth and Boolean missingness mask, fits imputation strictly on training splits, and evaluates imputation error separately from equation recovery.
