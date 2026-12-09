# PROJECT COSMOS: Reliability-Aware Scientific Equation Discovery from Noisy and Incomplete Observations

## Abstract
Discovering interpretable mathematical laws and governing ordinary differential equations (ODEs) from observational data remains challenging when measurements contain noise, missing observations, irrelevant variables, or distribution shifts. We present **PROJECT COSMOS**, a nine-stage, reliability-aware scientific equation-discovery framework and local-first software environment (**COSMOS Studio**). Rather than replacing established search engines such as PySR or weak-form sparse regression, COSMOS orchestrates candidate generation across independent random seeds, enforces leakage-free preprocessing and mutual-information variable screening, applies symbolic normalization and Pareto complexity selection, and screens candidates through a two-stage physics-informed validation engine (dimensional consistency, parameter constraints, domain/numerical validity, equilibrium stability, and conservation laws). Across controlled algebraic and ODE benchmarks, ablation studies (`n=30` paired runs per variant), and competitive comparisons (`n=70` algebraic runs, `n=60` ODE runs per algorithm), COSMOS achieved **100% (`60/60`) dynamical recovery** on ODE benchmarks (outperforming PySINDy at `73.3%` and SparsePolyODE at `96.7%`), reduced false acceptance of physically invalid equations from `1.0000` to `0.0000` (`8.15 ms`/candidate), improved variable-selection F1 from `0.6693` to `0.9191` ($p=0.00009$), and reduced expression complexity by 44% (`8.93 -> 4.97`, $p<10^{-5}$). We also document honest limitations, including clean algebraic underfitting relative to standalone PySR (`0.7429` vs `0.9429` clean recovery) and sensitivity of single-trajectory ODE fits to phase-space collinearity.

---

## 1. Introduction
Machine learning models such as Random Forests and kernel SVMs achieve low in-domain prediction error on scientific datasets without revealing the underlying mathematical equations or generalizing outside the training domain. Symbolic regression and sparse identification of nonlinear dynamics (SINDy) address interpretability, yet standard workflows often accept over-parameterized expressions, fail under measurement noise or irrelevant features, or ignore physical constraints.

**Research Question:** *Can a reliability-aware machine-learning framework improve the evaluation, selection, and scientific validation of discovered mathematical functions and ordinary differential equations under noisy, incomplete, and distribution-shifted observations?*

**Contributions:**
1. A unified, leakage-safe nine-stage discovery pipeline (`cosmos_discover`) supporting both algebraic functions (Track A) and ODEs (Track B).
2. A two-stage physics-informed validation engine covering dimensional analysis, parameter constraints, domain singularities, equilibrium stability, and conservation/dissipation laws.
3. Systematic ablation (`A1`–`A5`) and competitive benchmark evaluations (`PySR`, `PolyLasso`, `RandomForest`, `PySINDy` with `STLSQ`/`SR3`/`Lasso`, `SparsePolyODE`) across 5 random seeds.
4. **COSMOS Studio**, an open-source FastAPI + SQLite + React/TypeScript/KaTeX scientific workstation.

---

## 2. Related Work
- **Symbolic Regression & SRBench:** Evolutionary symbolic regression (`PySR`, Cranmer 2023) and standardized benchmarks (`SRBench`, La Cava et al. 2021) highlight that no single method dominates all tasks and that complexity-accuracy trade-offs are central.
- **Physics-Inspired Discovery:** `AI Feynman` (Udrescu & Tegmark 2020) exploits dimensional analysis, symmetry, and separability.
- **Sparse Dynamical Identification:** `SINDy` (Brunton et al. 2016) and `PySINDy` (de Silva et al. 2020) recover sparse ODEs from trajectory derivatives, while weak/integral formulations mitigate finite-difference noise amplification.

---

## 3. Problem Formulation
### 3.1 Track A — Algebraic Discovery
Given observations $D = \{(\mathbf{x}_i, y_i)\}_{i=1}^N$ with $y = f(\mathbf{x}) + \epsilon$, COSMOS seeks a candidate expression $E$ balancing prediction error, complexity $C(E)$, out-of-distribution error $L_{\text{OOD}}(E)$, and multi-seed instability $U(E)$ subject to hard mathematical and physical gates.

### 3.2 Track B — ODE Discovery
Given observed trajectories $\dot{\mathbf{x}} = F(\mathbf{x}, \mathbf{u}, t)$, COSMOS avoids pointwise numerical differentiation via weak-form trapezoidal integration over sub-intervals and solves sequentially thresholded least squares (STLSQ) across candidate thresholds, evaluating derivative, trajectory, and conservation consistency.

---

## 4. Proposed Method (`src/cosmos/algorithm/`)
COSMOS executes nine stages:
1. **Data validation** (schema, trajectory ordering, units).
2. **Leakage-safe splitting** (60/20/20 algebraic; complete-trajectory split for ODEs).
3. **Variable screening** (mutual-information screening fitted on training data only).
4. **Multi-seed candidate discovery** (`COSMOSPySREngine` for Track A; `WeakFormODEDiscovery` for Track B).
5. **Symbolic normalization & deduplication** (`sympy.simplify`, domain-preserving equivalence).
6. **Multi-objective Pareto & evidence selection** (log-scaled RMSE vs. complexity + stability bonus).
7. **Reliability estimation** (cross-seed recurrence `stability_score`).
8. **Two-stage physics-informed validation** (Stage A hard gates + Stage B conservation/stability evidence).
9. **Post-selection test & OOD evaluation** (untouched held-out splits).

