"""Aggregate Phase 23 raw benchmark comparisons."""

from pathlib import Path
import numpy as np
import pandas as pd

RAW_DIR = Path("experiments/phase_23/results/raw")
AGG_DIR = Path("experiments/phase_23/results/aggregated")
AGG_DIR.mkdir(parents=True, exist_ok=True)


def aggregate_all():
    alg = pd.read_csv(RAW_DIR / "algebraic_comparison_raw.csv")
    alg_ok = alg[alg["status"] == "ok"].copy()
    alg_agg = (
        alg_ok.groupby(["algorithm", "condition"], as_index=False)
        .agg(
            n=("seed", "count"),
            rmse_mean=("rmse", "mean"),
            rmse_std=("rmse", "std"),
            ood_rmse_median=("ood_rmse", "median"),
            recovery_rate=("structural_recovery", "mean"),
            var_f1_mean=("variable_f1", "mean"),
            complexity_mean=("complexity", "mean"),
            runtime_mean=("runtime_seconds", "mean"),
            peak_mem_mean=("peak_memory_mb", "mean"),
        )
        .round(4)
    )
    alg_agg.to_csv(AGG_DIR / "algebraic_aggregated.csv", index=False)

    ode = pd.read_csv(RAW_DIR / "ode_comparison_raw.csv")
    ode_ok = ode[ode["status"] != "unsupported"].copy()
    ode_ok["rmse_finite"] = np.where(np.isfinite(ode_ok["rmse"]), ode_ok["rmse"], np.nan)
    ode_ok["ood_finite"] = np.where(np.isfinite(ode_ok["ood_rmse"]), ode_ok["ood_rmse"], np.nan)
    ode_agg = (
        ode_ok.groupby(["algorithm", "condition"], as_index=False)
        .agg(
            n=("seed", "count"),
            rmse_median=("rmse_finite", "median"),
            ood_rmse_median=("ood_finite", "median"),
            recovery_rate=("structural_recovery", "mean"),
            complexity_mean=("complexity", "mean"),
            runtime_mean=("runtime_seconds", "mean"),
            peak_mem_mean=("peak_memory_mb", "mean"),
        )
        .round(4)
    )
    ode_agg.to_csv(AGG_DIR / "ode_aggregated.csv", index=False)
    return alg_agg, ode_agg


if __name__ == "__main__":
    aggregate_all()
