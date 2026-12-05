# Preliminary Research Gap — PROJECT COSMOS (Phase 02)

Based on the synthesis of 26 core and supporting papers in `research_papers.bib`, `algorithm_comparison.md`, and `limitations_analysis.md`, we identify the following defensible, testable research gap to be refined into formal contributions in **Phase 03**.

---

## 1. The Core Gap

Existing equation discovery systems excel at individual sub-problems in isolation—such as clean-data algebraic search (**AI Feynman**, **PySR**), weak-form noise suppression for differential equations (**WSINDy**), dimensional unit enforcement (**PhySO**), or bootstrap uncertainty for ODE coefficients (**E-SINDy**, **Egan et al.**). However, **no unified, reliability-aware discovery and selection framework** jointly addresses:

1. **Both algebraic functions and governing ODEs** under a shared evaluation and reliability protocol.
2. **Simultaneous data imperfections** (measurement noise up to 30%, missing observations, and irrelevant/dummy variables as highlighted in **SRSD**).
3. **Reliability-aware candidate selection** that prevents high in-distribution training accuracy ($R^2$) from masking **equation bloat, structural instability, OOD extrapolation failure, or physical constraint violations**.

---

## 2. Four Concrete Research Directions

### Direction 1 — Unified Reliability-Aware Model Selection
Standard symbolic regression selects equations via a 2D Pareto front (training loss vs. complexity). Under noise or narrow sampling ranges, multiple inequivalent equations tie on training loss (**equation ambiguity**). COSMOS can investigate a **multi-criteria reliability score** combining:
- Robust/weak-form fit quality,
- Parsimony / structural simplicity,
- Bootstrap structural stability & parameter uncertainty,
- Out-of-distribution (OOD) / held-out range performance, and
- Physical constraint satisfaction.

### Direction 2 — Pre-Discovery Variable Screening & Incomplete-Data Resilience
As demonstrated by **SRSD** (Matsubara et al., 2024), irrelevant dummy variables severely degrade symbolic search. Combining **pre-discovery variable importance / sparse screening** and **missing-data-aware preprocessing / weak-form quadrature** can protect both PySR-style algebraic search and SINDy-style ODE discovery.

### Direction 3 — Derivative-Free / Weak-Form ODE Discovery + Bootstrap UQ
Standard finite-difference SINDy breaks down under noise (`RQ1`). Integrating **weak/integral-form ODEs** (inspired by **WSINDy**, Messenger & Bortz, 2021) with **bootstrap ensembling** (inspired by **E-SINDy**, Fasel et al., 2022 and Egan et al., 2024) offers a computationally lightweight, noise-robust, uncertainty-quantified ODE discovery engine suitable for an RTX 4050 workstation.

### Direction 4 — Physics-Informed Filtering & Dimensional/Domain Constraints
Inspired by **PhySO** (Tenachi et al., 2023) and **Reinbold et al.** (2021), enforcing dimensional consistency, domain bounds, and conservation/symmetry checks as **post-search filters or search constraints** can reject mathematically overfit but physically implausible expressions.

---

## 3. Positioning Against Existing Work

- **Not just wrapping libraries:** The novelty of COSMOS lies in **how reliability, data-imperfection handling, uncertainty, OOD validation, and physical constraints are jointly formulated into an end-to-end discovery & selection protocol**—and empirically tested against standard accuracy/Pareto selection baselines on controlled benchmarks (SRSD + classical ODEs).
- **Next step (Phase 03):** Convert these four directions into exact, falsifiable hypotheses, baseline comparisons, and ablation experiments.
