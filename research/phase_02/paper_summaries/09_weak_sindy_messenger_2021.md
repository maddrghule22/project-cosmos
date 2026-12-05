# Paper Summary 09 — Weak SINDy (WSINDy, 2021)

| Field | Notes |
| --- | --- |
| **Paper title** | Weak SINDy for partial differential equations |
| **Authors & Venue** | Daniel A. Messenger, David M. Bortz — *Journal of Computational Physics* |
| **Publication year** | 2021 |
| **Research problem** | Eliminating pointwise numerical differentiation in sparse equation discovery so that governing equations can be recovered under extreme measurement noise. |
| **Proposed algorithm** | **Weak SINDy (WSINDy)**: multiplies the candidate equation by smooth, compactly supported test functions and integrates by parts to shift all derivatives onto the test functions. |
| **Dataset used** | Canonical nonlinear PDEs (Burgers', KdV, Kuramoto-Sivashinsky, Navier-Stokes) and ODE variants under high noise (up to SNR ≈ 1 / 50%+ noise). |
| **Mathematical formulation** | Instead of $\dot{u} = \Theta(u)\Xi$, solves $\langle \phi, \dot{u} \rangle = -\langle \dot{\phi}, u \rangle = \langle \phi, \Theta(u)\Xi \rangle$ using separable smooth test functions $\phi$ evaluated efficiently via FFT convolutions in $\mathcal{O}(N^{D+1}\log N)$. |
| **Experimental setup** | Clean and heavily noise-corrupted spatiotemporal grids; automated threshold learning for STLSQ and continuum scale invariance. |
| **Evaluation metrics** | Coefficient error, true positive ratio of active terms, and maximum tolerable noise level. |
| **Noise handling** | **State-of-the-art**: integration acts as a natural low-pass filter, achieving machine-precision on clean data and accurate recovery even at 50%+ noise. |
| **Missing data** | Standard FFT convolution assumes uniform grids, though general weak-form quadrature can be adapted to irregular samples. |
| **Generalization** | Recovers true analytical operators that generalize across initial/boundary conditions. |
| **Uncertainty** | Deterministic sparse regression; no built-in UQ (later combined with ensembling in E-SINDy). |
| **Main findings** | Shifting derivatives onto analytical test functions completely bypasses finite-difference noise amplification and enables *a priori* test-function selection based on Fourier spectra. |
| **Limitations** | (1) Still depends on a pre-defined library $\Theta$; (2) Choice of test-function support/width trades off noise suppression against high-frequency feature resolution. |
| **COSMOS relevance** | **Primary technical solution for `RO2` in ODE discovery** — COSMOS can adopt weak/integral-form ODEs to avoid noisy numerical differentiation. |
