"""Aggregate Phase 22 raw CSVs into mean and std tables."""

from pathlib import Path
import pandas as pd

RAW_DIR = Path("experiments/phase_22/results/raw")
AGG_DIR = Path("experiments/phase_22/results/aggregated")
AGG_DIR.mkdir(parents=True, exist_ok=True)


def aggregate_all():
    alg = pd.read_csv(RAW_DIR / "algebraic_ablation_raw.csv")
    ode = pd.read_csv(RAW_DIR / "ode_ablation_raw.csv")

    alg_agg = (
        alg.groupby(["variant", "condition"], as_index=False)
        .agg(
            n=("seed", "count"),
            complexity_mean=("complexity", "mean"),
            complexity_std=("complexity", "std"),
            test_rmse_mean=("test_rmse", "mean"),
            test_rmse_std=("test_rmse", "std"),
            ood_rmse_median=("ood_rmse", "median"),
            recovery_rate=("numeric_equivalent", "mean"),
            exact_rate=("exact_symbolic", "mean"),
            var_f1_mean=("variable_f1", "mean"),
            stability_mean=("stability_score", "mean"),
            runtime_mean=("runtime_sec", "mean"),
        )
        .round(4)
    )
    alg_agg.to_csv(AGG_DIR / "algebraic_aggregated.csv", index=False)

    ode_agg = (
        ode.groupby(["variant", "condition"], as_index=False)
        .agg(
            n=("seed", "count"),
            complexity_mean=("complexity", "mean"),
            complexity_std=("complexity", "std"),
            val_rmse_mean=("validation_rmse", "mean"),
            val_rmse_std=("validation_rmse", "std"),
            ood_rmse_mean=("ood_rmse", "mean"),
            ood_rmse_std=("ood_rmse", "std"),
            phys_violation_rate=("physical_violation", "mean"),
            runtime_mean=("runtime_sec", "mean"),
        )
        .round(4)
    )
    ode_agg.to_csv(AGG_DIR / "ode_aggregated.csv", index=False)
    return alg_agg, ode_agg


if __name__ == "__main__":
    aggregate_all()
