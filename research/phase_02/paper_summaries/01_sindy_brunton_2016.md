# Paper Summary 01 — SINDy (2016)

| Field | Notes |
| --- | --- |
| **Paper title** | Discovering governing equations from data by sparse identification of nonlinear dynamical systems |
| **Authors & Venue** | Steven L. Brunton, Joshua L. Proctor, J. Nathan Kutz — *PNAS* |
| **Publication year** | 2016 |
| **Research problem** | Recovering explicit, parsimonious nonlinear ordinary differential equations (ODEs) directly from time-series state measurements without prior knowledge of the functional form. |
| **Proposed algorithm** | **SINDy** (Sparse Identification of Nonlinear Dynamics) using **STLSQ** (Sequentially Thresholded Least Squares). |
| **Dataset used** | Canonical simulated dynamical systems: Lorenz attractor, nonlinear oscillators (e.g., Duffing/cubic), Hopf normal form, and fluid vortex shedding behind a circular cylinder (POD modes). |
| **Mathematical formulation** | $\dot{\mathbf{X}} = \Theta(\mathbf{X})\Xi$, where $\mathbf{X}$ is the state snapshot matrix, $\dot{\mathbf{X}}$ is the time-derivative matrix, $\Theta(\mathbf{X})$ is a candidate nonlinear function library (polynomials, trigonometric terms), and $\Xi$ is a sparse coefficient matrix solved via iterative least squares + hard thresholding ($\|\xi_k\| < \lambda \Rightarrow 0$). |
| **Experimental setup** | Trajectory snapshots sampled over time; derivatives computed numerically (e.g., finite differences or total variation regularized differentiation for noisy data); STLSQ applied with sparsity threshold $\lambda$. |
| **Evaluation metrics** | Exact term recovery, coefficient accuracy, and trajectory reconstruction error via forward ODE integration. |
| **Noise handling** | Vulnerable to direct finite-difference noise amplification; paper notes Total Variation Regularized Differentiation (TVRegDiff) as a mitigation for noisy state measurements. |
| **Missing data** | Not natively handled; assumes regularly sampled, complete state trajectories. |
| **Generalization** | Recovers true analytical vector fields that generalize to unseen initial conditions when the true terms are present in $\Theta(\mathbf{X})$. |
| **Uncertainty** | Deterministic point estimates for $\Xi$; no native posterior or bootstrap uncertainty quantification. |
| **Main findings** | Physical dynamical systems are typically sparse in an appropriate basis; STLSQ accurately recovers chaotic systems (Lorenz) and reduced-order fluid dynamics models with far lower data requirements than deep learning. |
| **Limitations** | (1) Requires true governing terms to exist in the pre-specified library $\Theta(\mathbf{X})$; (2) Sensitive to numerical differentiation errors under measurement noise; (3) Struggles with high-dimensional state spaces without prior dimensionality reduction (e.g., POD); (4) Manual tuning of threshold $\lambda$. |
| **COSMOS relevance** | **Core baseline** for COSMOS's differential equation discovery module. Directly motivates COSMOS's investigation of derivative-free/weak formulations, noise-robustness, and uncertainty quantification. |
