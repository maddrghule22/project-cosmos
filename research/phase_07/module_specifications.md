# Module Specifications (M01–M12) — PROJECT COSMOS (Phase 07)

Every module below has a single responsibility, explicit inputs/outputs, and a testable interface.

---

### M01 — Data Ingestion Engine (`src/cosmos/data/`)
- **Responsibility:** Load CSV, JSON, and `.npz`/`.npy` datasets; validate column names, numeric dtypes, NaN/Inf presence, and variable roles (independent vs. dependent vs. time); preserve units and metadata.
- **Input:** File path + optional metadata/schema YAML.
- **Output:** Validated immutable `Dataset` object.
- **Test Target:** Rejects malformed schemas/non-numeric columns; preserves exact metadata and units.

### M02 — Synthetic Physics Generator (`src/cosmos/generators/`)
- **Responsibility:** Generate reproducible synthetic datasets with known ground-truth equations for both tracks:
  - *Algebraic:* Linear, polynomial, rational, trigonometric, exponential, mixed, multivariable, Newtonian gravitation.
  - *ODE:* Exponential decay/growth, harmonic oscillator, damped oscillator, nonlinear pendulum, Lotka–Volterra, RC circuit.
- **Input:** `GeneratorConfig` (system ID, parameters, initial conditions, domain ranges, sample count, random seed).
- **Output:** `Dataset` object populated with clean ground-truth values, equation string, SymPy AST, parameters, and SI dimensions.
- **Test Target:** Exact deterministic regeneration for a given seed; `solve_ivp` accuracy checks.

### M03 — Preprocessing Pipeline (`src/cosmos/preprocessing/`)
- **Responsibility:** Create derived experimental views **without mutating the raw `Dataset`**:
  - Noise injection ($0\%–30\%$ Gaussian scaled to signal std).
  - Missingness masking ($0\%–30\%$ MCAR/MAR or irregular ODE timestamps).
  - Irrelevant dummy-variable injection (uncorrelated & correlated).
  - Train / in-domain validation / OOD extrapolation splitting.
- **Input:** Clean `Dataset` + `PreprocessingConfig` + seed.
- **Output:** `PreprocessedBundle` (`train`, `val_in_domain`, `test_in_domain`, `test_ood`, plus applied imperfection masks/metadata).
- **Test Target:** Raw dataset hash unchanged; exact noise std and missingness fraction within tolerance.

### M04 — Algebraic Discovery Engine (`src/cosmos/discovery/algebraic/`)
- **Responsibility:** Discover candidate algebraic equations from training observations using **PySR** (plus OLS/Lasso baselines) with configurable operator sets and complexity limits.
- **Input:** `train` split + `DiscoveryConfig` (operators, max complexity, seed, timeout).
- **Output:** List of standardized `CandidateEquation` objects (raw expression string, SymPy expr, complexity, training loss, runtime).
- **Test Target:** Standardized `discover(dataset, config) -> DiscoveryResult` interface independent of PySR internals.

### M05 — ODE Discovery Engine (`src/cosmos/discovery/ode/`)
- **Responsibility:** Discover governing ODEs $\dot{X} = \Theta(X)\Xi$ from time-series trajectories using **PySINDy** (finite-difference, Savitzky-Golay, Weak SINDy, Ensemble-SINDy) and polynomial OLS baselines; simulate recovered systems via `solve_ivp`.
- **Input:** Time-series `train` split + `ODEDiscoveryConfig` (differentiation method, library degree/functions, threshold, ensemble resamples).
- **Output:** Standardized `DiscoveryResult` containing candidate ODEs, sparse coefficient matrix $\Xi$, term-inclusion probabilities (if ensembled), and derivative/trajectory diagnostics.
- **Test Target:** Recovers canonical harmonic oscillator / exponential decay from clean trajectories.

