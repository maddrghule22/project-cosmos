# Novelty Verification & Literature Overlap Analysis — PROJECT COSMOS (Phase 03)

This document fulfills **Section 11 (Novelty Verification Requirements)** of Phase 03 by systematically comparing COSMOS's proposed reliability-focused evaluation and model-selection framework against the six required literature groups from Phase 02.

---

## 1. Comparison Against Required Literature Groups

### Group A — SINDy and Its Noise-Aware Variants
- **Papers:** Brunton et al. (2016, *SINDy*), Messenger & Bortz (2021, *WSINDy*), Wentz & Doostan (2023, *DSINDy*), Kaptanoglu et al. (2022, *PySINDy*), Kaptanoglu et al. (2021, *Trapping SINDy*).
- **Overlap with COSMOS:** Addresses ODE/PDE discovery, noise robustness (via weak-form integration in WSINDy or joint SOCP denoising in DSINDy), and global stability constraints (Trapping SINDy).
- **What is missing:**
  - Restricted to **dynamical systems** (no unified comparison with algebraic symbolic regression).
  - Does not jointly benchmark **missing timestamps/incomplete observations** + **irrelevant dummy variables** + **OOD extrapolation** under a unified model-selection protocol.
  - Standard SINDy, WSINDy, and DSINDy produce deterministic point estimates without built-in run-to-run uncertainty scoring.

### Group B — AI Feynman (1.0 & 2.0)
- **Papers:** Udrescu & Tegmark (2020), Udrescu et al. (2020).
- **Overlap with COSMOS:** Targets classical physics algebraic equations, uses dimensional analysis, and evaluates Pareto complexity-accuracy trade-offs (v2.0).
- **What is missing:**
  - **Algebraic only** (does not handle ODEs).
  - As shown by Matsubara et al. (2024), the original Feynman benchmark omitted **irrelevant dummy variables** and used narrow uniform sampling ranges.
  - No missing-data handling, no structural uncertainty quantification across seeds, and no explicit OOD extrapolation selection criterion.

### Group C — PySR and Other Symbolic Regression Methods
- **Papers:** Cranmer (2023, *PySR*), Schmidt & Lipson (2009, *Eureqa*), Petersen et al. (2021, *DSR*), Biggio et al. (2021, *NeSymReS*), Kamienny et al. (2022, *End-to-End Transformers*), Dong & Zhong (2025), Springer Survey (2026).
- **Overlap with COSMOS:** PySR provides Pareto frontiers balancing training loss and expression complexity, and *EmpiricalBench* tests historical physical laws.
- **What is missing:**
  - **Algebraic only** (not unified with ODE discovery).
  - Model selection on PySR's Pareto front relies primarily on in-distribution loss + complexity heuristics (`best` score), which can fail under high noise, missingness, or narrow training ranges.
  - No native UQ, missing-data handling, or automated physical-constraint validation.

### Group D — Physics-Informed Symbolic Regression
- **Papers:** Tenachi et al. (2023, *PhySO*), Reinbold et al. (2021, *Nature Comm.*).
- **Overlap with COSMOS:**
  - **PhySO** enforces dimensional/unit consistency in algebraic discovery.
  - **Reinbold et al.** combines weak-form regression with physical symmetries/conservation laws on noisy, incomplete experimental fluid data.
- **What is missing:**
  - **PhySO** is algebraic-only, does not test missing data or dummy-variable screening, and lacks structural UQ.
  - **Reinbold et al.** is tailored to specific PDEs (weakly turbulent fluid flow) with known conservation laws, rather than a general-purpose, multi-criterion evaluation and model-selection framework across algebraic + ODE benchmarks.

### Group E — Existing Scientific Equation-Discovery Benchmarks
- **Papers:** La Cava et al. (2021, *SRBench*), Matsubara et al. (2024, *SRSD*), Cranmer (2023, *EmpiricalBench*).
- **Overlap with COSMOS:**
  - **SRBench** evaluates 14 SR methods across 252 problems with target noise.
  - **SRSD** introduces realistic sampling ranges, **120 dummy-variable datasets**, and **Normalized Edit Distance (NED)** for structural evaluation.
- **What is missing:**
  - All three focus on **algebraic SR** (or isolated ODEs in SRBench without weak-form/UQ baselines) and **do not test missing observations**.
  - None evaluate **multi-criterion model selection** ($J(E)$ / Pareto with OOD + UQ + physical constraints) or study how combined imperfections interact.

### Group F — Structural Uncertainty & Physics-Aware Model Selection
- **Papers:** Fasel et al. (2022, *E-SINDy*), Hirsh et al. (2022, *UQ-SINDy*), Egan et al. (2024, *Comm. Physics*), Jin et al. (2019, *Bayesian SR*).
- **Overlap with COSMOS:**
  - **E-SINDy** and **Egan et al.** use bagging/bootstrap resampling to quantify ODE term-inclusion probabilities and confidence intervals under noise.
  - **UQ-SINDy** and **Bayesian SR** use MCMC for posterior uncertainty.
- **What is missing:**
  - None unify **algebraic SR + ODE discovery** under a shared reporting protocol.
  - None jointly combine **bootstrap/ensemble UQ + OOD extrapolation + dummy-variable precision/recall + missing-data robustness + physical constraint checks** into candidate equation selection.

---

## 2. Dimension-by-Dimension Coverage Summary

| Evaluation Dimension | Best Existing Coverage | Remaining Gap Addressed by COSMOS |
| --- | --- | --- |
| **1. Measurement Noise** | WSINDy, DSINDy, E-SINDy, SRBench | Jointly tested with missingness + dummy variables across both Algebraic & ODE tracks |
| **2. Missing Observations** | Reinbold et al. (2021, PDEs only) | Systematic controlled missingness (MCAR/MAR/irregular ODE sampling) in both tracks |
| **3. Irrelevant Variables** | SRSD (Matsubara et al., 2024, algebraic) | Extended to ODEs & combined with noise/missingness + variable-selection F1 |
| **4. Extrapolation / OOD** | Highlighted as gap in 2024–2026 surveys | Explicit held-out domain evaluation integrated into model selection |
| **5. Stability & UQ** | E-SINDy, Egan et al. (2024), UQ-SINDy | Applied across both tracks and used to distinguish stable laws from curve fits |
| **6. Physical Constraints** | PhySO (units), Reinbold et al., Trapping SINDy | Integrated as general mathematical/physical consistency checks in candidate selection |
| **7. Algebraic + ODE Protocol** | *None (fragmented communities)* | Unified reporting protocol respecting task-specific metrics |

---

## 3. Conclusion on Novelty

Every individual component (symbolic regression, sparse ODE discovery, weak-form integration, bootstrap UQ, dummy-variable benchmarking, dimensional constraints) has strong prior art. **What is genuinely underexplored—and empirically testable—is their joint integration into a unified, reliability-aware evaluation and model-selection framework** that tests whether multi-criterion selection outperforms accuracy-only or Pareto-only selection under combined real-world data imperfections.
