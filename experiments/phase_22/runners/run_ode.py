"""Phase 22 Track B (ODE) ablation runner across O01, O03, O04."""

from pathlib import Path
import time
import warnings
import numpy as np
import pandas as pd

from cosmos.algorithm import cosmos_discover
from cosmos.generators import generate_ode_dataset
from cosmos.physics import simulate_damped_oscillator, simulate_harmonic_oscillator
from experiments.phase_22.runners.run_ablation import (
    create_ablation_config,
    load_base_config,
    to_cosmos_config,
)

warnings.filterwarnings("ignore")

RAW_DIR = Path("experiments/phase_22/results/raw")
RAW_DIR.mkdir(parents=True, exist_ok=True)

ODE_VARIANTS = ["C0", "A2", "A3", "A4", "A5"]


def _make_ode_dataset(bname: str, noise: float, seed: int):
    rng = np.random.default_rng(seed)
    if bname == "O01":
        bundle = generate_ode_dataset("O01", n_trajectories=3, n_points=200, noise_level=noise, seed=seed)
        df = bundle["df"][["trajectory_id", "time", "x"]].copy()
        ood_b = generate_ode_dataset("O01", n_trajectories=1, n_points=200, noise_level=0.0, seed=seed + 500)
        ood_df = ood_b["df"][["trajectory_id", "time", "x"]].copy()
        return {"df": df, "ood_df": ood_df}, {}
    if bname == "O03":
        frames = []
        for tid, (x0, v0) in enumerate([(1.0, 0.0), (0.0, 2.0), (1.5, -1.0)]):
            t, st = simulate_harmonic_oscillator(x0=x0, v0=v0, omega=2.0, t_end=10.0, n_points=250)
            frames.append(pd.DataFrame({
                "trajectory_id": tid, "time": t,
                "x": st[:, 0] + rng.normal(0.0, noise * np.std(st[:, 0]), len(t)),
                "v": st[:, 1] + rng.normal(0.0, noise * np.std(st[:, 1]), len(t)),
            }))
        t_o, st_o = simulate_harmonic_oscillator(x0=1.2, v0=0.5, omega=2.0, t_end=12.0, n_points=250)
        ood_df = pd.DataFrame({"trajectory_id": 99, "time": t_o, "x": st_o[:, 0], "v": st_o[:, 1]})
        return {"df": pd.concat(frames, ignore_index=True), "ood_df": ood_df}, {"omega": 2.0}
    # O04 damped oscillator
    frames = []
    for tid, (x0, v0) in enumerate([(1.0, 0.0), (0.0, 2.0), (1.5, -1.0)]):
        t, st = simulate_damped_oscillator(x0=x0, v0=v0, c=0.4, k=4.0, t_end=10.0, n_points=250)
        frames.append(pd.DataFrame({
            "trajectory_id": tid, "time": t,
            "x": st[:, 0] + rng.normal(0.0, noise * np.std(st[:, 0]), len(t)),
            "v": st[:, 1] + rng.normal(0.0, noise * np.std(st[:, 1]), len(t)),
        }))
    t_o, st_o = simulate_damped_oscillator(x0=1.2, v0=0.5, c=0.4, k=4.0, t_end=12.0, n_points=250)
    ood_df = pd.DataFrame({"trajectory_id": 99, "time": t_o, "x": st_o[:, 0], "v": st_o[:, 1]})
    return {"df": pd.concat(frames, ignore_index=True), "ood_df": ood_df}, {}


def run_ode_ablations() -> pd.DataFrame:
    base_cfg = load_base_config()
    seeds = base_cfg["experiment"]["seeds"]
    rows = []

    for bname in ("O01", "O03", "O04"):
        for cname, noise in [("E0_clean", 0.0), ("E1_mild", 0.05)]:
            for seed in seeds:
                ds, params = _make_ode_dataset(bname, noise, seed)
                for variant in ODE_VARIANTS:
                    v_cfg = create_ablation_config(base_cfg, variant)
                    t0 = time.perf_counter()
                    c_cfg = to_cosmos_config(
                        v_cfg, seed=seed, ode_degree=2, ode_threshold=0.1, parameters=params
                    )
                    res = cosmos_discover(ds, track="ode", config=c_cfg)
                    runtime = time.perf_counter() - t0
                    if res.selected_candidate_id is None:
                        rows.append({
                            "track": "ode",
                            "benchmark": bname,
                            "condition": cname,
                            "variant": variant,
                            "seed": seed,
                            "expression": "FAILED_NO_STABLE_CANDIDATE",
                            "complexity": 0,
                            "validation_rmse": float("inf"),
                            "test_rmse": float("inf"),
                            "ood_rmse": float("inf"),
                            "physical_violation": 1,
                            "runtime_sec": round(runtime, 3),
                        })
                        continue
                    cand = next(c for c in res.candidates if c.equation_id == res.selected_candidate_id)
                    ev = next(e for e in res.evaluations if e.equation_id == res.selected_candidate_id)
                    rows.append({
                        "track": "ode",
                        "benchmark": bname,
                        "condition": cname,
                        "variant": variant,
                        "seed": seed,
                        "expression": cand.expression,
                        "complexity": cand.complexity,
                        "validation_rmse": ev.validation_rmse,
                        "test_rmse": ev.test_rmse,
                        "ood_rmse": ev.ood_rmse if ev.ood_rmse is not None else ev.validation_rmse,
                        "physical_violation": int(ev.physical_status != "Pass"),
                        "runtime_sec": round(runtime, 3),
                    })
    df = pd.DataFrame(rows)
    df.to_csv(RAW_DIR / "ode_ablation_raw.csv", index=False)
    return df


if __name__ == "__main__":
    run_ode_ablations()
    print("Track B ablations complete.")
