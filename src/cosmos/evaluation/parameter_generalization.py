"""Parameter generalization evaluation for ODEs under unseen parameter values."""

from typing import Dict, List
import numpy as np
import pandas as pd

from cosmos.discovery.ode.weak_form import WeakFormODEDiscovery
from .ode_generalization import evaluate_ode_trajectory_error, generate_harmonic_trajectory


def evaluate_parameter_generalization(
    train_omega: float = 2.0,
    test_omegas: List[float] | None = None,
    noise_level: float = 0.02,
    seed: int = 42,
) -> List[Dict[str, float]]:
    """Compare discovered ODE fitted at train_omega against trajectories at test_omegas."""
    if test_omegas is None:
        test_omegas = [1.0, 2.0, 3.0]
    rng = np.random.default_rng(seed)

    rows = []
    for traj_id, (x0, v0) in enumerate([(1.0, 0.0), (0.0, 2.0), (1.5, -1.0)]):
        t, states = generate_harmonic_trajectory(x0, v0, omega=train_omega, t_end=10.0, n_points=250)
        sx, sv = np.std(states[:, 0]), np.std(states[:, 1])
        rows.append(pd.DataFrame({
            "trajectory_id": traj_id,
            "time": t,
            "x": states[:, 0] + rng.normal(0.0, noise_level * sx, len(t)),
            "v": states[:, 1] + rng.normal(0.0, noise_level * sv, len(t)),
        }))
    train_df = pd.concat(rows, ignore_index=True)
    model = WeakFormODEDiscovery(degree=2, threshold=0.1, n_intervals=25, window_points=30)
    model.fit(train_df, ["x", "v"])

    results = []
    for om in test_omegas:
        t_eval, true_states = generate_harmonic_trajectory(1.2, 0.5, omega=om, t_end=10.0, n_points=250)
        pred_states = model.simulate_trajectory(np.array([1.2, 0.5]), t_eval)
        err = evaluate_ode_trajectory_error(true_states, pred_states, omega=om)
        results.append({
            "train_omega": train_omega,
            "test_omega": om,
            "parameter_shift": abs(om - train_omega),
            **err,
        })
    return results
