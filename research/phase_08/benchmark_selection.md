# Benchmark Selection — PROJECT COSMOS (Phase 08)

## 1. Selection Rationale

- **Track A (`A01`–`A08`):** Selected to span linear, polynomial, trigonometric, exponential, rational (pole at $x=-2$), multivariable ($x_1, x_2$), mixed polynomial-trig, and domain-restricted ($\sqrt{x+3}$, $x>-3$) expressions.
- **Track B (`O01`–`O06`):** Selected to span 1st-order linear decay/growth, 2nd-order undamped & damped harmonic oscillators, nonlinear logistic growth, and 2D coupled linear systems.
- **External Benchmarks:**
  - Use **SRSD** and **AI Feynman** primarily for **Track A**.
  - Use **PySINDy examples** and COSMOS-generated trajectories for **Track B**.
  - Use **SRBench** strictly as a secondary comparison resource (general PMLB regression tasks are not treated as physical-law recovery).
