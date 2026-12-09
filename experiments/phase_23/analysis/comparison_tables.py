"""Overall comparison tables for Track A and Track B."""

from pathlib import Path
import numpy as np
import pandas as pd

RAW_DIR = Path("experiments/phase_23/results/raw")
TBL_DIR = Path("experiments/phase_23/results/tables")
TBL_DIR.mkdir(parents=True, exist_ok=True)


def build_tables():
    alg = pd.read_csv(RAW_DIR / "algebraic_comparison_raw.csv")
    alg_ok = alg[alg["status"] == "ok"]
    t_alg = (
        alg_ok.groupby("algorithm", as_index=False)
        .agg(
            n=("seed", "count"),
            rmse_mean=("rmse", "mean"),
            ood_rmse_median=("ood_rmse", "median"),
            recovery_rate=("structural_recovery", "mean"),
            var_f1_mean=("variable_f1", "mean"),
            complexity_mean=("complexity", "mean"),
            runtime_mean=("runtime_seconds", "mean"),
            peak_mem_mean=("peak_memory_mb", "mean"),
        )
        .round(4)
    )
    t_alg.to_csv(TBL_DIR / "track_a_overall.csv", index=False)

    ode = pd.read_csv(RAW_DIR / "ode_comparison_raw.csv")
    ode_ok = ode[ode["status"] != "unsupported"].copy()
    ode_ok["rmse_f"] = np.where(np.isfinite(ode_ok["rmse"]), ode_ok["rmse"], np.nan)
    ode_ok["ood_f"] = np.where(np.isfinite(ode_ok["ood_rmse"]), ode_ok["ood_rmse"], np.nan)
    t_ode = (
        ode_ok.groupby("algorithm", as_index=False)
        .agg(
            n=("seed", "count"),
            rmse_median=("rmse_f", "median"),
            ood_rmse_median=("ood_f", "median"),
            recovery_rate=("structural_recovery", "mean"),
            complexity_mean=("complexity", "mean"),
            runtime_mean=("runtime_seconds", "mean"),
            peak_mem_mean=("peak_memory_mb", "mean"),
        )
        .round(4)
    )
    t_ode.to_csv(TBL_DIR / "track_b_overall.csv", index=False)
    return t_alg, t_ode


if __name__ == "__main__":
    build_tables()
