# System Architecture — PROJECT COSMOS (Phase 07)

**Phase:** 07 of 25 — System Architecture Design  
**Architecture Style:** Modular Monolith (Python)  
**Status:** Design Specification (`12/12` Criteria Complete)  

---

## 1. Architectural Overview

PROJECT COSMOS is structured as a **5-layer modular monolith** supporting two independent equation discovery tracks (**Track A: Algebraic Functions** and **Track B: Ordinary Differential Equations**) over a shared data, validation, evaluation, tracking, and reporting backbone.

```text
+-------------------------------------------------------------------+
| 1. COSMOS STUDIO (Deferred GUI / CLI Entrypoint: main.py)         |
+-------------------------------------------------------------------+
| 2. APPLICATION ORCHESTRATOR                                       |
|    Configuration Manager (YAML)  |  Experiment Manager (M10)      |
+-------------------------------------------------------------------+
| 3. DATA & DISCOVERY TRACKS                                        |
|    M01 Ingestion -> M02 Synthetic Gen -> M03 Preprocessing        |
|    +---------------------------+  +----------------------------+  |
|    | Track A: M04 Algebraic    |  | Track B: M05 ODE           |  |
|    | (PySR / Baselines)        |  | (PySINDy / WSINDy / E-SINDy)|  |
|    +---------------------------+  +----------------------------+  |
+-------------------------------------------------------------------+
| 4. SHARED SCIENTIFIC VALIDATION & EVALUATION ENGINE               |
|    M06 Normalizer | M07 Physical Validator                        |
|    M08 Reliability Evaluator | M09 Generalization Tester          |
+-------------------------------------------------------------------+
| 5. RESULTS, VISUALIZATION & STORAGE                               |
|    M11 Visualization | M12 Reporting | Filesystem (results/)      |
+-------------------------------------------------------------------+
```

---

## 2. Core Modules Summary (M01–M12)

| ID | Module | Package Path | Primary Responsibility |
| --- | --- | --- | --- |
| **M01** | Data Ingestion | `src/cosmos/data/` | Load & validate CSV/JSON/NumPy datasets into typed `Dataset` objects |
| **M02** | Synthetic Generator | `src/cosmos/generators/` | Generate algebraic & ODE datasets with exact ground-truth metadata |
| **M03** | Preprocessing | `src/cosmos/preprocessing/` | Produce derived noisy, missing-data, dummy-var, and OOD-split views |
| **M04** | Algebraic Discovery | `src/cosmos/discovery/algebraic/` | Discover candidate algebraic expressions (PySR + baselines) |
| **M05** | ODE Discovery | `src/cosmos/discovery/ode/` | Discover governing ODEs (PySINDy / Weak SINDy / E-SINDy + baselines) |
| **M06** | Equation Normalizer | `src/cosmos/equations/` | SymPy simplification, canonicalization, complexity, equivalence checks |
| **M07** | Physical Validator | `src/cosmos/validation/` | Dimensional analysis, sign/domain/conservation constraint checks |
| **M08** | Reliability Evaluator | `src/cosmos/evaluation/` | Prediction, structural recovery, noise/missingness sensitivity, stability |
| **M09** | Generalization Tester | `src/cosmos/evaluation/` | In-domain vs. OOD extrapolation, new ODE ICs, longer horizons |
| **M10** | Experiment Manager | `src/cosmos/core/` & `tracking/` | Config validation, unique run IDs, seed/version/artifact logging |
| **M11** | Visualization | `src/cosmos/visualization/` | Equation fits, phase portraits, residuals, robustness heatmaps |
| **M12** | Reporting | `src/cosmos/reporting/` | Reproducible markdown/HTML research reports |

---

## 3. Target Repository Layout

```text
PROJECT-COSMOS/
├── configs/
│   ├── algorithms/
│   ├── datasets/
│   ├── experiments/
│   └── evaluation/
├── data/
│   ├── raw/
│   ├── processed/
│   └── synthetic/
├── notebooks/
├── src/
│   └── cosmos/
│       ├── core/          # config.py, experiment.py, registry.py
│       ├── data/          # ingestion.py, validation.py, dataset.py
│       ├── generators/    # algebraic.py, mechanics.py, oscillators.py, circuits.py
│       ├── preprocessing/ # noise.py, missing_data.py, splitting.py
│       ├── discovery/
│       │   ├── algebraic/ # pysr_engine.py
│       │   └── ode/       # sindy_engine.py
│       ├── equations/     # representation.py, normalization.py, complexity.py
│       ├── validation/    # dimensions.py, constraints.py, conservation.py
│       ├── evaluation/    # prediction.py, structure.py, robustness.py, generalization.py, stability.py
│       ├── tracking/      # experiment_tracker.py
│       ├── visualization/ # equations.py, trajectories.py, metrics.py
│       └── reporting/     # report_generator.py
├── experiments/
├── tests/
├── results/
├── reports/
├── research/
├── app/
├── requirements.txt
├── requirements-lock.txt
├── pyproject.toml
├── README.md
└── main.py
```

---

## 4. Phase 07 Completion Checklist (`12/12`)

- [x] Define the overall architecture.
- [x] Specify all 12 core modules ([module_specifications.md](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/research/phase_07/module_specifications.md)).
- [x] Design algebraic and ODE discovery tracks.
- [x] Define the shared validation and evaluation layers.
- [x] Design data flow between modules ([data_flow.md](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/research/phase_07/data_flow.md)).
- [x] Finalize the repository architecture.
- [x] Define module input/output contracts ([interface_contracts.md](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/research/phase_07/interface_contracts.md)).
- [x] Define equation provenance requirements.
- [x] Define experiment reproducibility requirements.
- [x] Document architecture decisions ([architecture_decisions.md](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/research/phase_07/architecture_decisions.md)).
- [x] Save the Phase 07 architecture documents (including [architecture_diagram.mmd](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/research/phase_07/architecture_diagram.mmd)).
- [x] Review the design before implementation.
