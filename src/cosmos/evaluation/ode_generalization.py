"""ODE initial-condition, long-horizon, and energy-conservation generalization."""

from typing import Dict, List
import numpy as np
from scipy.integrate import solve_ivp


def exponential_decay(t: float, state: List[float], k: float) -> List[float]:
    return [-k * state[0]]


def generate_decay_trajectory(
    x0: float,
    k: float = 0.5,
    t_end: float = 10.0,
    n_points: int = 300,
) -> tuple[np.ndarray, np.ndarray]:
    """Generate reference exponential decay trajectory via DOP853."""
    times = np.linspace(0.0, t_end, n_points)
    sol = solve_ivp(
        exponential_decay,
        (0.0, t_end),
        [x0],
        args=(k,),
        t_eval=times,
        method="DOP853",
        rtol=1e-10,
        atol=1e-12,
    )
    if not sol.success:
        raise RuntimeError(sol.message)
    return sol.t, sol.y[0]


def harmonic_oscillator(t: float, state: List[float], omega: float) -> List[float]:
    x, v = state
    return [v, -(omega**2) * x]


def generate_harmonic_trajectory(
    x0: float,
    v0: float,
    omega: float = 2.0,
    t_end: float = 20.0,
    n_points: int = 400,
) -> tuple[np.ndarray, np.ndarray]:
    """Generate reference harmonic oscillator trajectory [x(t), v(t)]."""
    times = np.linspace(0.0, t_end, n_points)
    sol = solve_ivp(
        harmonic_oscillator,
        (0.0, t_end),
        [x0, v0],
        args=(omega,),
        t_eval=times,
        method="DOP853",
        rtol=1e-10,
        atol=1e-12,
    )
    if not sol.success:
        raise RuntimeError(sol.message)
    return sol.t, sol.y.T


def compute_harmonic_energy(states: np.ndarray, omega: float = 2.0) -> np.ndarray:
    """Compute mechanical energy E = 0.5*v^2 + 0.5*omega^2*x^2."""
    x = states[:, 0]
    v = states[:, 1]
    return 0.5 * (v**2) + 0.5 * (omega**2) * (x**2)


def evaluate_ode_trajectory_error(
    true_states: np.ndarray,
    pred_states: np.ndarray,
    omega: float | None = None,
) -> Dict[str, float]:
    """Compute trajectory RMSE and optional harmonic energy drift."""
    if not (np.all(np.isfinite(true_states)) and np.all(np.isfinite(pred_states))):
        return {"trajectory_rmse": float("inf"), "max_energy_drift": float("inf")}
    rmse = float(np.sqrt(np.mean((true_states - pred_states) ** 2)))
    drift = 0.0
    if omega is not None and true_states.ndim == 2 and true_states.shape[1] == 2:
        e_true = compute_harmonic_energy(true_states, omega=omega)
        e_pred = compute_harmonic_energy(pred_states, omega=omega)
        drift = float(np.max(np.abs(e_pred - e_true[0])))
    return {"trajectory_rmse": rmse, "max_energy_drift": drift}
