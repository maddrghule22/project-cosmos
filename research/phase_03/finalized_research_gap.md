# Finalized Primary Research Gap — PROJECT COSMOS (Phase 03)

**Status:** Selected & Finalized  
**Hardware Target:** Local Workstation (NVIDIA RTX 4050 + Multi-Core CPU)  

---

## 1. Selected Primary Research Gap

> **Reliability-Aware Evaluation and Multi-Criterion Model Selection for Scientific Equation Discovery Under Combined Observation Imperfections**

Specifically, PROJECT COSMOS targets the unaddressed intersection of:
1. **Both Algebraic Functions (Track A) and Ordinary Differential Equations (Track B)** evaluated under a unified reporting protocol that respects task-specific mathematical metrics.
2. **Simultaneous Observation Imperfections:** Measurement noise (up to 30%), missing observations, irrelevant (dummy) variables, and restricted training-domain sampling.
3. **Multi-Criterion Candidate Selection:** Replacing training-accuracy-only or 2D Pareto-only selection with a reliability-aware selection protocol combining predictive fidelity, expression parsimony, bootstrap/ensemble stability, out-of-distribution (OOD) extrapolation, and physical/mathematical consistency.

---

## 2. Finalized Main & Supporting Research Questions

- **Main RQ:** *Can a reliability-focused evaluation and model-selection framework improve the selection of scientifically meaningful equations by jointly considering predictive performance, structural recovery, complexity, stability, extrapolation, and physical consistency?*
- **Supporting RQs:**
  1. How do existing discovery methods (PySR, SINDy, WSINDy, E-SINDy) degrade under **combined** noise, missingness, and irrelevant variables?
  2. How often does high in-domain accuracy ($R^2$) conceal structural errors or equation bloat?
  3. Can bootstrap/ensemble stability across seeds and resamples distinguish true physical laws from noise-fitted curve fits?
  4. Does held-out extrapolation evaluation expose structural failures missed by random train/test splits?
  5. Do physical/mathematical consistency checks measurably improve candidate ranking?

---

## 3. Falsifiable Hypotheses to Test in Implementation Phases

- **H1 (Accuracy vs. Structure):** Standard accuracy-first or unweighted Pareto selection frequently selects structurally incorrect or bloated equations when noise $\ge 10\%$ or dummy variables are present.
- **H2 (Stability & UQ):** Bootstrap term-inclusion / expression-stability scores correlate positively with exact symbolic recovery (`NED` / F1) on noisy benchmarks.
- **H3 (Weak-Form ODEs):** Weak/integral-form ODE discovery outperforms finite-difference SINDy under $\ge 10\%$ measurement noise and irregular/missing sampling.
- **H4 (Multi-Criterion Selection):** Jointly scoring candidates on fit, complexity, stability, OOD generalization, and constraint satisfaction yields higher true-law recovery and OOD accuracy than training-loss selection alone.

---

## 4. Laptop Feasibility Verification (RTX 4050 + Multi-Core CPU)

All proposed experiments are designed to run cleanly on a local workstation without cloud clusters:
- **Track A (PySR / SymbolicRegression.jl):** Runs on multi-core CPU with SIMD acceleration; low-dimensional classical physics & SRSD benchmarks ($d \le 10$, $N \le 2{,}000$) complete in seconds-to-minutes per run.
- **Track B (PySINDy / WSINDy / E-SINDy):** Convex sparse regression and weak-form quadrature on 2D–4D ODEs (oscillators, Lorenz, Duffing, Van der Pol) run in milliseconds-to-seconds per seed.
- **5-Seed Reproducibility & Bootstrap UQ:** 10–30 bootstrap resamples across 5 random seeds per benchmark configuration remain well within local compute budgets.
