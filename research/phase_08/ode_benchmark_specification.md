# ODE Benchmark Specification — PROJECT COSMOS (Phase 08)

All 6 ODE benchmarks (`O01`–`O06`) are integrated using `scipy.integrate.solve_ivp` (`RK45`, `rtol=1e-9, atol=1e-9`) across 5 independent initial conditions over $t \in [0, 10]\,\text{s}$ (`200` points/trajectory), preserving the original governing equation alongside its first-order form.

| ID | Original Equation | First-Order Form | State Vars | Parameters | Units |
| --- | --- | --- | --- | --- | --- |
| **O01** | $\dot{x} = -kx$ | `dx/dt = -0.5*x` | `x` | `k = 0.5` | `t`: s, `k`: 1/s |
| **O02** | $\dot{x} = kx$ | `dx/dt = 0.2*x` | `x` | `k = 0.2` | `t`: s, `k`: 1/s |
| **O03** | $\ddot{x} = -\omega^2 x$ | `dx/dt = v; dv/dt = -4.0*x` | `x, v` | `w = 2.0` | `x`: m, `v`: m/s, `w`: rad/s |
| **O04** | $\ddot{x} = -c\dot{x} - kx$ | `dx/dt = v; dv/dt = -0.6*v - 4.0*x` | `x, v` | `c = 0.6, k = 4.0` | `c`: 1/s, `k`: 1/s² |
| **O05** | $\dot{x} = rx(1 - x/K)$ | `dx/dt = 0.8*x*(1 - x/10.0)` | `x` | `r = 0.8, K = 10.0` | `r`: 1/s |
| **O06** | $\dot{\mathbf{x}} = A\mathbf{x}$ | `dx1/dt = -0.1*x1 + 2.0*x2; dx2/dt = -2.0*x1 - 0.1*x2` | `x1, x2` | `a11=-0.1, a12=2.0, a21=-2.0, a22=-0.1` | `t`: s |
