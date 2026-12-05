# Algorithm Comparison — PROJECT COSMOS (Phase 02)

This document compares the major equation discovery paradigms evaluated during Phase 02 across both **algebraic equation discovery** and **differential equation (ODE) discovery**, mapping each to its role in PROJECT COSMOS.

---

## 1. High-Level Paradigm Comparison

| Algorithm / Family | Primary Purpose | Search Mechanism | Noise Robustness | Missing Data | Native UQ | Physical Constraints | COSMOS Role |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **PySR** (`SymbolicRegression.jl`) | Algebraic SR | Multi-population GP + BFGS constant optimization | Moderate (via L1/Huber loss & parsimony) | No | No | Custom expression constraints | **Primary algebraic discovery engine** |
| **AI Feynman (1.0 / 2.0)** | Physics-inspired algebraic SR | NN proxy + symmetry/separability/modularity decomposition | Moderate (NN smoothing) | No | No | Dimensional analysis | **Reference for structural decomposition & units** |
| **PhySO ($\Phi$-SO)** | Physics-constrained algebraic SR | Deep RL (RNN) with unit grammar | Moderate | No | No | Hard dimensional/unit constraints | **Reference for unit-constrained search** |
| **Deep SR / Transformers** (DSR, Kamienny et al., NeSymReS) | Amortized / RL algebraic SR | Autoregressive RNN or pretrained Transformer | Low–Moderate (fragile OOD) | No | No | Usually none | **Fast prior / comparison baseline** |
| **Bayesian SR** (Jin et al.) | Probabilistic algebraic SR | MCMC over expression trees | Moderate–High (likelihood-based) | No | Yes (tree posteriors) | Prior over complexity | **Reference for structural UQ** |
| **Standard SINDy** (Brunton et al., 2016) | ODE discovery | Sparse regression (`STLSQ`) over candidate library $\Theta(X)$ | Low (finite-diff noise amplification) | No | No | Optional linear/trapping constraints | **Core ODE baseline** |
| **DSINDy** (Wentz & Doostan, 2023) | Noise-robust ODE discovery | Projection denoising + joint SOCP | High | Uniform grid assumed | No | Smoothness/basis bounds | **Noise-resistant ODE baseline** |
| **Weak SINDy (WSINDy)** (Messenger & Bortz, 2021) | Noise-robust ODE/PDE discovery | Integral weak form with smooth test functions | **Very High** (50%+ noise) | Quadrature adaptable | No | Scale invariance | **Primary noise-robust ODE formulation** |
| **E-SINDy / Egan et al.** (2022, 2024) | Uncertainty-aware ODE discovery | Bagging / bootstrap resampling + sparse regression | High | Subsampling helps | **Yes** (inclusion probs & CIs) | Compatible with constraints | **Primary ODE uncertainty mechanism** |
| **UQ-SINDy** (Hirsh et al., 2022) | Bayesian ODE discovery | MCMC with spike-and-slab / horseshoe priors | High | No | **Yes** (full posteriors) | Sparsifying priors | **Bayesian ODE UQ comparison** |

---

## 2. Detailed Trade-off Analysis

### 2.1 Algebraic Discovery: Evolutionary GP (PySR) vs. Neuro-Symbolic (AI Feynman) vs. Transformers
- **PySR** excels at flexible, high-precision algebraic discovery on consumer hardware (multi-core CPU + SIMD in Julia) because its `Evolve-Simplify-Optimize` loop pairs discrete tree search with continuous `BFGS` constant fitting. However, its Pareto frontier leaves **model selection** (choosing the "true" equation among candidates of varying complexity) vulnerable to noise and range artifacts.
- **AI Feynman** demonstrates that exploiting physical structure (dimensional analysis, translational/scaling symmetry, additive/multiplicative separability) dramatically reduces combinatorial search. Its weakness is reliance on an intermediate neural network: under high noise or sparse/incomplete data, derivative and symmetry checks on the NN proxy degrade.
- **Pretrained Transformers** (NeSymReS, End-to-End SR) offer millisecond inference but struggle with **out-of-distribution generalization**, higher-dimensional inputs, and dummy variables unless paired with local optimization.

### 2.2 Differential Equation Discovery: Standard SINDy vs. DSINDy vs. Weak SINDy
- **Standard SINDy** is fast and transparent when derivatives $\dot{X}$ are clean and the true terms exist in $\Theta(X)$. In practice, finite-difference differentiation amplifies measurement noise $\eta$ by $\mathcal{O}(1/\Delta t)$, causing `STLSQ` to select spurious terms or miss true dynamics.
- **DSINDy** addresses this by coupling projection-based denoising with a Second-Order Cone Program (SOCP) that estimates $\dot{X}$ and $\Xi$ simultaneously, improving high-noise recovery at higher convex-solver cost.
- **Weak SINDy (WSINDy)** eliminates pointwise differentiation entirely via integration by parts against smooth compactly supported test functions $\phi(t)$:
  $$\int \phi(t)\dot{X}(t)\,dt = -\int \dot{\phi}(t)X(t)\,dt = \int \phi(t)\Theta(X(t))\Xi\,dt$$
  Because integration acts as a low-pass filter, WSINDy achieves strong noise resilience (up to SNR $\approx 1$) without distorting sharp dynamics as aggressively as Savitzky-Golay smoothing.

### 2.3 Uncertainty Quantification & Reliability
- Most algebraic SR tools (PySR, AI Feynman, DSR) return **deterministic point-estimate** expressions or an uncalibrated Pareto front.
- In ODE discovery, **E-SINDy** (Fasel et al., 2022) and **Egan et al.** (2024) show that **bootstrap / bagging resampling** yields term-inclusion probabilities and parameter confidence intervals at modest compute overhead, whereas **UQ-SINDy** (Hirsh et al., 2022) provides exact Bayesian posteriors via MCMC at higher compute cost.
- **Takeaway for COSMOS:** Combining **bootstrapping/ensembling** (for both algebraic SR and weak-form ODEs) with **out-of-distribution validation** and **physical constraint checks** is computationally feasible on an RTX 4050 workstation and directly addresses reliability.
