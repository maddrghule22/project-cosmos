# PROJECT COSMOS
## Phase 03 — Research Gap Identification

**Project:** Noise-Robust and Generalization-Aware Scientific Equation Discovery Using Machine Learning

**Scientific domain:** Classical physics and mathematical laws  
**Discovery targets:** Algebraic mathematical functions and ordinary differential equations  
**Status:** Verified & Finalized (see [novelty_verification.md](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/research/phase_03/novelty_verification.md) and [finalized_research_gap.md](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/research/phase_03/finalized_research_gap.md))

---

### 1. Background

Scientific equation discovery attempts to recover mathematical relationships or governing dynamical equations from observations.

Existing approaches have demonstrated substantial progress:

- Sparse Identification of Nonlinear Dynamical Systems (SINDy) discovers governing ODEs using sparse regression.
- AI Feynman uses physics-inspired strategies for symbolic equation discovery.
- PySR uses evolutionary symbolic regression.
- Physics-informed and noise-aware methods incorporate domain knowledge and improve discovery under imperfect observations.

However, predictive accuracy alone is insufficient to establish that a discovered equation represents the underlying system.

Two equations can fit the observed data similarly while having different mathematical structures and substantially different behavior outside the observed domain.

### 2. Candidate Research Gap

**Proposed gap:**

A reproducible, reliability-focused evaluation and model-selection framework for scientific equation discovery that studies algebraic functions and ordinary differential equations under controlled observation imperfections.

The framework will investigate the combined effects of:

1. Measurement noise.
2. Missing observations.
3. Irrelevant input variables.
4. Limited training-domain coverage.
5. Random initialization and sampling variability.
6. Mathematical and physical consistency requirements.

It will evaluate whether an equation remains structurally reliable, physically meaningful, and predictively useful when experimental conditions change.

### 3. Research Problem Statement

Existing scientific equation discovery methods can produce mathematically interpretable equations, but their reliability depends on the quality and coverage of the observations, the equation-search strategy, and the selection criteria.

A model that performs well on observed samples may still recover an incorrect mathematical structure, depend on irrelevant variables, violate known physical constraints, or fail when evaluated outside the training domain.

COSMOS will investigate methods for measuring and improving the reliability of discovered equations across controlled algebraic and ODE benchmarks.

### 4. Main Research Question

Can a reliability-focused evaluation and model-selection framework improve the selection of scientifically meaningful equations by jointly considering predictive performance, structural recovery, complexity, stability, extrapolation, and physical consistency?

### 5. Supporting Research Questions

- How do existing equation-discovery methods respond to combinations of noise, missing observations, and irrelevant variables?
- How frequently does good predictive performance correspond to correct equation recovery?
- How stable are discovered equations across repeated experiments and random seeds?
- Does extrapolation testing reveal failures that ordinary test-set evaluation misses?
- Can physical consistency checks help distinguish plausible equations from numerical curve fits?
- Can a common experimental protocol compare algebraic and ODE discovery while respecting their different mathematical requirements?

### 6. Proposed Research Objectives

1. Establish controlled benchmark problems with known ground-truth equations.
2. Compare representative symbolic regression and ODE discovery methods.
3. Measure structural recovery independently of prediction accuracy.
4. Study sensitivity to noise, missingness, and irrelevant variables.
5. Evaluate in-domain and out-of-domain predictive performance.
6. Measure equation stability across repeated experiments.
7. Evaluate mathematical and physical consistency where applicable.
8. Develop a reproducible multi-criterion evaluation and selection protocol.
9. Determine whether the protocol provides measurable improvements over individual evaluation criteria.

### 7. Proposed Methodology

**Track A — Algebraic equation discovery**

- Generate mathematical functions and classical physics relationships.
- Discover equations using PySR and suitable baseline methods.
- Evaluate expression structure, coefficients, complexity, and predictions.
- Test noise, missingness, irrelevant variables, and extrapolation.

**Track B — ODE discovery**

- Generate trajectories from known classical dynamical systems.
- Apply SINDy and suitable alternatives (e.g., Weak SINDy, E-SINDy).
- Evaluate recovered terms, coefficients, trajectory reconstruction, and dynamical behavior.
- Test derivative-estimation sensitivity, observation sparsity, noise, and stability.

**Track C — Reliability evaluation**

Develop a common experimental reporting protocol covering:

- Predictive accuracy.
- Structural recovery.
- Equation complexity.
- Variable-selection quality.
- Robustness to observation imperfections.
- Extrapolation performance.
- Run-to-run stability.
- Physical and mathematical consistency.

The two discovery tracks will retain task-specific metrics. A common reporting framework does not imply that algebraic expression recovery and dynamical-system recovery are mathematically interchangeable.

### 8. Proposed Evaluation Principle

A candidate equation should not be selected solely because it minimizes prediction error.

The investigation will compare multi-criterion selection strategies using a general objective:

$$J(E) = \alpha L_{\mathrm{prediction}} + \beta C(E) + \gamma L_{\mathrm{structure}} + \delta L_{\mathrm{generalization}} + \eta L_{\mathrm{constraints}}$$

Where:

- $L_{\mathrm{prediction}}$: predictive error.
- $C(E)$: equation complexity.
- $L_{\mathrm{structure}}$: structural mismatch with the known equation in controlled experiments (note: in unsupervised discovery without ground truth, structural stability across resamples/seeds serves as a proxy).
- $L_{\mathrm{generalization}}$: performance degradation outside the training domain.
- $L_{\mathrm{constraints}}$: violations of applicable mathematical or physical constraints.

The weights and normalization methods are research variables, not predetermined constants. Pareto-based selection is also evaluated so that results do not depend entirely on arbitrary weights.

### 9. Expected Contribution

The initial expected contribution is a reproducible experimental framework that clarifies when equation-discovery methods recover reliable mathematical structures and when apparently successful predictions conceal structural or physical errors.

A new discovery algorithm will only be proposed if the benchmark experiments reveal a specific weakness that existing methods do not adequately address.

### 10. Scope Boundaries

**Included in first COSMOS release:**
- Classical physics.
- Mathematical functions.
- Ordinary differential equations.
- Low-dimensional systems.
- Synthetic data with known ground truth.
- Selected public scientific benchmarks.

**Excluded from initial scope:**
- Partial differential equation discovery.
- Quantum physics.
- Large language model-based autonomous discovery.
- Autonomous laboratory experimentation.
- Claims of discovering new fundamental laws of nature.

### 11. Novelty Verification Summary

Novelty has been systematically verified against all 26 papers in `research/phase_02/` (see [novelty_verification.md](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/research/phase_03/novelty_verification.md) and the `"Gap & Novelty Matrix"` sheet in [literature_matrix.xlsx](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/research/phase_02/literature_matrix.xlsx)).

### 12. Phase 03 Completion Criteria

- [x] At least 20 relevant papers have been collected in Phase 02 (`26` papers in `research_papers.bib`).
- [x] At least 10 papers have detailed technical summaries (`11` summaries in `paper_summaries/`).
- [x] Existing methods have been compared systematically (`algorithm_comparison.md`).
- [x] Each proposed research-gap claim has supporting literature evidence (`limitations_analysis.md` & `novelty_verification.md`).
- [x] Existing work that overlaps with the proposed gap has been documented (`novelty_verification.md`).
- [x] One primary research gap has been selected (`finalized_research_gap.md`).
- [x] The problem statement and research questions are finalized.
- [x] The proposed contribution can be tested on the available laptop (NVIDIA RTX 4050 + multi-core CPU).
- [x] The supervisor/research reviewer can assess the gap from the written evidence.
