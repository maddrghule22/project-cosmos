"""Time-series trajectory analysis for ODE benchmarks."""

import json
from pathlib import Path
from typing import Dict, List
import numpy as np
import pandas as pd


def compute_ode_trajectory_statistics(data_root: str | Path = "data/synthetic/ode") -> pd.DataFrame:
    """Summarize trajectory counts, time intervals, dt, state ranges, and missingness."""
    root = Path(data_root)
    rows: List[Dict] = []
    for ds_dir in sorted(root.iterdir()):
        if not ds_dir.is_dir():
            continue
        df = pd.read_csv(ds_dir / "trajectories.csv")
        eq = json.loads((ds_dir / "equation.json").read_text(encoding="utf-8"))
        states = eq["state_variables"]
        t0 = df["time"].min()
        t1 = df["time"].max()
        first_traj = df[df["trajectory_id"] == 0]
        dt = float(np.median(np.diff(first_traj["time"].to_numpy())))
        dup_t = int(df.duplicated(subset=["trajectory_id", "time"]).sum())
        rows.append({
            "dataset_id": ds_dir.name,
            "n_trajectories": int(df["trajectory_id"].nunique()),
            "points_per_traj": int(len(first_traj)),
            "t_start": float(t0),
            "t_end": float(t1),
            "dt": round(dt, 5),
            "primary_state": states[0],
            "state_min": round(float(df[states[0]].min()), 4),
            "state_max": round(float(df[states[0]].max()), 4),
            "missing_count": int(df.isna().sum().sum()),
            "duplicate_timestamps": dup_t,
        })
    return pd.DataFrame(rows)
