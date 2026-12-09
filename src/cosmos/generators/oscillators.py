"""Synthetic ODE trajectory generator for PROJECT COSMOS."""

import json
from pathlib import Path
from typing import Any, Dict, List, Optional
import numpy as np
import pandas as pd
import yaml
from scipy.integrate import solve_ivp

from .benchmark_registry import get_ode_spec


def generate_ode_dataset(
    dataset_id: str,
    n_trajectories: Optional[int] = None,
    n_points: int = 200,
    noise_level: float = 0.0,
    missing_rate: float = 0.0,
    seed: int = 42,
    method: str = "RK45",
    rtol: float = 1e-9,
    atol: float = 1e-9,
) -> Dict[str, Any]:
    """Generate reproducible ODE trajectories via solve_ivp across multiple initial conditions."""
    if not (0.0 <= noise_level <= 1.0):
        raise ValueError("noise_level must be in [0.0, 1.0]")
    if not (0.0 <= missing_rate < 1.0):
        raise ValueError("missing_rate must be in [0.0, 1.0)")

    spec = get_ode_spec(dataset_id)
    rng = np.random.default_rng(seed)

    ics: List[List[float]] = spec.default_initial_conditions
    if n_trajectories is not None:
        ics = ics[:n_trajectories]

    t_start, t_end = spec.time_interval
    t_eval = np.linspace(t_start, t_end, n_points)

    frames = []
    ic_rows = []
    for traj_id, y0 in enumerate(ics):
        sol = solve_ivp(
            lambda t, y: spec.rhs(t, y, spec.parameters),
            (t_start, t_end),
            y0,
            method=method,
            t_eval=t_eval,
            rtol=rtol,
            atol=atol,
        )
        if not sol.success:
            raise RuntimeError(f"solve_ivp failed for {dataset_id} traj {traj_id}: {sol.message}")

        traj_df = pd.DataFrame({"trajectory_id": traj_id, "time": sol.t})
        for idx, var in enumerate(spec.state_variables):
            clean_vals = sol.y[idx]
            if not np.all(np.isfinite(clean_vals)):
                raise ValueError(f"Non-finite trajectory values for {dataset_id}")
            obs_vals = clean_vals.copy()
            if noise_level > 0.0:
                s_var = float(np.std(clean_vals))
                obs_vals = clean_vals + rng.normal(0.0, noise_level * s_var, size=len(clean_vals))
            traj_df[var] = obs_vals
            traj_df[f"{var}_clean"] = clean_vals

        if missing_rate > 0.0:
            keep_mask = rng.random(len(traj_df)) >= missing_rate
            keep_mask[0] = True  # preserve initial timestamp
            traj_df = traj_df.loc[keep_mask].reset_index(drop=True)

        frames.append(traj_df)
        ic_row = {"trajectory_id": traj_id}
        for idx, var in enumerate(spec.state_variables):
            ic_row[f"{var}0"] = y0[idx]
        ic_rows.append(ic_row)

    df_all = pd.concat(frames, ignore_index=True)
    ic_df = pd.DataFrame(ic_rows)

    return {
        "spec": spec,
        "df": df_all,
        "ic_df": ic_df,
        "config": {
            "dataset_id": dataset_id,
            "n_trajectories": len(ics),
            "n_points": n_points,
            "noise_level": noise_level,
            "missing_rate": missing_rate,
            "seed": seed,
            "solver": {"method": method, "rtol": rtol, "atol": atol},
            "time_interval": list(spec.time_interval),
        },
    }


def save_ode_dataset(bundle: Dict[str, Any], output_dir: Path | str) -> Path:
    """Save ODE trajectories, equation, parameters, initial conditions, and config."""
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    spec = bundle["spec"]
    cfg = bundle["config"]

    bundle["df"].to_csv(out / "trajectories.csv", index=False)
    bundle["ic_df"].to_csv(out / "initial_conditions.csv", index=False)

    equation_payload = {
        "dataset_id": spec.dataset_id,
        "name": spec.name,
        "original_equation": spec.equation_str,
        "first_order_form": spec.first_order_form,
        "state_variables": list(spec.state_variables),
        "units": spec.units,
    }
    (out / "equation.json").write_text(json.dumps(equation_payload, indent=2), encoding="utf-8")
    (out / "parameters.json").write_text(json.dumps(spec.parameters, indent=2), encoding="utf-8")
    (out / "generation_config.yaml").write_text(yaml.safe_dump(cfg, sort_keys=False), encoding="utf-8")
    return out
