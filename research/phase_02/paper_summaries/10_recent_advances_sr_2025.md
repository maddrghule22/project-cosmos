# Paper Summary 10 — Recent Advances in Symbolic Regression (2025)

| Field | Notes |
| --- | --- |
| **Paper title** | Recent Advances in Symbolic Regression |
| **Authors & Venue** | Junlan Dong, Jinghui Zhong — *ACM Computing Surveys* |
| **Publication year** | 2025 |
| **Research problem** | Categorizing and evaluating modern algorithmic breakthroughs in symbolic regression across deterministic, evolutionary, and neural paradigms. |
| **Proposed algorithm** | Survey covering deterministic/mixed-integer methods, modern Genetic Programming (GP), deep reinforcement learning (DSR), Transformer/LLM-guided SR, and hybrid neuro-symbolic frameworks. |
| **Dataset used** | Reviews SRBench, Feynman/SRSD, Nguyen, and real-world engineering/physics benchmarks. |
| **Mathematical formulation** | Compares tree-based expression optimization, prefix-token sequence generation $P(\tau | D)$, and mixed-integer nonlinear programming (MINLP) formulations. |
| **Experimental setup** | Comparative analysis of algorithmic families, constant optimization strategies, and software ecosystems. |
| **Evaluation metrics** | Symbolic recovery, $R^2$/NMSE, expression complexity, and inference/search runtime. |
| **Noise handling** | Notes that pretrained neural/transformer SR models offer fast inference but often struggle with out-of-distribution noise unless paired with local constant refinement. |
| **Missing data** | Identifies incomplete/corrupted tabular and time-series observations as an under-explored practical challenge. |
| **Generalization** | Highlights the gap between in-distribution interpolation accuracy and true out-of-distribution extrapolation. |
| **Uncertainty** | Notes growing interest in Bayesian and ensemble SR for reliability, though most benchmarks still omit UQ metrics. |
| **Main findings** | No single paradigm dominates all regimes: GP/evolutionary methods (like PySR) excel at flexible, high-precision search, while neural/transformer methods excel at fast amortized prior generation. |
| **Limitations** | Survey paper; underscores the lack of unified evaluation protocols combining noise, dummy variables, extrapolation, and uncertainty. |
| **COSMOS relevance** | Validates COSMOS's hybrid design philosophy and confirms that **reliability-aware evaluation** across noise, complexity, and OOD generalization remains an open research need. |
