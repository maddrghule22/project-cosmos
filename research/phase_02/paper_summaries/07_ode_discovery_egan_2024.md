# Paper Summary 07 — Uncertainty-Aware ODE Discovery (2024)

| Field | Notes |
| --- | --- |
| **Paper title** | Automatically discovering ordinary differential equations from data with sparse regression |
| **Authors & Venue** | Kevin Egan, Weizhen Li, Rui Carvalho — *Communications Physics* |
| **Publication year** | 2024 |
| **Research problem** | Automated ODE discovery from noisy, finite-length empirical time series without manual hyperparameter guessing, while quantifying confidence in discovered parameters. |
| **Proposed algorithm** | Integrated pipeline: **Savitzky-Golay denoising & differentiation** + **sparse regression** + **bootstrap resampling** for parameter and structural confidence intervals. |
| **Dataset used** | 3D chaotic and non-chaotic ODE systems tested across varied initial conditions, trajectory lengths, and signal-to-noise ratios (SNRs). |
| **Mathematical formulation** | Applies Savitzky-Golay polynomial smoothing to estimate $\dot{X}(t)$, solves sparse regression $\dot{X} = \Theta(X)\Xi$, and performs $B$ bootstrap resamples of the data to compute empirical confidence intervals and term-selection stability. |
| **Experimental setup** | Systematic sweep over SNRs, time-series lengths, and initial conditions; benchmarked against standard SINDy + AIC model selection. |
| **Evaluation metrics** | Equation recovery accuracy, parameter confidence interval coverage, and model selection stability vs. AIC-SINDy. |
| **Noise handling** | Savitzky-Golay smoothing mitigates moderate observation noise, though extreme noise or sharp transients remain challenging. |
| **Missing data** | Primarily targets uniformly sampled time series (Savitzky-Golay assumes uniform grids). |
| **Generalization** | Evaluates recovered ODEs across varied initial conditions. |
| **Uncertainty** | **Core strength**: uses bootstrap confidence intervals to quantify coefficient uncertainty and distinguish stable terms from spurious noise-induced terms. |
| **Main findings** | Bootstrap-based sparse regression outperforms standard SINDy + AIC under moderate noise and provides actionable uncertainty estimates on discovered ODEs. |
| **Limitations** | (1) Relies on Savitzky-Golay differentiation, which assumes uniform sampling and can oversmooth sharp dynamics; (2) Library-dependent; (3) Bootstrapping increases runtime linearly with $B$. |
| **COSMOS relevance** | **Key reference for `RO7` (discovery uncertainty)** — demonstrates how bootstrap confidence intervals can separate reliable discoveries from spurious fits. |
