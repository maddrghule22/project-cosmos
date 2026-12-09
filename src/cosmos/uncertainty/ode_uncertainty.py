"""ODE parameter uncertainty propagation and trajectory ensemble variance."""

from typing import Dict, Sequence
import numpy as np
from scipy.integrate import solve_ivp


def propagate_ode_parameter_uncertainty(
    k_samples: Sequence[float],
    x0: float = 10.0,
    t_end: float = 10.0,
    n_points: int = 200,
) -> Dict[str, np.ndarray]:
    """Propagate parameter uncertainty k in dx/dt = -k*x over [0, t_end]."""
    t_eval = np.linspace(0.0, t_end, n_points)
    trajs = []
    for k in k_samples:
        sol = solve_ivp(
            lambda t, y, kv=k: [-kv * y[0]],
            (0.0, t_end),
            [x0],
            t_eval=t_eval,
            method="DOP853",
        )
        trajs.append(sol.y[0])
    mat = np.vstack(trajs)
    return {
        "time": t_eval,
        "trajectories": mat,
        "mean": mat.mean(axis=0),
        "std": mat.std(axis=0, ddof=1) if mat.shape[0] > 1 else np.zeros_like(t_eval),
        "lower_95": np.percentile(mat, 2.5, axis=0),
        "upper_95": np.percentile(mat, 97.5, axis=0),
    }


def evaluate_ode_ensemble_uncertainty(trajectories: np.ndarray) -> Dict[str, np.ndarray]:
    """Compute pointwise mean and variance U_x(t) across multiple ODE model trajectories."""
    mat = np.asarray(trajectories, dtype=float)
    return {
        "mean_trajectory": mat.mean(axis=0),
        "trajectory_variance": mat.var(axis=0, ddof=1),
        "trajectory_std": mat.std(axis=0, ddof=1),
    }
