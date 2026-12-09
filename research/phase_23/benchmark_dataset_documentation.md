# Benchmark Dataset Documentation

## 1. Track A Algebraic Benchmarks (`experiments/phase_23/runners/run_algebraic_benchmarks.py`)
`A01` ($3x+5$), `A02` ($2x^2+3x+1$), `A03` ($\sin x$), `A04` ($e^{-0.5x}$), `A06` ($x_1^2+2x_2$), `A07` ($x^2+0.5\sin x$), and published physics benchmark `FEYNMAN_KE` ($0.5mv^2$) across `clean` and `robust_n10_d5` (10% noise, 10% missingness, 5 dummy variables), evaluated on both in-domain test and OOD splits.

## 2. Track B ODE Benchmarks (`experiments/phase_23/runners/run_ode_benchmarks.py`)
`O01` (exponential decay), `O03` (harmonic oscillator), `O04` (damped oscillator), and `O05` (logistic growth) across `clean`, `noise_5pct`, and `long_horizon` ($t_{\text{end}}=20$).
