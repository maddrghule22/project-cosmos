# Literature Review — PROJECT COSMOS (Phase 02)

**Title:** Noise-Robust and Generalization-Aware Scientific Equation Discovery Using Machine Learning  
**Phase:** 02 — Literature Review & Existing Research Analysis  
**Status:** Completed (14/14 Tasks)  

---

## 1. Introduction

Discovering closed-form mathematical laws and governing differential equations from empirical observations is a foundational goal of scientific machine learning. While black-box models (deep neural networks, gradient-boosted trees) achieve strong interpolation accuracy, they do not yield interpretable analytical expressions that generalize reliably beyond observed regimes or reveal underlying physical mechanisms (Makke & Chawla, 2024; Dong & Zhong, 2025).

This literature review synthesizes **26 key publications** (cataloged in [research_papers.bib](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/research/phase_02/research_papers.bib) and [literature_matrix.xlsx](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/research/phase_02/literature_matrix.xlsx)) spanning algebraic symbolic regression, sparse identification of dynamical systems, physics-informed constraints, uncertainty quantification, and scientific benchmarking.

---

## 2. Algebraic Equation Discovery (Symbolic Regression)

### 2.1 Evolutionary & Pareto-Based Methods
Early milestones such as **Eureqa** (Schmidt & Lipson, 2009) demonstrated that genetic programming (GP) paired with Pareto optimization over accuracy and complexity can distill conservation laws and Lagrangians from experimental motion data. **PySR / SymbolicRegression.jl** (Cranmer, 2023) modernized this paradigm with a multi-population asynchronous `Evolve-Simplify-Optimize` loop in Julia, integrating `BFGS` constant optimization and SIMD acceleration. In **SRBench** (La Cava et al., 2021), GP-based methods paired with nonlinear least-squares constant fitting consistently ranked among the top performers across 252 regression problems, though at higher runtime cost than black-box ML.

### 2.2 Physics-Inspired & Neuro-Symbolic Methods
To tame the NP-hard combinatorial search space, **AI Feynman** (Udrescu & Tegmark, 2020) and **AI Feynman 2.0** (Udrescu et al., 2020) introduced neural network proxies to detect symmetries, additive/multiplicative separability, and graph modularity, recovering 100/100 equations from the *Feynman Lectures on Physics*. **PhySO ($\Phi$-SO)** (Tenachi et al., 2023) further showed that enforcing **dimensional analysis (unit constraints)** inside a deep reinforcement learning search prevents physically meaningless expressions and dramatically accelerates discovery.

### 2.3 Deep RL & Pretrained Transformer Methods
**Deep Symbolic Regression (DSR)** (Petersen et al., 2021) introduced risk-seeking policy gradients over autoregressive RNNs to optimize top-quantile expression performance. More recently, **NeSymReS** (Biggio et al., 2021) and **End-to-End Symbolic Regression with Transformers** (Kamienny et al., 2022) amortize expression generation into a single forward pass. However, recent surveys (Dong & Zhong, 2025; Springer Survey, 2026) note that pretrained transformers remain sensitive to out-of-distribution inputs, noise, and higher-dimensional feature spaces without local constant refinement.

---

## 3. Differential Equation Discovery

### 3.1 Sparse Identification of Nonlinear Dynamics (SINDy)
**SINDy** (Brunton, Proctor, & Kutz, 2016) reformulated governing ODE discovery as sparse linear regression $\dot{\mathbf{X}} = \Theta(\mathbf{X})\Xi$ solved via Sequentially Thresholded Least Squares (`STLSQ`). Subsequent extensions broadened its scope to PDEs (**PDE-FIND**, Rudy et al., 2017), latent coordinate discovery (**SINDy-Autoencoders**, Champion et al., 2019), rational/implicit dynamics (**SINDy-PI**, Kaheman et al., 2020), global stability (**Trapping SINDy**, Kaptanoglu et al., 2021), and modular software (**PySINDy**, Kaptanoglu et al., 2022).

