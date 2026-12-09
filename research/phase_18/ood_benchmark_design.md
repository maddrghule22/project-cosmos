# OOD Benchmark Design

## 1. Algebraic OOD Splitting (`src/cosmos/evaluation/ood_splits.py`)
`algebraic_ood_split` constructs strictly disjoint in-domain and out-of-distribution sets:
- `X_train` and `X_id_test` are sampled uniformly from `train_range`.
- `X_ood` is sampled uniformly from the two-sided exterior `[ood_range[0], train_range[0]) U (train_range[1], ood_range[1]]`.

## 2. Benchmark Suite
| ID | Benchmark | Equation | Train Domain | OOD Domain |
|----|-----------|----------|--------------|------------|
| G01 | Polynomial | $2x^2 + 3x + 1$ | $[-2, 2]$ | $[-5, -2) \cup (2, 5]$ |
| G02 | Trigonometric | $\sin(x)$ | $[-\pi, \pi]$ | $[-4\pi, -\pi) \cup (\pi, 4\pi]$ |
| G03 | Exponential | $e^{-0.5x}$ | $[0, 3]$ | $[-2, 0) \cup (3, 8]$ |
| G04 | Rational | $1/(x^2 + 1)$ | $[-2, 2]$ | $[-6, -2) \cup (2, 6]$ |
| G13 | Unseen Family | $x\sin(x)$ | $[-\pi, \pi]$ | $[-2.5\pi, -\pi) \cup (\pi, 2.5\pi]$ |

## 3. ODE Generalization Benchmarks (`src/cosmos/evaluation/ode_generalization.py`)
- **Exponential Decay (G07):** $dx/dt = -0.5x$ integrated with `DOP853` (`rtol=1e-10, atol=1e-12`), trained on $x_0 \in \{1, 2, 3\}$ and tested on unseen $x_0 \in \{0.5, 4.0, 5.0\}$.
- **Harmonic Oscillator (G08–G10):** $\dot{x} = v$, $\dot{v} = -\omega^2 x$ ($\omega=2.0$), trained on $t \in [0, 10]$ and evaluated up to $t=30$ while monitoring mechanical energy $E = \frac{1}{2}v^2 + \frac{1}{2}\omega^2 x^2$.
