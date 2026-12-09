"""RC discharging circuit simulator (P04)."""

import numpy as np
from scipy.integrate import solve_ivp


def simulate_rc_discharge(
    V0: float = 5.0, R: float = 100.0, C: float = 0.01, t_end: float = 5.0, n_points: int = 250
) -> tuple[np.ndarray, np.ndarray]:
    tau = R * C
    t_eval = np.linspace(0.0, t_end, n_points)
    sol = solve_ivp(
        lambda t, y: [-y[0] / tau],
        (0.0, t_end),
        [V0],
        t_eval=t_eval,
        method="DOP853",
        rtol=1e-10,
        atol=1e-12,
    )
    return sol.t, sol.y[0]
