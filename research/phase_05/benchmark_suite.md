# Benchmark Suite Specification — PROJECT COSMOS (Phase 05)

Every benchmark system below has documented ground-truth equations, parameters, initial conditions (Track B), training/OOD domains, and physical units (`[M, L, T]`).

---

## 1. Track A — Algebraic Benchmark Systems (5 Systems)

| ID | System | Ground-Truth Equation | Parameters | Training Domain $\Omega_{\text{train}}$ | Extrapolation Domain $\Omega_{\text{OOD}}$ | Units / Dimensions |
| --- | --- | --- | --- | --- | --- | --- |
| **A1** | **Polynomial** | $y = 2.5x_1^2 - 1.5x_1x_2 + 0.8x_2 + 3.0$ | $c = [2.5, -1.5, 0.8, 3.0]$ | $x_1, x_2 \in [-2, 2]$ | $x_1, x_2 \in [-5, -2) \cup (2, 5]$ | Dimensionless |
| **A2** | **Trigonometric** | $y = 3.0\sin(2.0x_1) + 1.5\cos(x_2)$ | $A=3.0, \omega=2.0, B=1.5$ | $x_1 \in [-\pi, \pi], x_2 \in [-\pi, \pi]$ | $x_1, x_2 \in [-2\pi, -\pi) \cup (\pi, 2\pi]$ | $x_1, x_2$ in rad; $y$ dimensionless |
| **A3** | **Exponential** | $y = 4.0 e^{-0.5 x_1} + 0.5 x_2$ | $A=4.0, k=0.5, b=0.5$ | $x_1 \in [0, 4], x_2 \in [0, 4]$ | $x_1 \in (4, 8], x_2 \in (4, 8]$ | Dimensionless |
| **A4** | **Rational** | $y = \frac{2.0 x_1}{1.0 + 0.5 x_2^2}$ | $a=2.0, b=0.5$ | $x_1 \in [0.5, 4], x_2 \in [-2, 2]$ | $x_1 \in (4, 8], x_2 \in [-5, -2) \cup (2, 5]$ | Dimensionless |
| **A5** | **Newtonian Gravitation** | $F = G \frac{m_1 m_2}{r^2}$ | $G = 6.674 \times 10^{-11}$ (or normalized $G=1.0$ in unit-scaled tests) | $m_1, m_2 \in [1, 10]\,\text{kg}$, $r \in [1, 5]\,\text{m}$ | $m_1, m_2 \in (10, 20]\,\text{kg}$, $r \in (5, 12]\,\text{m}$ | $[F]=MLT^{-2}, [G]=M^{-1}L^3T^{-2}$ |

---

## 2. Track B — ODE Benchmark Systems (6 Systems)

| ID | System | Ground-Truth Equations | Parameters | Initial Conditions $X_0$ | Training Horizon $T_{\text{train}}$ | Extrapolation Horizon / IC | Units / Dimensions |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **B1** | **Exponential Decay** | $\dot{x} = -k x$ | $k = 0.5\,\text{s}^{-1}$ | $x(0) = 5.0$ | $t \in [0, 5]\,\text{s}$ | $t \in (5, 10]\,\text{s}$; $x(0)=10.0$ | $[x]=1, [\dot{x}]=T^{-1}$ |
| **B2** | **Exponential Growth** | $\dot{x} = r x$ | $r = 0.3\,\text{s}^{-1}$ | $x(0) = 1.0$ | $t \in [0, 4]\,\text{s}$ | $t \in (4, 8]\,\text{s}$; $x(0)=2.5$ | $[x]=1, [\dot{x}]=T^{-1}$ |
| **B3** | **Simple Harmonic Oscillator** | $\dot{x} = v,\quad \dot{v} = -\omega^2 x$ | $\omega = 2.0\,\text{rad/s}$ ($\omega^2=4.0$) | $[x(0), v(0)] = [1.0, 0.0]$ | $t \in [0, 10]\,\text{s}$ | $t \in (10, 20]\,\text{s}$; $[2.0, 1.0]$ | $[x]=L, [v]=LT^{-1}, [\dot{v}]=LT^{-2}$ |
| **B4** | **Damped Harmonic Oscillator** | $\dot{x} = v,\quad \dot{v} = -2\zeta\omega_0 v - \omega_0^2 x$ | $\zeta = 0.15, \omega_0 = 2.0$ ($2\zeta\omega_0=0.6, \omega_0^2=4.0$) | $[x(0), v(0)] = [1.5, 0.0]$ | $t \in [0, 10]\,\text{s}$ | $t \in (10, 20]\,\text{s}$; $[3.0, -1.0]$ | $[x]=L, [v]=LT^{-1}, [\dot{v}]=LT^{-2}$ |
| **B5** | **Nonlinear Pendulum** | $\dot{\theta} = \omega,\quad \dot{\omega} = -\frac{g}{L}\sin(\theta)$ | $g/L = 9.81\,\text{s}^{-2}$ | $[\theta(0), \omega(0)] = [1.2, 0.0]$ | $t \in [0, 10]\,\text{s}$ | $t \in (10, 20]\,\text{s}$; $[2.2, 0.5]$ | $[\theta]=1, [\omega]=T^{-1}, [\dot{\omega}]=T^{-2}$ |
| **B6** | **Lotka–Volterra System** | $\dot{x} = \alpha x - \beta x y,\quad \dot{y} = \delta x y - \gamma y$ | $\alpha=1.5, \beta=1.0, \gamma=3.0, \delta=1.0$ | $[x(0), y(0)] = [1.0, 1.0]$ | $t \in [0, 15]\,\text{s}$ | $t \in (15, 30]\,\text{s}$; $[2.0, 0.5]$ | Populations $[x],[y]=1$; rates $T^{-1}$ |
