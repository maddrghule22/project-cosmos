"""Oscillator and pendulum physical simulators (P01, P02, P05)."""

import numpy as np
from scipy.integrate import solve_ivp


def simulate_harmonic_oscillator(
    x0: float = 1.0, v0: float = 0.5, omega: float = 2.0, t_end: float = 20.0, n_points: int = 500
) -> tuple[np.ndarray, np.ndarray]:
    t_eval = np.linspace(0.0, t_end, n_points)
    sol = solve_ivp(
        lambda t, y: [y[1], -(omega**2) * y[0]],
        (0.0, t_end),
        [x0, v0],
        t_eval=t_eval,
        method="DOP853",
        rtol=1e-10,
        atol=1e-12,
    )
    return sol.t, sol.y.T


def simulate_damped_oscillator(
    x0: float = 1.0, v0: float = 0.0, c: float = 0.4, k: float = 4.0, t_end: float = 15.0, n_points: int = 400
) -> tuple[np.ndarray, np.ndarray]:
    t_eval = np.linspace(0.0, t_end, n_points)
    sol = solve_ivp(
        lambda t, y: [y[1], -c * y[1] - k * y[0]],
        (0.0, t_end),
        [x0, v0],
        t_eval=t_eval,
        method="DOP853",
        rtol=1e-10,
        atol=1e-12,
    )
    return sol.t, sol.y.T


def simulate_pendulum(
    theta0: float = 0.5, omega0: float = 0.0, g: float = 9.81, L: float = 1.0, t_end: float = 10.0, n_points: int = 400
) -> tuple[np.ndarray, np.ndarray]:
    t_eval = np.linspace(0.0, t_end, n_points)
    sol = solve_ivp(
        lambda t, y: [y[1], -(g / L) * np.sin(y[0])],
        (0.0, t_end),
        [theta0, omega0],
        t_eval=t_eval,
        method="DOP853",
        rtol=1e-10,
        atol=1e-12,
    )
    return sol.t, sol.y.T
