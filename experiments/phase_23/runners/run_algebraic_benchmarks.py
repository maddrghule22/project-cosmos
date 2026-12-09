"""Phase 23 Track A (Algebraic) benchmark comparison runner."""

from pathlib import Path
import warnings
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

from experiments.phase_23.adapters.ai_feynman_adapter import AIFeynmanAdapter
from experiments.phase_23.adapters.base import run_comparison
from experiments.phase_23.adapters.cosmos_adapter import COSMOSAdapter
from experiments.phase_23.adapters.lasso_adapter import LassoPolyAdapter
from experiments.phase_23.adapters.pysr_adapter import PySRAdapter
from experiments.phase_23.adapters.random_forest_adapter import RandomForestAdapter

warnings.filterwarnings("ignore")

RAW_DIR = Path("experiments/phase_23/results/raw")
RAW_DIR.mkdir(parents=True, exist_ok=True)
SEEDS = [0, 1, 2, 3, 4]

ALG_SPECS = {
    "A01": {"vars": ["x"], "expr": "3*x + 5", "fn": lambda d: 3.0 * d["x"] + 5.0, "tr": (-3.0, 3.0), "ood": (4.0, 7.0), "unary": ["square"]},
    "A02": {"vars": ["x"], "expr": "2*x**2 + 3*x + 1", "fn": lambda d: 2.0 * d["x"] ** 2 + 3.0 * d["x"] + 1.0, "tr": (-3.0, 3.0), "ood": (4.0, 7.0), "unary": ["square"]},
    "A03": {"vars": ["x"], "expr": "sin(x)", "fn": lambda d: np.sin(d["x"]), "tr": (-np.pi, np.pi), "ood": (np.pi, 3.0 * np.pi), "unary": ["sin", "cos"]},
    "A04": {"vars": ["x"], "expr": "exp(-0.5*x)", "fn": lambda d: np.exp(-0.5 * d["x"]), "tr": (0.0, 3.0), "ood": (3.0, 7.0), "unary": ["exp"]},
    "A06": {"vars": ["x1", "x2"], "expr": "x1**2 + 2*x2", "fn": lambda d: d["x1"] ** 2 + 2.0 * d["x2"], "tr": (-3.0, 3.0), "ood": (4.0, 7.0), "unary": ["square"]},
    "A07": {"vars": ["x"], "expr": "x**2 + 0.5*sin(x)", "fn": lambda d: d["x"] ** 2 + 0.5 * np.sin(d["x"]), "tr": (-3.0, 3.0), "ood": (4.0, 7.0), "unary": ["square", "sin"]},
    "FEYNMAN_KE": {"vars": ["m", "v"], "expr": "0.5*m*v**2", "fn": lambda d: 0.5 * d["m"] * d["v"] ** 2, "tr": (0.5, 4.0), "ood": (4.5, 8.0), "unary": ["square"]},
}

CONDITIONS = {
    "clean": {"noise": 0.0, "missing": 0.0, "n_dummy": 0},
    "robust_n10_d5": {"noise": 0.10, "missing": 0.10, "n_dummy": 5},
}


def _build_dataset(bid: str, cname: str, seed: int):
    spec = ALG_SPECS[bid]
    cond = CONDITIONS[cname]
    rng = np.random.default_rng(seed)
    n = 250
    lo, hi = spec["tr"]
    data = {v: rng.uniform(lo, hi, size=n) for v in spec["vars"]}
    y_clean = spec["fn"](data)
    sy = max(float(np.std(y_clean)), 1e-8)
    y = y_clean + rng.normal(0.0, cond["noise"] * sy, size=n)

    df = pd.DataFrame(data)
    dummy_cols = []
    for i in range(1, cond["n_dummy"] + 1):
        dname = f"dummy_{i}"
        dummy_cols.append(dname)
        df[dname] = rng.normal(0.0, 1.0, size=n)
    df["y"] = y
    if cond["missing"] > 0.0:
        mask = rng.random(len(df)) < cond["missing"]
        df.loc[mask, "y"] = np.nan

    df_clean = df.dropna().copy()
    feat_names = spec["vars"] + dummy_cols
    X_all = df_clean[feat_names].to_numpy(dtype=float)
    y_all = df_clean["y"].to_numpy(dtype=float)
    X_tr, X_te, y_tr, y_te = train_test_split(X_all, y_all, test_size=0.25, random_state=seed)

    olo, ohi = spec["ood"]
    ood_data = {v: rng.uniform(olo, ohi, size=150) for v in spec["vars"]}
    df_ood = pd.DataFrame(ood_data)
    for dname in dummy_cols:
        df_ood[dname] = rng.normal(0.0, 1.0, size=150)
    df_ood["y"] = spec["fn"](ood_data)

    return {
        "benchmark_id": bid,
        "X_train": X_tr,
        "y_train": y_tr,
        "X_test": X_te,
        "y_test": y_te,
        "X_ood": df_ood[feat_names].to_numpy(dtype=float),
        "y_ood": df_ood["y"].to_numpy(dtype=float),
        "df_train_all": df_clean,
        "df_ood": df_ood,
        "feature_names": feat_names,
        "true_vars": spec["vars"],
        "ground_truth": spec["expr"],
        "domain": {v: spec["tr"] for v in spec["vars"]},
        "unary_operators": spec["unary"],
    }


def run_algebraic_suite():
    algs = [PySRAdapter(), LassoPolyAdapter(), RandomForestAdapter(), AIFeynmanAdapter(), COSMOSAdapter()]
    rows = []
    for bid in ALG_SPECS:
        for cname in CONDITIONS:
            for seed in SEEDS:
                ds = _build_dataset(bid, cname, seed)
                cfg = {"track": "algebraic", "condition": cname, "seed": seed, "niterations": 18, "populations": 4, "population_size": 24}
                results = run_comparison(algs, ds, cfg)
                for res in results:
                    rows.append({
                        "algorithm": res.algorithm,
                        "benchmark": res.benchmark_id,
                        "condition": cname,
                        "seed": seed,
                        "status": res.status,
                        "equation": res.equations[0] if res.equations else "",
                        "rmse": res.prediction_rmse,
                        "ood_rmse": res.ood_rmse,
                        "structural_recovery": res.structural_recovery,
                        "variable_f1": res.variable_f1,
                        "complexity": res.complexity,
                        "runtime_seconds": res.runtime_seconds,
                        "peak_memory_mb": res.peak_memory_mb,
                    })
    df = pd.DataFrame(rows)
    df.to_csv(RAW_DIR / "algebraic_comparison_raw.csv", index=False)
    return df


if __name__ == "__main__":
    run_algebraic_suite()
    print("Phase 23 Track A complete.")
