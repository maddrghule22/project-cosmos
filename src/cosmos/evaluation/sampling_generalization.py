"""Sampling-frequency generalization evaluation for ODE discovery."""

from typing import Dict, List
import numpy as np
import pandas as pd

from cosmos.discovery.ode.weak_form import WeakFormODEDiscovery
from .ode_generalization import evaluate_ode_trajectory_error, generate_harmonic_trajectory


def evaluate_sampling_generalization(
    sample_counts: List[int] | None = None,
    omega: float = 2.0,
    noise_level: float = 0.02,
    seed: int = 42,
) -> List[Dict[str, float]]:
    """Fit WeakFormODEDiscovery across observation frequencies and evaluate on dense grid."""
    if sample_counts is None:
        sample_counts = [50, 100, 200, 400]
    rng = np.random.default_rng(seed)

    t_dense, true_dense = generate_harmonic_trajectory(1.5, 0.0, omega=omega, t_end=10.0, n_points=400)
    results = []
    for n_pts in sample_counts:
        t, states = generate_harmonic_trajectory(1.0, 0.0, omega=omega, t_end=10.0, n_points=n_pts)
        sx, sv = np.std(states[:, 0]), np.std(states[:, 1])
        train_df = pd.DataFrame({
            "trajectory_id": 0,
            "time": t,
            "x": states[:, 0] + rng.normal(0.0, noise_level * sx, len(t)),
            "v": states[:, 1] + rng.normal(0.0, noise_level * sv, len(t)),
        })
        model = WeakFormODEDiscovery(degree=2, threshold=0.1, n_intervals=20, window_points=max(5, n_pts // 8))
        model.fit(train_df, ["x", "v"])
        pred_dense = model.simulate_trajectory(np.array([1.5, 0.0]), t_dense)
        err = evaluate_ode_trajectory_error(true_dense, pred_dense, omega=omega)
        results.append({
            "n_train_points": n_pts,
            "dt": round(10.0 / (n_pts - 1), 5),
            **err,
        })
    return results
