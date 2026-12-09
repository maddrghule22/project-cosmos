"""Phase 22 Track A (Algebraic) ablation runner across A02, A06, A07."""

from pathlib import Path
import time
import warnings
import numpy as np
import pandas as pd
import sympy as sp

from cosmos.algorithm import cosmos_discover
from cosmos.evaluation.structure import evaluate_structural_recovery
from experiments.phase_22.runners.run_ablation import (
    ABLATIONS,
    create_ablation_config,
    load_base_config,
    to_cosmos_config,
)

warnings.filterwarnings("ignore")

RAW_DIR = Path("experiments/phase_22/results/raw")
RAW_DIR.mkdir(parents=True, exist_ok=True)

BENCHMARKS = {
    "A02": {
        "vars": ["x"],
        "expr": "2*x**2 + 3*x + 1",
        "fn": lambda d: 2.0 * d["x"] ** 2 + 3.0 * d["x"] + 1.0,
        "train_range": (-3.0, 3.0),
        "ood_range": (4.0, 7.0),
        "unary": ["square"],
    },
    "A06": {
        "vars": ["x1", "x2"],
        "expr": "x1**2 + 2*x2",
        "fn": lambda d: d["x1"] ** 2 + 2.0 * d["x2"],
        "train_range": (-3.0, 3.0),
        "ood_range": (4.0, 7.0),
        "unary": ["square"],
    },
    "A07": {
        "vars": ["x"],
        "expr": "x**2 + 0.5*sin(x)",
        "fn": lambda d: d["x"] ** 2 + 0.5 * np.sin(d["x"]),
        "train_range": (-3.0, 3.0),
        "ood_range": (4.0, 7.0),
        "unary": ["square", "sin"],
    },
}

CONDITIONS = {
    "E0_clean": {"noise": 0.0, "missing": 0.0, "n_dummy": 0},
    "E2_moderate": {"noise": 0.10, "missing": 0.10, "n_dummy": 5},
}


def _make_dataset(bname: str, cname: str, seed: int):
    spec = BENCHMARKS[bname]
    cond = CONDITIONS[cname]
    rng = np.random.default_rng(seed)
    n = 250
    lo, hi = spec["train_range"]
    data = {v: rng.uniform(lo, hi, size=n) for v in spec["vars"]}
    y_clean = spec["fn"](data)
    sy = max(float(np.std(y_clean)), 1e-8)
    y = y_clean + rng.normal(0.0, cond["noise"] * sy, size=n)

    df = pd.DataFrame(data)
    for i in range(1, cond["n_dummy"] + 1):
        df[f"dummy_{i}"] = rng.normal(0.0, 1.0, size=n)
    df["y"] = y

    if cond["missing"] > 0.0:
        mask = rng.random(len(df)) < cond["missing"]
        df.loc[mask, "y"] = np.nan

    # Independent OOD split (always evaluated post-hoc even for A5)
    olo, ohi = spec["ood_range"]
    ood_data = {v: rng.uniform(olo, ohi, size=150) for v in spec["vars"]}
    ood_df = pd.DataFrame(ood_data)
    for i in range(1, cond["n_dummy"] + 1):
        ood_df[f"dummy_{i}"] = rng.normal(0.0, 1.0, size=150)
    ood_df["y"] = spec["fn"](ood_data)
    return {"df": df, "ood_df": ood_df}, spec


def _eval_ood_posthoc(expr_str: str, vars_used: list[str], ood_df: pd.DataFrame) -> float:
    syms = [sp.Symbol(v) for v in vars_used]
    expr = sp.sympify(expr_str, locals={v: s for v, s in zip(vars_used, syms)})
    fn = sp.lambdify(syms, expr, modules=["numpy"])
    args = [ood_df[v].to_numpy(dtype=float) for v in vars_used]
    with np.errstate(all="ignore"):
        pred = np.asarray(fn(*args), dtype=float)
    if pred.ndim == 0:
        pred = np.full(len(ood_df), float(pred), dtype=float)
    if not np.all(np.isfinite(pred)):
        return float("inf")
    return float(np.sqrt(np.mean((ood_df["y"].to_numpy(dtype=float) - pred) ** 2)))


def run_algebraic_ablations() -> pd.DataFrame:
    base_cfg = load_base_config()
    seeds = base_cfg["experiment"]["seeds"]
    rows = []

    for bname in ("A02", "A06", "A07"):
        for cname in ("E0_clean", "E2_moderate"):
            for seed in seeds:
                ds, spec = _make_dataset(bname, cname, seed)
                true_vars = set(spec["vars"])
                for variant in ABLATIONS:
                    v_cfg = create_ablation_config(base_cfg, variant)
                    t0 = time.perf_counter()
                    c_cfg = to_cosmos_config(
                        v_cfg,
                        seed=seed,
                        unary_operators=spec["unary"],
                        ground_truth=spec["expr"],
                        domain_variable=spec["vars"][0],
                        domain_range=spec["train_range"],
                    )
                    res = cosmos_discover(ds, track="algebraic", config=c_cfg)
                    runtime = time.perf_counter() - t0

                    cand = next(c for c in res.candidates if c.equation_id == res.selected_candidate_id)
                    ev = next(e for e in res.evaluations if e.equation_id == res.selected_candidate_id)

                    sel_vars = set(res.experiment_metadata["variable_report"]["selected"])
                    tp = len(true_vars & sel_vars)
                    fp = len(sel_vars - true_vars)
                    fn_cnt = len(true_vars - sel_vars)
                    var_f1 = (2 * tp) / max(1, 2 * tp + fp + fn_cnt)

                    ood_rmse = ev.ood_rmse
                    if ood_rmse is None:
                        ood_rmse = _eval_ood_posthoc(
                            cand.metadata["raw_expression"], cand.variables, ds["ood_df"]
                        )

                    rec = evaluate_structural_recovery(
                        cand.metadata["raw_expression"],
                        spec["expr"],
                        domain={v: spec["train_range"] for v in spec["vars"]},
                    )

                    rows.append({
                        "track": "algebraic",
                        "benchmark": bname,
                        "condition": cname,
                        "variant": variant,
                        "seed": seed,
                        "expression": cand.expression,
                        "complexity": cand.complexity,
                        "validation_rmse": ev.validation_rmse,
                        "test_rmse": ev.test_rmse,
                        "ood_rmse": ood_rmse,
                        "exact_symbolic": int(rec["exact_symbolic"]),
                        "numeric_equivalent": int(rec["numeric_equivalent"]),
                        "variable_f1": round(var_f1, 4),
                        "stability_score": ev.stability_score,
                        "physical_violation": int(ev.physical_status != "Pass"),
                        "runtime_sec": round(runtime, 3),
                    })

    df = pd.DataFrame(rows)
    df.to_csv(RAW_DIR / "algebraic_ablation_raw.csv", index=False)
    return df


if __name__ == "__main__":
    run_algebraic_ablations()
    print("Track A ablations complete.")
