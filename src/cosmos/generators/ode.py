"""Engine B: Config-driven ODE trajectory generation for PROJECT COSMOS."""

from pathlib import Path
from typing import Any, Dict, List
import numpy as np
import pandas as pd
import yaml
from scipy.integrate import solve_ivp

from .base import validate_ode_config
from .metadata import build_generation_metadata, build_ode_equation_json
from .missingness import apply_missingness
from .noise import apply_noise
from .registry import get_ode_spec
from .splitting import split_ode_trajectories


def generate_ode_from_config(cfg: Dict[str, Any]) -> Dict[str, Any]:
    """Generate an ODE dataset from a validated configuration dictionary."""
    validate_ode_config(cfg)
    ds_id = cfg["dataset"]["id"]
    spec = get_ode_spec(ds_id)

    ics: List[List[float]] = cfg.get("initial_conditions", spec.default_initial_conditions)
    integ = cfg.get("integration", {})
    t0 = float(integ.get("start_time", spec.time_interval[0]))
    t1 = float(integ.get("end_time", spec.time_interval[1]))
    n_pts = int(integ.get("sample_count", 500))
    method = str(integ.get("method", "DOP853"))
    rtol = float(integ.get("rtol", 1e-9))
    atol = float(integ.get("atol", 1e-11))

    noise_cfg = cfg.get("noise", {"type": "gaussian", "level": 0.0})
    noise_type = str(noise_cfg.get("type", "gaussian"))
    noise_level = float(noise_cfg.get("level", 0.0))

    miss_cfg = cfg.get("missing", {"type": "random", "fraction": 0.0})
    miss_type = str(miss_cfg.get("type", "random"))
    miss_frac = float(miss_cfg.get("fraction", 0.0))

    base_seed = int(cfg.get("reproducibility", {}).get("seed", 42))
    seeds = {"sampling": base_seed, "noise": base_seed + 100, "missingness": base_seed + 200, "split": base_seed + 300}

    t_eval = np.linspace(t0, t1, n_pts)
    traj_rows = []
    gt_rows = []
    ic_rows = []

    for traj_id, y0 in enumerate(ics):
        sol = solve_ivp(
            lambda t, y: spec.rhs(t, y, spec.parameters),
            (t0, t1),
            y0,
            method=method,
            t_eval=t_eval,
            rtol=rtol,
            atol=atol,
        )
        if not sol.success:
            raise RuntimeError(f"ODE integration failed for {ds_id} traj {traj_id}: {sol.message}")

        t_df = pd.DataFrame({"trajectory_id": traj_id, "time": sol.t})
        g_df = pd.DataFrame({"trajectory_id": traj_id, "time": sol.t})

        for idx, var in enumerate(spec.state_variables):
            y_true = sol.y[idx]
            if not np.all(np.isfinite(y_true)):
                raise ValueError(f"Non-finite values in {ds_id} trajectory {traj_id}")
            g_df[f"{var}_true"] = y_true
            y_noisy = apply_noise(y_true, noise_type=noise_type, noise_level=noise_level, seed=seeds["noise"] + traj_id * 10 + idx)
            y_obs, obs_mask = apply_missingness(y_noisy, missing_type=miss_type, missing_fraction=miss_frac, seed=seeds["missingness"] + traj_id * 10 + idx)
            t_df[f"{var}_true"] = y_true
            t_df[f"{var}_observed"] = y_obs
            t_df[f"{var}_observed_mask"] = obs_mask

        traj_rows.append(t_df)
        gt_rows.append(g_df)

        ic_entry = {"trajectory_id": traj_id}
        for idx, var in enumerate(spec.state_variables):
            ic_entry[f"{var}0"] = float(y0[idx])
        ic_rows.append(ic_entry)

    trajectories_df = pd.concat(traj_rows, ignore_index=True)
    ground_truth_df = pd.concat(gt_rows, ignore_index=True)
    ic_df = pd.DataFrame(ic_rows)

    split_labels, split_counts = split_ode_trajectories(trajectories_df["trajectory_id"].to_numpy(), seed=seeds["split"])
    trajectories_df["split"] = split_labels

    eq_json = build_ode_equation_json(spec)
    meta_json = build_generation_metadata(
        dataset_id=ds_id,
        track="ode",
        seeds=seeds,
        noise_cfg={"type": noise_type, "level": noise_level},
        missing_cfg={"type": miss_type, "fraction": miss_frac},
        extra={"solver": {"method": method, "rtol": rtol, "atol": atol}, "n_trajectories": len(ics), "n_points": n_pts},
    )

    return {
        "spec": spec,
        "trajectories_df": trajectories_df,
        "ground_truth_df": ground_truth_df,
        "ic_df": ic_df,
        "equation_json": eq_json,
        "parameters_json": spec.parameters,
        "metadata_json": meta_json,
        "split_manifest": split_counts,
        "config": cfg,
    }


def load_and_generate_ode(yaml_path: str | Path) -> Dict[str, Any]:
    cfg = yaml.safe_load(Path(yaml_path).read_text(encoding="utf-8"))
    return generate_ode_from_config(cfg)
