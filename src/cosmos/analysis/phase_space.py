"""Phase-space and energy conservation analysis for ODE benchmarks."""

from pathlib import Path
from typing import Dict
import numpy as np
import pandas as pd


def analyze_harmonic_energy_conservation(
    traj_path: str | Path = "data/synthetic/ode/O03/trajectories.csv",
    omega: float = 2.0,
) -> Dict[str, float]:
    """Check total mechanical energy E = 0.5*v^2 + 0.5*w^2*x^2 across O03 trajectories."""
    df = pd.read_csv(traj_path)
    rel_drifts = []
    for _, grp in df.groupby("trajectory_id"):
        x = grp["x_clean"].to_numpy()
        v = grp["v_clean"].to_numpy()
        energy = 0.5 * (v ** 2) + 0.5 * (omega ** 2) * (x ** 2)
        e0 = energy[0]
        rel_drift = float(np.max(np.abs(energy - e0)) / e0)
        rel_drifts.append(rel_drift)
    return {
        "max_relative_energy_drift": float(np.max(rel_drifts)),
        "mean_relative_energy_drift": float(np.mean(rel_drifts)),
    }


def analyze_damped_equilibrium(
    traj_path: str | Path = "data/synthetic/ode/O04/trajectories.csv",
) -> Dict[str, float]:
    """Verify damped oscillator trajectories decay toward equilibrium (0, 0)."""
    df = pd.read_csv(traj_path)
    init_radii = []
    final_radii = []
    for _, grp in df.groupby("trajectory_id"):
        x = grp["x_clean"].to_numpy()
        v = grp["v_clean"].to_numpy()
        init_radii.append(float(np.hypot(x[0], v[0])))
        final_radii.append(float(np.hypot(x[-1], v[-1])))
    return {
        "mean_initial_radius": round(float(np.mean(init_radii)), 4),
        "mean_final_radius": round(float(np.mean(final_radii)), 4),
        "contraction_ratio": round(float(np.mean(final_radii) / np.mean(init_radii)), 4),
    }