### 3.2 Overcoming Noisy Numerical Differentiation
A central bottleneck of standard SINDy is its reliance on numerical differentiation $\dot{\mathbf{X}}$, which amplifies high-frequency measurement noise. Two major remedies have emerged:
1. **Joint Denoising & Optimization:** **DSINDy** (Wentz & Doostan, 2023) pairs projection-based state denoising with a Second-Order Cone Program (SOCP) to jointly recover $\dot{\mathbf{X}}$ and $\Xi$.
2. **Weak / Integral Formulations:** **Weak SINDy (WSINDy)** (Messenger & Bortz, 2021) multiplies the candidate equation by smooth, compactly supported test functions and integrates by parts, shifting all derivatives onto the analytical test functions. Integration acts as a natural low-pass filter, enabling accurate discovery even at 50%+ noise ($\text{SNR} \approx 1$).

---

## 4. Imperfect Observations, Uncertainty, & Physical Constraints

- **Irrelevant Variables & Realistic Benchmarks:** Matsubara et al. (2024) demonstrated via **SRSD-Feynman** (120 realistic physics datasets + 120 with dummy variables) that prior benchmarks inflated performance by using narrow sampling ranges and omitting irrelevant variables. They also proposed **Normalized Edit Distance (NED)** as a structural metric better aligned with human expert judgment than $R^2$.
- **Incomplete / Missing Data:** Reinbold et al. (2021) showed that combining weak-form sparse regression with physical symmetries and conservation laws enables equation discovery and latent field reconstruction from noisy, incomplete laboratory fluid data. Outside specialized PDE settings, missing-data handling remains largely absent from standard SR pipelines.
- **Uncertainty Quantification (UQ):** **Bayesian Symbolic Regression** (Jin et al., 2019) and **UQ-SINDy** (Hirsh et al., 2022) use MCMC with sparsifying priors to obtain full posterior distributions over expressions/coefficients. **Ensemble-SINDy (E-SINDy)** (Fasel et al., 2022) and **Egan et al.** (2024) achieve scalable UQ via bagging/bootstrap resampling, producing term-inclusion probabilities and confidence intervals that distinguish stable physical terms from noise artifacts.

---

## 5. Summary & Synthesis

Across both algebraic and differential equation discovery, the literature reveals a clear consensus: **training-set predictive accuracy alone is insufficient for reliable scientific discovery**. While strong individual techniques exist for evolutionary search (**PySR**), weak-form noise suppression (**WSINDy**), bootstrap UQ (**E-SINDy**, **Egan et al.**), realistic benchmarking (**SRSD**), and physical constraints (**PhySO**, **Reinbold et al.**), they remain fragmented across separate communities and lack a unified, reliability-aware selection protocol (detailed further in [algorithm_comparison.md](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/research/phase_02/algorithm_comparison.md), [limitations_analysis.md](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/research/phase_02/limitations_analysis.md), and [preliminary_research_gap.md](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/research/phase_02/preliminary_research_gap.md)).

---

## 6. Phase 02 Completion Checklist (14/14)

- [x] Read and summarize the original SINDy paper (`01_sindy_brunton_2016.md`)
- [x] Read and summarize AI Feynman (`02_ai_feynman_udrescu_2020.md`)
- [x] Study PySR architecture and evolutionary search (`03_pysr_cranmer_2023.md`)
- [x] Understand the SRSD benchmark (`04_srsd_matsubara_2024.md`)
- [x] Study the 2024 symbolic regression review (`05_sr_review_makke_2024.md`)
- [x] Study noisy differential equation discovery (`06_dsindy_wentz_2023.md`)
- [x] Study uncertainty-aware ODE discovery (`07_ode_discovery_egan_2024.md`)
- [x] Read the physics-constrained symbolic regression paper (`08_physics_constrained_sr_reinbold_2021.md`)
- [x] Study Weak SINDy (`09_weak_sindy_messenger_2021.md`)
- [x] Study the 2025 and 2026 surveys (`10_recent_advances_sr_2025.md`, `11_comprehensive_survey_sr_2026.md`)
- [x] Collect at least 20–30 relevant papers (`research_papers.bib` — 26 papers)
- [x] Create the literature comparison spreadsheet (`literature_matrix.xlsx`)
- [x] Identify limitations supported by published evidence (`limitations_analysis.md`)
- [x] Write the preliminary research gap document (`preliminary_research_gap.md`)
