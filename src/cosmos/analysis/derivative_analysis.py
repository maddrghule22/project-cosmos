"""Numerical derivative sensitivity analysis under noise and sampling resolution."""

from typing import Dict, List
import numpy as np
import pandas as pd
from scipy.signal import savgol_filter

from cosmos.generators import generate_ode_dataset


def analyze_derivative_sensitivity(
    noise_levels: List[float] = [0.0, 0.01, 0.05, 0.10, 0.20],
    n_points_list: List[int] = [100, 200, 500],
    seed: int = 42,
) -> pd.DataFrame:
    """Compare numerical np.gradient & Savitzky-Golay derivatives against true dx/dt for O01."""
    rows: List[Dict] = []
    k = 0.5
    for n_pts in n_points_list:
        for nl in noise_levels:
            bundle = generate_ode_dataset("O01", n_trajectories=1, n_points=n_pts, noise_level=nl, seed=seed)
            df = bundle["df"]
            t = df["time"].to_numpy()
            x_clean = df["x_clean"].to_numpy()
            x_obs = df["x"].to_numpy()
            dx_true = -k * x_clean

            dx_fd = np.gradient(x_obs, t)
            rmse_fd = float(np.sqrt(np.mean((dx_fd - dx_true) ** 2)))

            dt = float(t[1] - t[0])
            win = min(15, n_pts // 5 * 2 + 1)
            if win < 5:
                win = 5
            dx_sg = savgol_filter(x_obs, window_length=win, polyorder=3, deriv=1, delta=dt)
            rmse_sg = float(np.sqrt(np.mean((dx_sg - dx_true) ** 2)))

            rows.append({
                "n_points": n_pts,
                "dt": round(dt, 4),
                "noise_pct": int(nl * 100),
                "fd_rmse": round(rmse_fd, 5),
                "savgol_rmse": round(rmse_sg, 5),
            })
    return pd.DataFrame(rows)
