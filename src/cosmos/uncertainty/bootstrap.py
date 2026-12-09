"""Bootstrap coefficient and trajectory-level ODE resampling."""

from typing import Dict, List
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression

from cosmos.discovery.ode.weak_form import WeakFormODEDiscovery


def bootstrap_linear_coefficient(
    X: np.ndarray,
    y: np.ndarray,
    n_bootstrap: int = 500,
    seed: int = 42,
) -> Dict[str, np.ndarray]:
    """Estimate linear regression coefficient uncertainty via i.i.d. bootstrap."""
    rng = np.random.default_rng(seed)
    X_arr = np.asarray(X, dtype=float)
    y_arr = np.asarray(y, dtype=float)
    if X_arr.ndim == 1:
        X_arr = X_arr.reshape(-1, 1)
    estimates = []
    n = len(y_arr)
    for _ in range(n_bootstrap):
        indices = rng.integers(0, n, size=n)
        model = LinearRegression()
        model.fit(X_arr[indices], y_arr[indices])
        estimates.append(model.coef_.copy())
    est = np.asarray(estimates)
    return {
        "mean": est.mean(axis=0),
        "std": est.std(axis=0, ddof=1),
        "lower_95": np.percentile(est, 2.5, axis=0),
        "upper_95": np.percentile(est, 97.5, axis=0),
        "samples": est,
    }


def trajectory_bootstrap_ode(
    df: pd.DataFrame,
    state_cols: List[str],
    degree: int = 2,
    threshold: float = 0.05,
    n_bootstrap: int = 40,
    seed: int = 42,
) -> Dict[str, np.ndarray]:
    """Resample complete ODE trajectories (preserving temporal dependence) for WeakFormODEDiscovery."""
    rng = np.random.default_rng(seed)
    traj_ids = sorted(df["trajectory_id"].unique())
    n_traj = len(traj_ids)
    coefs = []
    for _ in range(n_bootstrap):
        sampled = rng.choice(traj_ids, size=n_traj, replace=True)
        frames = []
        for new_id, orig_id in enumerate(sampled):
            sub = df[df["trajectory_id"] == orig_id].copy()
            sub["trajectory_id"] = new_id
            frames.append(sub)
        boot_df = pd.concat(frames, ignore_index=True)
        m = WeakFormODEDiscovery(degree=degree, threshold=threshold, n_intervals=20, window_points=25)
        m.fit(boot_df, state_cols)
        coefs.append(m.coef_matrix_.copy())
    arr = np.asarray(coefs)
    return {
        "mean": arr.mean(axis=0),
        "std": arr.std(axis=0, ddof=1),
        "lower_95": np.percentile(arr, 2.5, axis=0),
        "upper_95": np.percentile(arr, 97.5, axis=0),
        "samples": arr,
    }
