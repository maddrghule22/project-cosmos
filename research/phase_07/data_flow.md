# Data Flow Specification — PROJECT COSMOS (Phase 07)

This document defines how data, candidate equations, and evaluation artifacts flow between modules without violating data-leakage or immutability rules.

---

## 1. End-to-End Pipeline Flow

1. **Data Acquisition (`M01` / `M02`):**
   - Synthetic benchmarks (`M02`) or external files (`M01`) produce an immutable `Dataset` containing raw arrays, variable names, units, and optional ground-truth metadata.
2. **Controlled Imperfection & Splitting (`M03`):**
   - `M03` branches the raw `Dataset` into a `PreprocessedBundle`:
     - `train` (used **only** for discovery),
     - `val_in_domain` (used for hyperparameter tuning / candidate selection),
     - `test_in_domain` (held-out interpolation evaluation),
     - `test_ood` (held-out extrapolation / unseen-IC evaluation).
   - **Rule:** Raw `Dataset` is never overwritten.
3. **Track-Specific Discovery (`M04` or `M05`):**
   - **Track A (`M04`):** Receives `train` `(X, y)` → returns `DiscoveryResult` with Pareto-frontier `CandidateEquation`s.
   - **Track B (`M05`):** Receives `train` `(t, X)` → estimates derivatives or weak-form integrals → returns `DiscoveryResult` with candidate ODEs, $\Xi$, and optional bootstrap inclusion probabilities.
4. **Normalization & Equivalence (`M06`):**
   - Every `CandidateEquation` is simplified via SymPy, assigned complexity $C(E)$, and checked for algebraic equivalence.
5. **Physical Validation (`M07`):**
   - Normalized candidates are checked against `[M, L, T]` dimensions, domain restrictions, and applicable physical priors → `ValidationReport`.
6. **Reliability & Generalization Evaluation (`M08` + `M09`):**
   - `M08` scores `val_in_domain` / `test_in_domain` fit, structural recovery (`NED`, F1), and multi-seed/bootstrap stability.
   - `M09` scores `test_ood` extrapolation (and new ICs / long horizons for ODEs).
   - **Leakage Guard (Rule 5):** Model selection uses `train` + `val_in_domain` (+ constraint/stability checks); `test_in_domain` and `test_ood` are evaluated **after** candidate selection.
7. **Tracking, Visualization & Reporting (`M10` → `M11` → `M12`):**
   - `M10` persists `ExperimentManifest` JSON (`results/<id>/manifest.json`).
   - `M11` renders figures (`results/<id>/figures/`).
   - `M12` generates the final report (`reports/<id>_report.md`).
