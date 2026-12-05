# Paper Summary 05 — Symbolic Regression Review (2024)

| Field | Notes |
| --- | --- |
| **Paper title** | Interpretable scientific discovery with symbolic regression: a review |
| **Authors & Venue** | Nour Makke, Sanjay Chawla — *Artificial Intelligence Review* |
| **Publication year** | 2024 |
| **Research problem** | Synthesizing the rapid evolution of symbolic regression from classical genetic programming to modern deep learning and physics-informed approaches for scientific interpretability. |
| **Proposed algorithm** | Survey & taxonomy of SR methods: Genetic Programming (GP), Deterministic/Sparse Regression, Deep Reinforcement Learning (DSR), Transformer/Pretrained SR, and Physics-Informed SR. |
| **Dataset used** | Reviews benchmarks including Feynman, SRBench (PMLB), Nguyen, and domain-specific physics datasets. |
| **Mathematical formulation** | Formalizes SR as searching over expression space $\mathcal{F}$ (trees, grammars, or token sequences) to minimize $\mathcal{L}(y, f(X)) + \lambda C(f)$. |
| **Experimental setup** | Comparative synthesis of algorithmic families, search strategies, constant optimization, and scientific applications. |
| **Evaluation metrics** | Symbolic recovery, accuracy ($R^2$, NMSE), expression complexity, and runtime. |
| **Noise handling** | Identifies noise sensitivity as a persistent weakness across GP and neural SR methods, especially when numerical constants must be re-fit. |
| **Missing data** | Notes limited systematic study of incomplete/missing measurements in standard SR pipelines. |
| **Generalization** | Highlights that high training $R^2$ does not guarantee out-of-distribution extrapolation unless the true functional structure is recovered. |
| **Uncertainty** | Points out that most SR methods produce point-estimate expressions without calibrated uncertainty over model structure. |
| **Main findings** | Hybrid methods (combining neural priors or gradient-based constant optimization with symbolic search and physical constraints) represent the most promising frontier for scientific discovery. |
| **Limitations** | Review paper; identifies field-wide gaps in standardized extrapolation testing, noise/missing-data robustness, and uncertainty quantification. |
| **COSMOS relevance** | Provides the **broad taxonomy and conceptual framing** for COSMOS's literature review and justifies combining complexity control, UQ, and OOD evaluation. |
