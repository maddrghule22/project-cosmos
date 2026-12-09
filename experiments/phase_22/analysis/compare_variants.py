"""Variant comparison summary tables for Phase 22."""

from pathlib import Path
import pandas as pd

RAW_DIR = Path("experiments/phase_22/results/raw")
TBL_DIR = Path("experiments/phase_22/results/tables")
TBL_DIR.mkdir(parents=True, exist_ok=True)


def build_comparison_tables():
    alg = pd.read_csv(RAW_DIR / "algebraic_ablation_raw.csv")
    overall_alg = (
        alg.groupby("variant", as_index=False)
        .agg(
            complexity_mean=("complexity", "mean"),
            test_rmse_mean=("test_rmse", "mean"),
            ood_rmse_median=("ood_rmse", "median"),
            recovery_rate=("numeric_equivalent", "mean"),
            var_f1_mean=("variable_f1", "mean"),
            stability_mean=("stability_score", "mean"),
            runtime_mean=("runtime_sec", "mean"),
        )
        .round(4)
    )
    overall_alg.to_csv(TBL_DIR / "variant_comparison_algebraic.csv", index=False)

    ode = pd.read_csv(RAW_DIR / "ode_ablation_raw.csv")
    overall_ode = (
        ode.groupby("variant", as_index=False)
        .agg(
            complexity_mean=("complexity", "mean"),
            val_rmse_mean=("validation_rmse", "mean"),
            ood_rmse_mean=("ood_rmse", "mean"),
            phys_violation_rate=("physical_violation", "mean"),
            runtime_mean=("runtime_sec", "mean"),
        )
        .round(4)
    )
    overall_ode.to_csv(TBL_DIR / "variant_comparison_ode.csv", index=False)
    return overall_alg, overall_ode


if __name__ == "__main__":
    build_comparison_tables()
