"""2D projectile motion simulator (P03)."""

import numpy as np
from scipy.integrate import solve_ivp


def simulate_projectile_2d(
    x0: float = 0.0,
    y0: float = 0.0,
    vx0: float = 10.0,
    vy0: float = 15.0,
    g: float = 9.81,
    t_end: float = 3.0,
    n_points: int = 300,
) -> tuple[np.ndarray, np.ndarray]:
    t_eval = np.linspace(0.0, t_end, n_points)
    sol = solve_ivp(
        lambda t, s: [s[2], s[3], 0.0, -g],
        (0.0, t_end),
        [x0, y0, vx0, vy0],
        t_eval=t_eval,
        method="DOP853",
        rtol=1e-10,
        atol=1e-12,
    )
    return sol.t, sol.y.T
