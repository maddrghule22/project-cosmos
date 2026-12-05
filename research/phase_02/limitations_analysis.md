# Limitations Analysis — PROJECT COSMOS (Phase 02)

This document synthesizes the key limitations of existing scientific equation discovery methods, grounded in published empirical evidence from Phase 02 literature.

---

## 1. Noise Sensitivity (`RQ1`, `RO2`)

- **Algebraic SR:** In SRBench (La Cava et al., 2021), exact symbolic recovery drops sharply as target noise increases from $0\%$ to $10\%$, even for top GP and deep RL methods. Noisy targets encourage **expression bloat**—algorithms add extra nonlinear terms or spurious constants to fit noise residuals rather than the true law (Makke & Chawla, 2024; Springer Survey, 2026).
- **Differential Equations:** Standard SINDy (Brunton et al., 2016) relies on numerical differentiation $\dot{X} \approx \Delta X / \Delta t$, which amplifies high-frequency measurement noise. Wentz & Doostan (2023) and Egan et al. (2024) demonstrate that decoupled differentiation + sparse regression fails at moderate-to-high noise unless replaced by joint optimization (DSINDy), Savitzky-Golay smoothing, or **weak/integral formulations** (Messenger & Bortz, 2021).

---

## 2. Irrelevant (Dummy) Variables (`RQ3`, `RO3`)

- Matsubara et al. (2024, *SRSD Benchmark*) showed that classic Feynman benchmarks omitted irrelevant variables and used narrow uniform sampling ($[1, 5]$). When **120 SRSD datasets with dummy variables** and realistic physical ranges were introduced, state-of-the-art SR algorithms suffered severe drops in exact recovery and Normalized Edit Distance (NED).
- Standard GP and neural SR methods waste search budget exploring combinations of irrelevant features unless paired with explicit **feature/variable selection** or sparsity-inducing priors.

---

## 3. Incomplete Observations & Missing Data (`RQ2`, `RO4`)

- Nearly all standard algebraic SR benchmarks (SRBench, SRSD, EmpiricalBench) assume **complete, clean tabular observations**.
- In dynamical systems, missing timestamps or unmeasured state variables break finite-difference stencils and standard FFT-based weak forms. Reinbold et al. (2021) demonstrated that **physical constraints** (symmetries, conservation laws) can enable recovery even when key variables (e.g., pressure in fluid flow) are completely unmeasured—highlighting that domain-agnostic SR struggles with missingness without imputation, irregular-grid quadrature, or physical priors.

---

## 4. Limited Sampling Ranges & Poor Extrapolation (`RQ5`, `RO6`)

- Good training accuracy ($R^2 \approx 0.999$) does **not** imply recovery of the true governing law (Makke & Chawla, 2024; Dong & Zhong, 2025).
- Polynomial approximations and over-parameterized neural/symbolic models can match an exponential, trigonometric, or rational law within a narrow training interval $[a, b]$ while diverging catastrophically outside $[a, b]$.
- Existing benchmarks rarely enforce **out-of-distribution (OOD) / extrapolation splits** as a primary model-selection criterion.

---

## 5. Equation Ambiguity & Lack of Uncertainty Quantification (`RQ6`, `RO7`)

- **Equation Ambiguity:** Multiple mathematically distinct expressions (e.g., Taylor approximations vs. closed-form rational functions, or collinear library terms in SINDy) can achieve nearly identical training error on finite noisy data.
- **Missing UQ:** Standard PySR, AI Feynman, DSR, and SINDy output point estimates without confidence intervals or structural stability scores. Without uncertainty quantification (such as E-SINDy bagging in Fasel et al., 2022, bootstrap CIs in Egan et al., 2024, or Bayesian posteriors in Hirsh et al., 2022), users cannot distinguish **stable physical laws** from **fragile, noise-fitted artifacts**.

---

## 6. Fragmentation Between Algebraic SR and ODE Discovery (`RO1`, `RO8`)

- As noted in the 2024–2026 surveys, **algebraic SR** (GP, Transformers, AI Feynman) and **dynamical-system discovery** (SINDy, WSINDy, DSINDy) have evolved in largely separate communities with different metrics, benchmarks, and model-selection heuristics.
- Similarly, **physical constraints** (dimensional consistency in PhySO, conservation/stability in Trapping SINDy & Reinbold et al.) are rarely integrated into a unified reliability-scoring pipeline.
