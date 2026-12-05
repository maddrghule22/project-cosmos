# Paper Summary 02 — AI Feynman (2020)

| Field | Notes |
| --- | --- |
| **Paper title** | AI Feynman: A physics-inspired method for symbolic regression |
| **Authors & Venue** | Silviu-Marian Udrescu, Max Tegmark — *Science Advances* |
| **Publication year** | 2020 |
| **Research problem** | Overcoming the exponential combinatorial search space of symbolic regression for multi-variable physical laws. |
| **Proposed algorithm** | **AI Feynman**: a recursive neuro-symbolic pipeline combining dimensional analysis, neural network function approximation, symmetry/separability detection, and brute-force/polynomial symbolic search. |
| **Dataset used** | 100 equations from *The Feynman Lectures on Physics* (Feynman Symbolic Regression Database) plus 20 additional harder physics equations. |
| **Mathematical formulation** | Trains a smooth MLP $\hat{f}_{\text{NN}}(x)$ on $(X, y)$ to query derivatives and invariances; tests translational/scaling symmetries ($f(x_1+c, x_2-c) = f(x_1, x_2)$), additive separability ($f(x_1, x_2) = g(x_1) + h(x_2)$), and multiplicative separability ($f(x_1, x_2) = g(x_1)h(x_2)$) to recursively decompose $y = f(X)$ into lower-dimensional subproblems. |
| **Experimental setup** | Clean and noise-injected synthetic datasets generated from the 100 Feynman + 20 bonus equations; compared against Eureqa. |
| **Evaluation metrics** | Exact symbolic equation recovery rate (% of equations solved) and noise tolerance threshold. |
| **Noise handling** | Uses neural network smoothing to resist moderate noise, though performance degrades at higher noise levels where symmetry/separability tests become unreliable. |
| **Missing data** | Not addressed; assumes complete feature vectors. |
| **Generalization** | Recovers exact physical laws when decomposition succeeds, yielding strong extrapolation. |
| **Uncertainty** | No native uncertainty quantification on discovered expressions. |
| **Main findings** | Discovered 100/100 Feynman equations (vs. 71/100 for Eureqa) and 90% (vs. 15%) on harder physics equations by exploiting physical structure (units, symmetry, separability). |
| **Limitations** | (1) Later benchmark studies (Matsubara et al., 2024) showed original Feynman sampling ranges were narrow/unrealistic and lacked dummy variables; (2) Symmetry/separability tests rely on accurate neural network interpolation and can fail under high noise or sparse sampling; (3) Computationally heavy pipeline. |
| **COSMOS relevance** | **Primary reference** for physics-inspired algebraic discovery, dimensional analysis, and structural decomposition in COSMOS. |
