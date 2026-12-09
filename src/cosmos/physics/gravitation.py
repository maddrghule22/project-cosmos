"""Central-force gravitational simulator (P06)."""

import numpy as np
from scipy.integrate import solve_ivp


def simulate_central_force_2d(
    pos0: tuple[float, float] = (1.0, 0.0),
    vel0: tuple[float, float] = (0.0, 1.2),
    mu: float = 1.0,
    t_end: float = 12.0,
    n_points: int = 500,
) -> tuple[np.ndarray, np.ndarray]:
    """Simulate 2D orbital motion d^2 r / dt^2 = -mu * r / |r|^3."""
    t_eval = np.linspace(0.0, t_end, n_points)

    def rhs(t, s):
        x, y, vx, vy = s
        r3 = (x * x + y * y) ** 1.5
        return [vx, vy, -mu * x / r3, -mu * y / r3]

    sol = solve_ivp(
        rhs,
        (0.0, t_end),
        [pos0[0], pos0[1], vel0[0], vel0[1]],
        t_eval=t_eval,
        method="DOP853",
        rtol=1e-10,
        atol=1e-12,
    )
    return sol.t, sol.y.T
