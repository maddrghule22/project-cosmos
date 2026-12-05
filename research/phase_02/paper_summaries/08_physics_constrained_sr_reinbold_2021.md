# Paper Summary 08 — Physics-Constrained Discovery from Noisy/Incomplete Data (2021)

| Field | Notes |
| --- | --- |
| **Paper title** | Robust learning from noisy, incomplete, high-dimensional experimental data via physically constrained symbolic regression |
| **Authors & Venue** | Patrick A. K. Reinbold, Logan M. Kageorge, Michael F. Schatz, Roman O. Grigoriev — *Nature Communications* |
| **Publication year** | 2021 |
| **Research problem** | Discovering governing equations from real-world experimental data that is simultaneously noisy, high-dimensional, and incomplete (missing unmeasured state variables). |
| **Proposed algorithm** | **Physically constrained symbolic regression** combining weak-form sparse regression with physical symmetries, conservation laws, and latent variable reconstruction. |
| **Dataset used** | Experimental quasi-2D weakly turbulent fluid flow (electromagnetically driven thin-layer fluid) where only velocity fields are measured. |
| **Mathematical formulation** | Enforces physical symmetries (e.g., translational/rotational invariance, divergence-free conditions) and weak-form integration over space-time domains to eliminate unmeasured fields (pressure) and suppress experimental noise. |
| **Experimental setup** | Real laboratory particle image velocimetry (PIV) experimental data with missing state variables (pressure and forcing fields unmeasured). |
| **Evaluation metrics** | Equation recovery accuracy, coefficient agreement with Navier-Stokes theory, and reconstruction quality of hidden variables. |
| **Noise handling** | **Strong**: weak-form integration over finite space-time volumes suppresses experimental PIV noise without ad-hoc smoothing. |
| **Missing data** | **Core strength**: reconstructs unmeasured latent variables (pressure and forcing fields) by leveraging physical constraints. |
| **Generalization** | Recovers physically consistent PDEs validated against known fluid mechanics. |
| **Uncertainty** | Evaluates stability across sub-domains; not a full Bayesian posterior. |
| **Main findings** | Embedding physical constraints (symmetries, conservation laws) enables exact governing equation recovery and latent variable reconstruction even from noisy, incomplete laboratory data. |
| **Limitations** | (1) Requires domain-specific physical constraints to be formulated upfront; (2) Focused on PDEs/fluid systems rather than general-purpose algebraic + ODE discovery. |
| **COSMOS relevance** | **Core inspiration for `RO4` (incomplete observations) and `RO8` (scientific constraints)** — proves physical constraints dramatically improve robustness under noise and missing data. |
