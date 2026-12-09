# Identifiability Analysis (G05)

## 1. Narrow-Domain Identifiability
Near $x = 0$, $\sin(x) \approx x - \frac{x^3}{6}$. When training data is restricted to a narrow interval $x \in [-0.25, 0.25]$, linear and cubic surrogates fit the local observations with near-zero error, making global identification ambiguous under noise or limited operator sets.

## 2. Observed Results (`results/phase_18/algebraic/predictions/identifiability.csv`)
- On noiseless $y = \sin(x)$ with `unary_operators=["sin", "cos"]`, PySR recovered `sin(x)` in `5/5` seeds on both `narrow_0.25` ($[-0.25, 0.25]$) and `wide_pi` ($[-\pi, \pi]$) with `0.0` ID and OOD RMSE.
- However, this relies on noiseless exact floating-point agreement; in the presence of noise on $[-0.25, 0.25]$, $E_1(x) = x$ and $E_2(x) = \sin(x)$ become statistically indistinguishable, motivating active domain expansion.
