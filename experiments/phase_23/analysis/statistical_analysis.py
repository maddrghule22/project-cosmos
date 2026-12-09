"""Paired statistical tests for Phase 23 competitive comparisons."""

from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats

RAW_DIR = Path("experiments/phase_23/results/raw")
TBL_DIR = Path("experiments/phase_23/results/tables")
TBL_DIR.mkdir(parents=True, exist_ok=True)


def run_stats():
    alg = pd.read_csv(RAW_DIR / "algebraic_comparison_raw.csv")
    alg_ok = alg[alg["status"] == "ok"].copy()
    cosmos = alg_ok[alg_ok["algorithm"] == "COSMOS"].sort_values(["benchmark", "condition", "seed"])

    rows = []
    for comp in ("PySR", "PolyLasso", "RandomForest"):
        sub = alg_ok[alg_ok["algorithm"] == comp].sort_values(["benchmark", "condition", "seed"])
        for metric in ("rmse", "structural_recovery", "variable_f1", "complexity", "runtime_seconds"):
            a = cosmos[metric].to_numpy(dtype=float)
            b = sub[metric].to_numpy(dtype=float)
            diff = a - b
            mean_d = float(np.mean(diff))
            se = float(np.std(diff, ddof=1) / np.sqrt(len(diff))) if len(diff) > 1 else 0.0
            p_val = 1.0 if np.allclose(diff, 0.0) else float(stats.ttest_rel(a, b)[1])
            rows.append({
                "track": "algebraic",
                "comparator": comp,
                "metric": metric,
                "cosmos_minus_comp": round(mean_d, 4),
                "ci95_halfwidth": round(1.96 * se, 4),
                "p_value": round(p_val, 5),
                "n_pairs": len(diff),
            })

    df = pd.DataFrame(rows)
    df.to_csv(TBL_DIR / "statistical_tests.csv", index=False)
    return df


if __name__ == "__main__":
    run_stats()