### M06 — Equation Normalization Engine (`src/cosmos/equations/`)
- **Responsibility:** Canonicalize candidate expressions via SymPy (`simplify`, `expand`, `factor`), compute standardized complexity $C(E)$, and test mathematical equivalence against ground truth or competing candidates (using both symbolic simplification and numerical domain sampling for expressions with roots/logs/divisions).
- **Input:** Raw `CandidateEquation` (and optional reference expression).
- **Output:** `NormalizedEquation` with canonical string, SymPy AST, complexity score, and equivalence/NED flags.
- **Test Target:** Correctly identifies $(x+1)^2 \equiv x^2 + 2x + 1$ while respecting domain restrictions.

### M07 — Physical Validation Engine (`src/cosmos/validation/`)
- **Responsibility:** Evaluate dimensional consistency ($[M, L, T]$ exponents), sign/domain constraints (e.g., positivity of mass/distance), boundary/initial conditions, and conservation/dissipation laws where applicable. Distinguishes **hard physical violations** from **optional priors**.
- **Input:** `NormalizedEquation` + variable dimensional/constraint metadata.
- **Output:** `ValidationReport` (pass/fail per constraint, violation details, penalty score $L_{\mathrm{constraints}}$).
- **Test Target:** Flags $F = mv$ as dimensionally invalid while passing $F = ma$.

### M08 — Reliability Evaluator (`src/cosmos/evaluation/`)
- **Responsibility:** Compute in-domain predictive metrics (`RMSE`, `R²`), structural recovery (`Exact`, `NED`, `Precision/Recall/F1`, `Coefficient Error`), complexity, robustness curves across noise/missingness/dummy variables, and run-to-run / bootstrap stability.
- **Input:** `CandidateEquation` list across seeds/resamples + `PreprocessedBundle`.
- **Output:** `EvaluationReport` with separated metric groups and multi-criterion / Pareto rankings.
- **Test Target:** Metric calculations match analytical reference cases; structural and predictive metrics remain decoupled.

### M09 — Generalization Tester (`src/cosmos/evaluation/`)
- **Responsibility:** Evaluate candidates strictly on held-out **OOD extrapolation** ranges (Track A) and **future horizons / unseen initial conditions / varied sampling resolutions** (Track B), checking for numerical blow-up or qualitative dynamical failure.
- **Input:** `NormalizedEquation` + `test_ood` split / unseen ODE ICs.
- **Output:** `GeneralizationReport` (`ood_rmse`, `degradation_ratio`, `trajectory_bounded`, `qualitative_match`).
- **Test Target:** Detects polynomial overfitting that succeeds in-domain but diverges OOD.

### M10 — Experiment Manager (`src/cosmos/core/` & `src/cosmos/tracking/`)
- **Responsibility:** Parse and validate YAML configs, assign unique `experiment_id`s, enforce seed/version logging (`requirements-lock` / package versions), and persist `ExperimentManifest` JSON artifacts matching Phase 05's `reproducibility_schema.json`.
- **Input:** Experiment YAML config.
- **Output:** Persisted `ExperimentManifest` + artifact directory under `results/<experiment_id>/`.
- **Test Target:** Schema validation against `reproducibility_schema.json` passes for every run.

### M11 — Visualization Engine (`src/cosmos/visualization/`)
- **Responsibility:** Generate publication-ready Matplotlib plots: equation fits (in-domain vs. OOD), ODE phase portraits and time-series overlays, residual distributions, Pareto frontiers, and noise/missingness robustness heatmaps.
- **Input:** `EvaluationReport` + `GeneralizationReport` + datasets.
- **Output:** Saved `.png`/`.pdf` figures in `results/<experiment_id>/figures/`.

### M12 — Research Reporting Engine (`src/cosmos/reporting/`)
- **Responsibility:** Compile experiment config, dataset provenance, discovered vs. ground-truth equations, separated metric tables, figures, limitations, and reproducibility metadata into Markdown/HTML reports under `reports/`. Explicitly distinguishes synthetic ground-truth recovery from real experimental data.
- **Input:** `ExperimentManifest` + `EvaluationReport` + figure paths.
- **Output:** Reproducible report file (`reports/<experiment_id>_report.md`).