---

## 5. Experimental Setup
- **Hardware & Environment:** Python `3.11.14`, `PySR 2.7.3` (Julia `1.13.4`, `procs=0`), `PySINDy 2.1.0`, `scikit-learn 1.9.1`, `SciPy 1.17.1`, `SymPy 1.14.0`, CPU-first execution.
- **Benchmarks:** Algebraic (`A01`–`A07`, `FEYNMAN_KE`) and ODE (`O01`, `O03`–`O06`) across 5 independent random seeds (`0..4` or `[11, 22, 33, 44, 55]`).
- **Unsupported Optional Baselines:** `AI_Feynman` and `NeuralODE` are explicitly recorded as `unsupported` because `aifeynman` and `torch` are not installed.

---

## 6. Results
### 6.1 Out-of-Distribution Generalization (Phase 18)
On polynomial ($2x^2+3x+1$), trigonometric ($\sin x$), and exponential ($e^{-0.5x}$) extrapolation, `PySR` achieved `0.00000` median OOD RMSE, whereas `RandomForest` (`22.04111` polynomial OOD RMSE) and `PolyDeg3` (`72.72025` trigonometric OOD RMSE) failed outside the training interval. On harmonic oscillator long-horizon integration ($t \in [0, 30]$), `WeakFormODEDiscovery` bounded energy drift at `0.01225` while trajectory RMSE grew linearly (`0.02275 -> 0.06703`).

### 6.2 Physics-Informed Validation Ablation (Phase 20)
Across 4 valid and 6 injected invalid equations (`V12`–`V15`), `B0_baseline` (no validation) suffered `FAR = 1.0000` (`accuracy = 0.4000`). Adding dimensional analysis (`B1`) reduced FAR to `0.3333` (`0.979 ms`), and full combined validation (`B6_combined`) achieved **`FAR = 0.0000`, `FRR = 0.0000`, and `accuracy = 1.0000`** at `8.152 ms` per candidate.

### 6.3 Component Ablations (Phase 22, `n=30` paired runs/variant)
- **Variable screening (`A1` vs `C0`):** Removing screening reduced Variable F1 from `0.9191` to `0.6693` ($\Delta = -0.2498, p = 0.00009$).
- **Complexity optimization (`A2` vs `C0`):** Disabling complexity selection increased equation size from `4.9667` to `8.9333` ($\Delta = +3.9667, p < 10^{-5}$), though `A2` achieved lower `test_rmse` (`0.2211` vs `0.7410`, $p=0.03627$).
- **Uncertainty estimation (`A3` vs `C0`):** Single-seed discovery without multi-seed stability collapsed numeric recovery from `0.4333` to `0.0333` ($\Delta = -0.4000, p = 0.00013$) and degraded median OOD RMSE from `0.3067` to `3.0789`.
- **Combined interaction (`I_no_var_unc`):** Removing both screening and uncertainty reduced recovery to `0.0000` (`0/30`).

### 6.4 Competitive Benchmarks (Phase 23)
- **Track B (`n=60` runs/algorithm):** `COSMOS` achieved **`1.0000` recovery**, `0.0212` median val RMSE, `0.0169` median OOD RMSE, and `1.5500` complexity, outperforming `PySINDy` (`0.7333` recovery, `0.0239` RMSE) and `SparsePolyODE` (`0.9667` recovery, `0.2435` RMSE). Against `SINDy` optimizers on 5% noisy `O01`–`O06`, `COSMOS` achieved `0.0549` median RMSE vs `0.0735` (`STLSQ`), `0.1321` (`SR3`), and `0.2959` (`Lasso`).
- **Track A (`n=70` runs/algorithm):** `COSMOS` outperformed `PolyLasso` (`0.0000` recovery, `0.8190` OOD RMSE) and `RandomForest` (`0.0000` recovery, `23.7818` OOD RMSE) with `0.4714` recovery and `0.0028` median OOD RMSE. However, standalone `PySR` achieved higher clean recovery (`0.9429` vs `0.7429`; overall `0.5714` vs `0.4714`, $p=0.03381$) and lower runtime (`2.28 s` vs `12.09 s`).

---

## 7. Discussion, Limitations, and Future Work
COSMOS demonstrates a decisive advantage on noisy and long-horizon ODE discovery and provides auditable physical/reliability guarantees absent from standalone engines. Key limitations include: (1) clean algebraic underfitting from aggressive Pareto-knee selection and smaller 60% train splits, (2) grammar dependence of symbolic regression (e.g., `G04` rational failure), (3) single-trajectory phase-space collinearity (`G09`), and (4) synthetic-to-real transfer remaining unverified on laboratory datasets. Future work will tune tolerance-based Pareto selection, extend to PDEs, and evaluate real experimental physics datasets.

---

## 8. Conclusion
A reliability-aware discovery framework measurably improves ODE structural recovery (`73.3% -> 100%`), irrelevant-variable rejection (`0.6693 -> 0.9191` F1), expression parsimony (`-44%` size), and physical validity (`FAR: 1.0 -> 0.0`), while exposing clear trade-offs in search budget and selection tolerance on clean algebraic tasks.
