# Paper Summary 11 — Comprehensive Survey on Symbolic Regression (2026)

| Field | Notes |
| --- | --- |
| **Paper title** | A Comprehensive Survey on Symbolic Regression |
| **Authors & Venue** | *Springer* (2026) |
| **Publication year** | 2026 |
| **Research problem** | Establishing a unified, up-to-date taxonomy of 300+ symbolic regression methods (2020–2026), covering evolutionary, mathematical programming, neural-symbolic, physics-informed, and LLM-integrated discovery. |
| **Proposed algorithm** | Multi-paradigm taxonomy & benchmark synthesis spanning GP, MINLP, Transformers, LLMs, and Physics-Informed SR. |
| **Dataset used** | Synthesizes results across SRBench, SRSD, EmpiricalBench, and scientific domain benchmarks. |
| **Mathematical formulation** | Unifies expression discovery under constrained multi-objective optimization balancing fidelity, structural simplicity, and domain priors. |
| **Experimental setup** | Cross-paradigm comparison of search efficiency, constant optimization, scalability, and interpretability. |
| **Evaluation metrics** | Symbolic recovery, NED, Pareto complexity-accuracy trade-off, and physical validity. |
| **Noise handling** | Emphasizes that noisy observations cause expression bloat and spurious constant fitting unless coupled with regularization or physics priors. |
| **Missing data** | Notes that real-world scientific datasets frequently suffer from missingness and irregular sampling, yet most SR benchmarks assume clean, complete tables. |
| **Generalization** | Identifies OOD extrapolation and equation ambiguity (multiple expressions fitting training data equally well) as central unresolved challenges. |
| **Uncertainty** | Highlights uncertainty-aware discovery and confidence scoring as critical for trustworthy AI-for-Science adoption. |
| **Main findings** | The field is shifting from pure accuracy-driven curve fitting toward **interpretable, physics-aware, and trustworthy scientific discovery** that integrates domain constraints and reliability metrics. |
| **Limitations** | Survey paper; points to fragmentation between algebraic SR communities and dynamical-systems (SINDy) communities. |
| **COSMOS relevance** | Directly reinforces COSMOS's core thesis: uniting algebraic + ODE discovery under a **noise-robust, constraint-aware, uncertainty-quantified, OOD-tested** evaluation framework. |
