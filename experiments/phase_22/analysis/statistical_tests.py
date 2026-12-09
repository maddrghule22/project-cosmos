"""Paired statistical comparisons and ablation deltas relative to C0."""

from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats

RAW_DIR = Path("experiments/phase_22/results/raw")
TBL_DIR = Path("experiments/phase_22/results/tables")
TBL_DIR.mkdir(parents=True, exist_ok=True)


def run_statistical_tests():
    alg = pd.read_csv(RAW_DIR / "algebraic_ablation_raw.csv")
    c0 = alg[alg["variant"] == "C0"].sort_values(["benchmark", "condition", "seed"])

    rows = []
    for var in sorted(v for v in alg["variant"].unique() if v != "C0"):
        sub = alg[alg["variant"] == var].sort_values(["benchmark", "condition", "seed"])
        for metric in ("complexity", "test_rmse", "variable_f1", "numeric_equivalent", "runtime_sec"):
            diff = sub[metric].to_numpy(dtype=float) - c0[metric].to_numpy(dtype=float)
            mean_d = float(np.mean(diff))
            std_d = float(np.std(diff, ddof=1)) if len(diff) > 1 else 0.0
            se = std_d / np.sqrt(len(diff)) if len(diff) > 0 else 0.0
            ci95 = 1.96 * se
            if np.allclose(diff, 0.0):
                p_val = 1.0
            else:
                _, p_val = stats.ttest_rel(sub[metric].to_numpy(dtype=float), c0[metric].to_numpy(dtype=float))
            rows.append({
                "variant": var,
                "metric": metric,
                "delta_vs_C0": round(mean_d, 4),
                "std_diff": round(std_d, 4),
                "ci95_halfwidth": round(float(ci95), 4),
                "p_value": round(float(p_val), 5),
                "n_pairs": len(diff),
            })
    df = pd.DataFrame(rows)
    df.to_csv(TBL_DIR / "statistical_comparisons.csv", index=False)
    return df


if __name__ == "__main__":
    run_statistical_tests()
