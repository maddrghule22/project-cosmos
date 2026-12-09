# Disclosed Failure Cases

1. **Rational Extrapolation (`G04`, Phase 18):** `PySR` with 20 iterations failed (`0/5` recovery) on $1/(x^2+1)$.
2. **Single-Trajectory ODE Collinearity (`G09`, Phase 18):** Fitting on one noisy harmonic trajectory caused `~3.4e6`–`5.3e6` RMSE blow-up; multi-trajectory diversity (`G08`) resolved it.
3. **Parameter Shift (`G10`, Phase 18):** Fixed-coefficient ODEs at $\omega=2.0$ degraded to `1.70`–`2.41` RMSE at $\omega \in \{1.0, 3.0\}$.
4. **Clean Algebraic Underfitting (Phases 22–23):** `C0`'s Pareto-knee penalty and 60% train split reduced clean algebraic recovery (`0.7429` vs `0.9429` for standalone `PySR`).
5. **Noisy ODE Stability (`1/30` in Phase 22):** Logged as `FAILED_NO_STABLE_CANDIDATE`.
6. **Julia Thread Contention:** Running PySR in both main and daemon threads in one pytest process caused Julia GC contention; running Studio worker tests in a separate pytest invocation resolves it cleanly.
