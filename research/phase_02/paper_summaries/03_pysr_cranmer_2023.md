# Paper Summary 03 — PySR (2023)

| Field | Notes |
| --- | --- |
| **Paper title** | Interpretable Machine Learning for Science with PySR and SymbolicRegression.jl |
| **Authors & Venue** | Miles Cranmer — *arXiv:2305.01582* |
| **Publication year** | 2023 |
| **Research problem** | Making high-performance, scalable evolutionary symbolic regression accessible to scientific workflows in Python while maintaining strict interpretability and customizability. |
| **Proposed algorithm** | **PySR / SymbolicRegression.jl**: multi-population asynchronous evolutionary symbolic regression with an `Evolve-Simplify-Optimize` loop, tournament selection, simulated annealing, and BFGS constant optimization. |
| **Dataset used** | **EmpiricalBench** (historical empirical scientific laws such as Kepler's laws, Hubble's law, Planck's law, etc.) alongside standard SR benchmarks. |
| **Mathematical formulation** | Multi-objective Pareto optimization minimizing prediction loss $\mathcal{L}(y, \hat{f}(X))$ subject to expression complexity $C(\hat{f})$ (weighted operator/variable count), with adaptive parsimony penalties to prevent expression bloat. |
| **Experimental setup** | Evaluates Pareto-optimal expressions across complexity levels using custom operator sets, constraints (e.g., nesting limits), and multi-core Julia SIMD execution (`DynamicExpressions.jl`). |
| **Evaluation metrics** | Pareto frontier of MSE/loss vs. complexity, EmpiricalBench law recovery, and wall-clock runtime. |
| **Noise handling** | Supports custom loss functions (e.g., L1, Huber) and complexity-penalized model selection; however, purely training-loss Pareto selection can still overfit noisy data without external validation. |
| **Missing data** | Not natively handled in core expression evaluation (requires upstream imputation or masking). |
| **Generalization** | Pareto-selected low-complexity expressions often extrapolate well, though selection among Pareto-optimal candidates remains sensitive to noise and range. |
| **Uncertainty** | No built-in Bayesian posterior; uncertainty must be layered externally (e.g., bootstrapping/ensembling). |
| **Main findings** | Combining fast Julia expression evaluation, algebraic simplification, and gradient-based constant optimization (`BFGS`) significantly outperforms traditional pure-GP baselines in speed and accuracy. |
| **Limitations** | (1) Stochastic search does not guarantee global optimum; (2) No native dimensional/unit constraints out-of-the-box without custom constraints; (3) No native missing-data handling or built-in UQ; (4) Selection of the "best" equation on the Pareto front remains a key challenge. |
| **COSMOS relevance** | **Core algebraic discovery engine candidate** for COSMOS; ideal for RTX 4050 + multi-core CPU workstation experimentation and custom complexity/constraint integration. |
