"""Phase 23 Track B (ODE) benchmark comparison runner."""

from pathlib import Path
import warnings
import numpy as np
import pandas as pd

from cosmos.generators import generate_ode_dataset
from cosmos.physics import simulate_damped_oscillator, simulate_harmonic_oscillator
from experiments.phase_23.adapters.base import run_comparison
from experiments.phase_23.adapters.cosmos_adapter import COSMOSAdapter
from experiments.phase_23.adapters.neural_ode_adapter import NeuralODEAdapter
from experiments.phase_23.adapters.pysindy_adapter import PySINDyAdapter
from experiments.phase_23.adapters.sparse_ode_adapter import SparsePolynomialODEAdapter

warnings.filterwarnings("ignore")

RAW_DIR = Path("experiments/phase_23/results/raw")
RAW_DIR.mkdir(parents=True, exist_ok=True)
SEEDS = [0, 1, 2, 3, 4]


def _build_ode_dataset(bid: str, cname: str, seed: int):
    rng = np.random.default_rng(seed)
    noise = 0.05 if "noise" in cname else 0.0
    t_ood_end = 20.0 if cname == "long_horizon" else 12.0

    if bid in ("O01", "O05"):
        b = generate_ode_dataset(bid, n_trajectories=3, n_points=200, noise_level=noise, seed=seed)
        df = b["df"][["trajectory_id", "time", "x"]].copy()
        ood_b = generate_ode_dataset(bid, n_trajectories=1, n_points=250, noise_level=0.0, seed=seed + 500)
        ood_df = ood_b["df"][["trajectory_id", "time", "x"]].copy()
        return {"benchmark_id": bid, "df": df, "ood_df": ood_df, "state_cols": ["x"], "parameters": {}}

    if bid == "O03":
        frames = []
        for tid, (x0, v0) in enumerate([(1.0, 0.0), (0.0, 2.0), (1.5, -1.0)]):
            t, st = simulate_harmonic_oscillator(x0=x0, v0=v0, omega=2.0, t_end=10.0, n_points=250)
            frames.append(pd.DataFrame({
                "trajectory_id": tid, "time": t,
                "x": st[:, 0] + rng.normal(0.0, noise * np.std(st[:, 0]), len(t)),
                "v": st[:, 1] + rng.normal(0.0, noise * np.std(st[:, 1]), len(t)),
            }))
        t_o, st_o = simulate_harmonic_oscillator(x0=1.2, v0=0.5, omega=2.0, t_end=t_ood_end, n_points=int(t_ood_end * 25))
        ood_df = pd.DataFrame({"trajectory_id": 99, "time": t_o, "x": st_o[:, 0], "v": st_o[:, 1]})
        return {"benchmark_id": bid, "df": pd.concat(frames, ignore_index=True), "ood_df": ood_df, "state_cols": ["x", "v"], "parameters": {"omega": 2.0}}

    # O04 damped oscillator
    frames = []
    for tid, (x0, v0) in enumerate([(1.0, 0.0), (0.0, 2.0), (1.5, -1.0)]):
        t, st = simulate_damped_oscillator(x0=x0, v0=v0, c=0.4, k=4.0, t_end=10.0, n_points=250)
        frames.append(pd.DataFrame({
            "trajectory_id": tid, "time": t,
            "x": st[:, 0] + rng.normal(0.0, noise * np.std(st[:, 0]), len(t)),
            "v": st[:, 1] + rng.normal(0.0, noise * np.std(st[:, 1]), len(t)),
        }))
    t_o, st_o = simulate_damped_oscillator(x0=1.2, v0=0.5, c=0.4, k=4.0, t_end=t_ood_end, n_points=int(t_ood_end * 25))
    ood_df = pd.DataFrame({"trajectory_id": 99, "time": t_o, "x": st_o[:, 0], "v": st_o[:, 1]})
    return {"benchmark_id": bid, "df": pd.concat(frames, ignore_index=True), "ood_df": ood_df, "state_cols": ["x", "v"], "parameters": {}}


def run_ode_suite():
    algs = [PySINDyAdapter(), SparsePolynomialODEAdapter(), NeuralODEAdapter(), COSMOSAdapter()]
    rows = []
    for bid in ("O01", "O03", "O04", "O05"):
        for cname in ("clean", "noise_5pct", "long_horizon"):
            for seed in SEEDS:
                ds = _build_ode_dataset(bid, cname, seed)
                cfg = {"track": "ode", "condition": cname, "seed": seed, "ode_threshold": 0.1}
                results = run_comparison(algs, ds, cfg)
                for res in results:
                    rows.append({
                        "algorithm": res.algorithm,
                        "benchmark": res.benchmark_id,
                        "condition": cname,
                        "seed": seed,
                        "status": res.status,
                        "equation": "; ".join(res.equations),
                        "rmse": res.prediction_rmse,
                        "ood_rmse": res.ood_rmse,
                        "structural_recovery": res.structural_recovery,
                        "complexity": res.complexity,
                        "runtime_seconds": res.runtime_seconds,
                        "peak_memory_mb": res.peak_memory_mb,
                    })
    df = pd.DataFrame(rows)
    df.to_csv(RAW_DIR / "ode_comparison_raw.csv", index=False)
    return df


if __name__ == "__main__":
    run_ode_suite()
    print("Phase 23 Track B complete.")
