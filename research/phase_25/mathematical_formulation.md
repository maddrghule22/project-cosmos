# Mathematical Formulation

- **Algebraic Discovery:** Given $y = f(\mathbf{x}) + \epsilon$, minimize $\big(L_{\text{prediction}}(E), C(E), L_{\text{OOD}}(E), U(E)\big)$ via 3-layer selection: Layer 1 hard physics/domain gates, Layer 2 Pareto frontier on `(validation_rmse, complexity)`, Layer 3 evidence ranking over log-normalized error, complexity, stability, and physics status.
- **ODE Discovery:** Given $\dot{\mathbf{x}} = F(\mathbf{x}, \mathbf{u}, t)$, integrate candidate polynomial features over sub-intervals $[t_a, t_b]$ via trapezoidal quadrature and solve STLSQ across thresholds, evaluating trajectory RMSE and conservation drift.
