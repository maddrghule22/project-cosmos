# PROJECT COSMOS
## Phase 05 — Evaluation Criteria and Benchmark Design

**Status:** Finalized Evaluation Specification (`11/11` Criteria Complete)  
**Discovery Targets:** Algebraic Functions (Track A) and Ordinary Differential Equations (Track B)  

---

## 1. Purpose

Establish a reproducible, scientifically defensible evaluation framework for measuring the **predictive accuracy, structural correctness, complexity, noise/missingness robustness, variable-selection quality, out-of-distribution (OOD) generalization, run-to-run stability, and physical consistency** of discovered scientific equations prior to building the discovery engine.

---

## 2. Evaluation Tracks & Metric Definitions

Metrics measuring fundamentally different properties are **always reported separately** rather than collapsed into a single opaque score.

### 2.1 Track A — Algebraic Equation Discovery Metrics

| Metric | Mathematical Definition / Protocol | Purpose |
| --- | --- | --- |
| **RMSE** | $\sqrt{\frac{1}{N}\sum_{i=1}^N (y_i - \hat{f}(X_i))^2}$ | Predictive error (in-domain & OOD) |
| **$R^2$** | $1 - \frac{\sum (y_i - \hat{f}(X_i))^2}{\sum (y_i - \bar{y})^2}$ | Explained variance |
| **Exact Symbolic Recovery** | Binary indicator: $\text{simplify}(\hat{f} - f^*) = 0$ (within coefficient tolerance $\epsilon_c$) | Exact law recovery rate |
| **Normalized Edit Distance (NED)** | $\min\!\left(1, \frac{\text{TreeEditDist}(\hat{T}, T^*)}{|T^*|}\right)$ (Matsubara et al., 2024) | Continuous structural similarity |
| **Variable Precision / Recall / F1** | Active variables in $\hat{f}$ vs. true active variables in $f^*$ | Irrelevant-variable filtering |
| **Relative Coefficient Error** | $\frac{1}{K}\sum_{k=1}^K \frac{|\hat{c}_k - c_k^*|}{|c_k^*|}$ (when structure matches) | Parameter estimation accuracy |
| **Expression Complexity $C(E)$** | Weighted node count of simplified SymPy expression tree | Equation simplicity / bloat control |
| **Extrapolation Error** | $\text{RMSE}_{\text{OOD}}$ and relative degradation $\text{RMSE}_{\text{OOD}} / \text{RMSE}_{\text{in}}$ on held-out range | Out-of-distribution generalization |
| **Discovery Stability** | Pairwise structural agreement (mean $1 - \text{NED}$) & coefficient CV across 5 seeds / bootstraps | Run-to-run & sampling stability |
| **Dimensional Consistency** | Binary check: LHS and RHS share identical $[M, L, T]$ dimensional exponents | Physical plausibility |

### 2.2 Track B — Ordinary Differential Equation (ODE) Discovery Metrics

| Metric | Mathematical Definition / Protocol | Purpose |
| --- | --- | --- |
| **Vector-Field RMSE & $R^2$** | Error between $\hat{g}(X)$ and true $g^*(X)$ on held-out states | Instantaneous derivative accuracy |
| **Term Precision / Recall / F1** | Active library/symbolic terms in $\hat{g}$ vs. true terms in $g^*$ | Sparse term recovery |
| **Coefficient Error** | $\|\hat{\Xi} - \Xi^*\|_F / \|\Xi^*\|_F$ and max relative parameter error | Parameter accuracy |
| **Trajectory Reconstruction RMSE** | $\sqrt{\frac{1}{M}\sum_{k=1}^M \|\hat{X}(t_k) - X^*(t_k)\|_2^2}$ via `solve_ivp` | Integrated dynamical fidelity |
| **Long-Horizon Prediction** | Trajectory RMSE over $t \in [T_{\text{train}}, T_{\text{extrap}}]$ and unseen initial conditions $X_0^{\text{test}}$ | Temporal & IC generalization |
| **Qualitative Dynamical Behavior** | Fixed-point count/stability, oscillation period/amplitude error, trajectory boundedness (no finite-time blow-up) | Physical & qualitative validity |
| **Derivative-Estimation Sensitivity** | Performance delta between finite differences, Savitzky-Golay, and weak/integral form | Noise robustness in $\dot{X}$ |
| **Observation Sparsity Sensitivity** | Recovery across dense, moderate, and sparse $\Delta t$ | Sampling-rate resilience |
| **Discovery Stability** | Term-inclusion probability & coefficient CI width across 5 seeds / bootstrap resamples | Structural uncertainty & stability |
| **Physical Consistency** | Dimensional match of $\dot{X}$ vs. $\hat{g}(X)$ + conservation/dissipation sign checks (e.g., $\dot{E} \le 0$ for damped systems) | Physical plausibility |

---

## 3. Benchmark Systems

Complete ground-truth equations, parameters, initial conditions, training/extrapolation domains, and SI dimensions are specified in [benchmark_suite.md](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/research/phase_05/benchmark_suite.md).

