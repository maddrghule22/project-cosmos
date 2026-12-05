# Paper Summary 06 — Derivative-Based SINDy (DSINDy, 2023)

| Field | Notes |
| --- | --- |
| **Paper title** | Derivative-based SINDy (DSINDy): Addressing the challenge of discovering governing equations from noisy data |
| **Authors & Venue** | Jacqueline Wentz, Alireza Doostan — *Computer Methods in Applied Mechanics and Engineering* |
| **Publication year** | 2023 |
| **Research problem** | Standard SINDy degrades severely under measurement noise because numerical differentiation amplifies high-frequency noise and decouples derivative estimation from sparse regression. |
| **Proposed algorithm** | **DSINDy**: combines projection-based state denoising with simultaneous derivative estimation and sparse equation recovery formulated as a **Second-Order Cone Program (SOCP)**. |
| **Dataset used** | Chaotic and nonlinear ODE benchmarks: Van der Pol oscillator, Duffing oscillator, and Rössler attractor under varying noise levels. |
| **Mathematical formulation** | Uses a projection operator onto a smooth functional basis to denoise state measurements $\tilde{X}$, then solves a joint SOCP optimizing both state derivatives $\dot{X}$ and sparse coefficients $\Xi$ subject to noise-bound constraints derived from theoretical projection error bounds. |
| **Experimental setup** | Simulated trajectories corrupted with additive Gaussian noise; compared against standard SINDy with finite differences and smoothed derivatives. |
| **Evaluation metrics** | Coefficient recovery error, structural term recovery, and robustness across noise levels. |
| **Noise handling** | **Core strength**: joint SOCP + projection denoising avoids decoupled differentiation errors and provides theoretical guidance for hyperparameter/threshold selection. |
| **Missing data** | Assumes regularly sampled trajectories for projection basis construction. |
| **Generalization** | Improved recovery of true governing equations leads to accurate long-horizon trajectory simulation on unseen initial conditions. |
| **Uncertainty** | Deterministic convex optimization (SOCP); does not output posterior distributions over terms. |
| **Main findings** | Simultaneously estimating derivatives and sparse coefficients significantly outperforms sequential differentiate-then-regress SINDy in high-noise regimes while reducing manual tuning. |
| **Limitations** | (1) Higher computational cost than STLSQ due to SOCP solving; (2) Still relies on a pre-defined candidate library $\Theta(X)$; (3) Basis projection assumes sufficient temporal smoothness. |
| **COSMOS relevance** | Directly informs COSMOS's **noise-resistant ODE discovery** strategy (`RO2`) and highlights why decoupled finite-difference SINDy fails on noisy data. |
