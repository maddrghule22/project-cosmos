# Mathematical Foundations — PROJECT COSMOS (Phase 04)

**Phase:** 04 of 25 — Research Foundation  
**Status:** Completed (`10/10` Topics & Exercises Verified)  

---

## 1. Purpose

PROJECT COSMOS must distinguish between an equation that merely fits observed training points and one that faithfully represents the underlying mathematical or physical law. This document consolidates the mathematical foundations and executed Python experiments across all 6 notebooks in `research/phase_04/`.

---

## 2. Core Mathematical Foundations & Experimental Findings

### 2.1 Linear Algebra & Least Squares ([linear_algebra.ipynb](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/research/phase_04/linear_algebra.ipynb))
- **Theory:** Basis and sparse regression solve $\Theta(X)\xi \approx y$. Rank deficiency and collinear columns inflate the condition number $\kappa(\Theta) = \sigma_{\max}/\sigma_{\min}$, destabilizing coefficient estimates.
- **Exercise 01 Result:** On noisy data from $y = 4x + 7$ ($\sigma = 1.0$), SVD-based least squares recovered `intercept = 7.0644`, `slope = 3.9420` (`RMSE = 0.9084`, rank `2`). Narrowing the sampling domain from `[0, 5.0]` to `[0, 0.2]` increased the polynomial design-matrix condition number from `2.01e+02` to `5.89e+02`.
- **Plot:** [ex01_least_squares.png](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/research/phase_04/exercise_results/ex01_least_squares.png)

### 2.2 Calculus, Symbolic Equivalence & Numerical Differentiation ([calculus.ipynb](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/research/phase_04/calculus.ipynb))
- **Theory:** Symbolic simplification prevents treating equivalent expression trees (e.g., $(x+1)^2$ vs. $x^2 + 2x + 1$) as distinct laws. Meanwhile, finite-difference differentiation $\frac{x(t_{i+1})-x(t_{i-1})}{t_{i+1}-t_{i-1}}$ amplifies high-frequency noise.
- **Exercise 02 Result (SymPy):** Verified $\frac{d}{dx}(x^3+2x^2+5x+1) = 3x^2+4x+5$, $\int(3x^2+4x+5)\,dx = x^3+2x^2+5x+C$, $\text{simplify}((x+1)^2 - x^2) = 2x+1$, and equivalence `(x+1)^2 == x^2+2x+1` (`True`).
- **Exercise 03 Result ($x(t)=5e^{-0.4t}$):** Central finite-difference RMSE jumped from `0.00203` (clean) to `1.94399` under $\sigma=0.15$ noise; Savitzky-Golay smoothing reduced this to `0.39604`. This directly motivates **Weak SINDy** (integral weak-form ODEs) in later phases.
- **Plot:** [ex03_numerical_diff_noise.png](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/research/phase_04/exercise_results/ex03_numerical_diff_noise.png)

### 2.3 Ordinary Differential Equations & Classical Physics ([differential_equations.ipynb](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/research/phase_04/differential_equations.ipynb))
- **Theory:** Dynamical systems $\dot{X} = F(X, t)$ require numerical integration (`solve_ivp`) for trajectory evaluation and phase-portrait verification.
- **Exercise 04 Result:** Simulating $\ddot{x} = -4x$ ($x(0)=1, \dot{x}(0)=0$) matched $x(t)=\cos(2t)$ within `6.32e-09` max error; RC circuit $\dot{V} = -V/(RC)$ matched $5e^{-t/(RC)}$ within `2.29e-03`.
- **Plot:** [ex04_harmonic_oscillator.png](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/research/phase_04/exercise_results/ex04_harmonic_oscillator.png)

### 2.4 Optimization & Sparse Regression ([optimization.ipynb](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/research/phase_04/optimization.ipynb))
- **Theory:** Minimizing $\|y - \Theta(X)\xi\|_2^2 + \lambda\|\xi\|_1$ promotes sparsity over L2 shrinkage.
- **Exercise 05 Result:** On $y = 2.5x^2 - 1.5\sin(x) + \epsilon$ with library $[1, x, x^2, x^3, \sin(x), \cos(x)]$, Lasso (`alpha=0.1`) exact-zeroed `1` and `cos(x)` (`x^2: 2.493`, `sin(x): -0.762`), whereas Ridge kept all 6 terms non-zero. Note that L1 shrinkage biases active coefficients (`-0.762` vs `-1.50`), motivating two-stage `STLSQ` (threshold + unpenalized least-squares refit).
- **Plot:** [ex05_lasso_sparsity.png](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/research/phase_04/exercise_results/ex05_lasso_sparsity.png)

### 2.5 Probability, Statistics & Model Selection ([probability_statistics.ipynb](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/research/phase_04/probability_statistics.ipynb))
- **Theory:** Bootstrap resampling quantifies coefficient/structural uncertainty, while AIC/BIC penalize unnecessary complexity ($k$).
- **Experiment Result:** Across 200 bootstrap resamples on noisy quadratic data with an irrelevant $x^3$ term, the 95% CI for $x^3$ included zero (`[-0.157, 0.095]`), while $x^2$ excluded zero (`[2.559, 4.354]`). Both AIC (`36.31` vs `37.97`) and BIC (`42.59` vs `46.35`) selected the true quadratic despite the cubic's lower RSS (`98.88` vs `99.44`).

### 2.6 Dimensional Analysis, Classical Physics & Identifiability ([dimensional_analysis.ipynb](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/research/phase_04/dimensional_analysis.ipynb))
- **Theory:** Physical laws must match $[M, L, T]$ dimensions; narrow training domains create non-identifiability.
- **Experiment Result:** Dimensional vector checks validated $F=ma$ (`[1, 1, -2]`) and $F=Gm_1m_2/r^2$ (`[1, 1, -2]`) while rejecting $F=mv$ (`[1, 1, -1]`). On `[-0.1, 0.1]`, $y=2x$ approximated $y=2x+5x^3$ with `RMSE = 0.00203`, but diverged to `RMSE = 63.54514` on `[1.0, 3.0]` — demonstrating why OOD extrapolation testing is mandatory.

---

## 3. Phase 04 Completion Checklist (`10/10`)

- [x] **Linear algebra:** Matrix operations, least squares, rank and SVD
- [x] **Calculus:** Derivatives, partial derivatives and numerical differentiation
- [x] **ODE theory:** Initial conditions, analytical and numerical solutions
- [x] **Optimization:** Least squares, L1/L2 regularization and sparsity
- [x] **Statistics:** Noise, distributions, confidence intervals and bootstrap
- [x] **Model selection:** Complexity, AIC, BIC and Pareto trade-offs
- [x] **Classical physics:** Mechanics, oscillators, gravitation and circuits
- [x] **Dimensional analysis:** Units and physical consistency
- [x] **Identifiability:** Ambiguity and insufficient observations demonstrated
- [x] **Python exercises:** All 5 core exercises + supplementary demos executed and saved in [exercise_summary.json](file:///c:/Users/darsh/OneDrive/Desktop/project%20cosmos/research/phase_04/exercise_results/exercise_summary.json)