- **Track A (5 Algebraic Systems):** Polynomial, Trigonometric, Exponential, Rational, Newtonian Gravitation.
- **Track B (6 ODE Systems):** Exponential Decay, Exponential Growth, Simple Harmonic Oscillator, Damped Harmonic Oscillator, Nonlinear Pendulum, Lotka–Volterra System.

---

## 4. Data-Splitting & Extrapolation Protocol

1. **Interpolation Split (In-Domain):** Random 80% train / 20% in-domain validation split sampled within the training domain $\Omega_{\text{train}}$ (using fixed seed).
2. **Extrapolation Split (Out-of-Distribution):**
   - **Track A:** Evaluated on $\Omega_{\text{OOD}}$ strictly outside $\Omega_{\text{train}}$ (e.g., $1.5\times$–$3\times$ range extension or shifted intervals).
   - **Track B:** Evaluated on **future time horizons** $t \in (T_{\text{train}}, 2 T_{\text{train}}]$ and **unseen initial conditions** $X_0^{\text{OOD}}$ outside the training phase-space envelope.

---

## 5. Controlled Experimental Conditions

All conditions are tested **individually** (one-factor-at-a-time) and in **selected combinations** (e.g., 10% noise + 10% missingness + 3 dummy variables):

| Factor | Levels Tested | Protocol Details |
| --- | --- | --- |
| **Measurement Noise** | `0%, 1%, 5%, 10%, 20%, 30%` | Additive zero-mean Gaussian noise scaled to target/state std: $\sigma_{\text{noise}} = p \cdot \text{std}(y_{\text{clean}})$ |
| **Missing Observations** | `0%, 5%, 10%, 20%, 30%` | Track A: MCAR feature/target masking; Track B: randomly dropped timestamps creating irregular $\Delta t$ |
| **Irrelevant Variables** | `0, 2, 5, 10` dummy variables | Uncorrelated & moderately correlated ($\rho = 0.5$) distractor variables |
| **Sampling Density** | `Dense, Moderate, Sparse` | Track A: $N \in \{500, 150, 50\}$; Track B: $\Delta t \in \{0.01, 0.05, 0.15\}\text{ s}$ |
| **Random Seeds** | Minimum `5` seeds (`0, 1, 2, 3, 4`) | Controls noise realizations, missingness masks, splits, and stochastic search |

---

## 6. Model Comparison Methods

Each track evaluates at least three approaches (baselines + primary symbolic/sparse engines):
- **Track A (Algebraic):**
  1. Linear & Polynomial Regression (OLS baseline).
  2. Lasso / Sparse Polynomial Basis Regression.
  3. **PySR** (Evolutionary Symbolic Regression).
- **Track B (ODE):**
  1. Polynomial Derivative Regression (unregularized OLS baseline).
  2. **Standard SINDy (`STLSQ`)** via PySINDy (finite-difference & Savitzky-Golay).
  3. **Weak SINDy / Ensemble-SINDy** (integral weak form + bootstrap UQ).

---

## 7. Candidate Selection Protocol

COSMOS evaluates multi-objective candidate selection:

$$\min_{E} \left[ L_{\mathrm{prediction}}(E),\; C(E),\; L_{\mathrm{generalization}}(E),\; L_{\mathrm{constraints}}(E) \right]$$

- **Synthetic Ground-Truth Experiments:** Structural recovery (`NED`, exact recovery, F1) is measured to validate whether multi-objective selection actually recovers true laws.
- **Model-Selection Baselines Compared:**
  1. **Prediction-Only Selection:** Lowest in-domain validation RMSE.
  2. **Complexity-Penalized Selection:** AIC / BIC / PySR default score.
  3. **COSMOS Reliability-Aware Selection:** Pareto / weighted selection incorporating OOD validation, bootstrap stability, and physical constraint checks.

---

## 8. Initial Acceptance Targets

- **Synthetic Equation Recovery:** $\ge 80\%$ exact recovery on clean/low-noise controlled benchmarks.
- **Variable Selection:** F1 $\ge 0.85$ on controlled dummy-variable benchmarks.
- **Noise & Missingness Coverage:** Complete evaluation curves through `30%` noise and `30%` missing observations.
- **Reproducibility:** Minimum `5` independent random seeds per experimental condition.
- **Baseline Coverage:** Minimum `3` discovery approaches per track.

---

## 9. Reproducibility Requirements

Every experiment run must emit a structured JSON manifest conforming to [reproducibility_schema.json](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/research/phase_05/reproducibility_schema.json), capturing ground truth, dataset config, seed, train/OOD domains, noise/missingness config, algorithm & version, hyperparameters, discovered equation, all metrics, and runtime/memory usage.

---

## 10. Phase 05 Completion Checklist (`11/11`)

- [x] Algebraic metrics defined.
- [x] ODE-specific metrics defined.
- [x] Benchmark systems selected ([benchmark_suite.md](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/research/phase_05/benchmark_suite.md)).
- [x] Data-splitting strategy defined.
- [x] Noise and missingness protocols defined.
- [x] Irrelevant-variable experiments designed.
- [x] Extrapolation protocol established.
- [x] Model comparison methods selected.
- [x] Acceptance targets documented.
- [x] Reproducibility requirements established ([reproducibility_schema.json](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/research/phase_05/reproducibility_schema.json)).
- [x] Evaluation specification saved in the repository.
