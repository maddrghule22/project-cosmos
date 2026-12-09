"""Bootstrap / multi-seed ensemble ODE discovery for uncertainty & stability."""

from typing import Dict, List
import numpy as np
import pandas as pd

from cosmos.generators import generate_ode_dataset
from .weak_form import WeakFormODEDiscovery


def run_ensemble_ode(
    dataset_id: str,
    noise_level: float = 0.10,
    seeds: List[int] = [0, 1, 2, 3, 4],
    threshold: float = 0.05,
) -> Dict:
    """Run WeakFormODEDiscovery across multiple seeds and compute coefficient mean/std & term inclusion."""
    coef_stack = []
    feature_names = []
    for s in seeds:
        b = generate_ode_dataset(dataset_id, n_trajectories=5, n_points=200, noise_level=noise_level, seed=s)
        df = b["df"]
        spec = b["spec"]
        state_cols = list(spec.state_variables)
        tr_df = df[df["trajectory_id"] < 4]
        model = WeakFormODEDiscovery(degree=2, threshold=threshold).fit(tr_df, state_cols)
        coef_stack.append(model.coef_matrix_)
        feature_names = model.feature_names

    arr = np.stack(coef_stack, axis=0)  # (n_seeds, n_states, n_features)
    inclusion_prob = np.mean(np.abs(arr) > 1e-6, axis=0)
    mean_coef = np.mean(arr, axis=0)
    std_coef = np.std(arr, axis=0)
    return {
        "feature_names": feature_names,
        "inclusion_prob": inclusion_prob,
        "mean_coef": mean_coef,
        "std_coef": std_coef,
    }
