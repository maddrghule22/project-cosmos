# Paper Summary 04 — SRSD Benchmark (2024)

| Field | Notes |
| --- | --- |
| **Paper title** | Rethinking Symbolic Regression Datasets and Benchmarks for Scientific Discovery |
| **Authors & Venue** | Yoshitomo Matsubara, Naoya Chiba, Ryo Igarashi, Yoshitaka Ushiku — *Journal of Data-centric Machine Learning Research (DMLR)* |
| **Publication year** | 2024 |
| **Research problem** | Existing SR benchmarks (e.g., original AI Feynman dataset) use unrealistic sampling ranges, ignore physical units/magnitudes, contain duplicates, and omit irrelevant (dummy) variables, leading to inflated recovery scores. |
| **Proposed algorithm** | Benchmark & evaluation protocol: **SRSD-Feynman** (120 realistic physics datasets + 120 datasets with dummy variables) and **Normalized Edit Distance (NED)** metric. |
| **Dataset used** | 240 total datasets derived from Feynman physics equations, categorized into Easy, Medium, and Hard tiers with physically realistic variable ranges. |
| **Mathematical formulation** | **NED** measures structural similarity between predicted expression tree $\hat{T}$ and ground-truth tree $T^*$: $\text{NED}(\hat{T}, T^*) = \min(1, \frac{\text{EditDist}(\hat{T}, T^*)}{|T^*|})$, avoiding binary all-or-nothing evaluation. |
| **Experimental setup** | Evaluates multiple SR baselines (gplearn, AFP, DSR, uDSR, PySR, AI Feynman, etc.) on SRSD with and without dummy variables. |
| **Evaluation metrics** | Exact symbolic recovery rate, $R^2$, and Normalized Edit Distance (NED). |
| **Noise handling** | Evaluates structural recovery under realistic magnitudes; highlights that dummy variables + wide dynamic ranges severely degrade standard SR algorithms. |
| **Missing data** | Not specifically tested in SRSD. |
| **Generalization** | Emphasizes physically realistic domains rather than uniform $[1, 5]$ sampling. |
| **Uncertainty** | Not addressed directly. |
| **Main findings** | Many state-of-the-art SR methods drop sharply in performance on SRSD compared to the original Feynman benchmark, especially when dummy variables are introduced. NED correlates much better with human expert judgment than $R^2$ or binary accuracy. |
| **Limitations** | Focuses on algebraic physics equations rather than ODE/dynamical systems; does not explicitly test missing observations. |
| **COSMOS relevance** | **Primary benchmark & metric reference** for COSMOS's algebraic discovery, irrelevant-variable identification (`RO3`), and structural evaluation (`NED`). |
