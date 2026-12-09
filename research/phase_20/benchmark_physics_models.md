# Benchmark Physics Models (P01–P06)

All six benchmark systems are implemented in `src/cosmos/physics/` and specified in `src/cosmos/validation/physical_models.py`:

| ID | System | Governing Equation | Assumptions | Conserved / Dissipative Quantity |
|---|---|---|---|---|
| `P01_harmonic` | Ideal Harmonic Oscillator | $\ddot{x} = -\omega^2 x$ | No damping or forcing | Mechanical energy $E$ (conserved) |
| `P02_damped` | Passive Damped Oscillator | $\ddot{x} + c\dot{x} + kx = 0$ | $c \ge 0, k > 0$ | Mechanical energy $E$ (dissipated) |
| `P03_projectile` | Ideal 2D Projectile | $\ddot{x}=0, \ddot{y}=-g$ | No drag, uniform $g$ | Horizontal momentum $v_x$ (conserved) |
| `P04_rc_discharge` | RC Discharging Circuit | $\dot{V} = -V/(RC)$ | $R>0, C>0$, passive | Asymptotic decay to $V^*=0$ |
| `P05_pendulum` | Simple Pendulum | $\ddot{\theta} + (g/L)\sin\theta = 0$ | Rigid rod, no friction | Pendulum energy (conserved) |
| `P06_gravitation` | Central-Force Gravitation | $\mathbf{F} = -\frac{GMm}{r^2}\hat{\mathbf{r}}$ | Point masses, central force | Angular momentum $L_z$ (conserved) |
