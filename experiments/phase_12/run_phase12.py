"""Single-session Phase 12 runner: 6 benchmarks, search-space ablation, 5-seed noise sweep & plots."""

import os
import time
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import yaml
from sklearn.model_selection import train_test_split

from cosmos.generators import generate_algebraic_dataset, get_algebraic_spec
from cosmos.discovery.algebraic.pysr_engine import COSMOSPySREngine
from cosmos.discovery.algebraic.candidate_evaluator import evaluate_candidates, select_validation_candidate
from cosmos.discovery.algebraic.pareto import extract_pareto_front
from cosmos.equations.normalization import normalize_equation
from cosmos.evaluation.structure import evaluate_structural_recovery
from cosmos.evaluation.stability import compute_expression_stability

ROOT = Path(r"c:\Users\darsh\OneDrive\Desktop\project cosmos")
os.chdir(ROOT)


def run_single_pysr(
    X_train, y_train, X_val, y_val, X_test, y_test,
    var_names, ground_truth, domain,
    bin_ops=None, un_ops=None, niterations=25, populations=6, population_size=30, seed=42, out_dir="results/phase_12/checkpoints/tmp"
):
    t0 = time.perf_counter()
    engine = COSMOSPySREngine(
        niterations=niterations,
        populations=populations,
        population_size=population_size,
        procs=0,
        binary_operators=bin_ops,
        unary_operators=un_ops,
        random_state=seed,
        output_directory=out_dir,
    )
    engine.fit(X_train, y_train, variable_names=var_names)
    elapsed = time.perf_counter() - t0

    cand_df = evaluate_candidates(engine.model, X_train, y_train, X_val, y_val, X_test, y_test)
    chosen = select_validation_candidate(cand_df, tolerance=1.05)
    if chosen is None:
        return None, cand_df, elapsed
    try:
        norm_str = str(normalize_equation(chosen["equation"]))
    except Exception:
        norm_str = str(chosen["equation"])
    struct = evaluate_structural_recovery(norm_str, ground_truth, domain=domain)
    info = {
        "selected_equation": str(chosen["equation"]),
        "normalized_equation": norm_str,
        "complexity": int(chosen["complexity"]),
        "val_rmse": float(chosen["validation_rmse"]),
        "test_rmse": float(chosen["test_rmse"]),
        "n_candidates": len(cand_df),
        "runtime_s": round(elapsed, 3),
        **struct,
    }
    return info, cand_df, elapsed


def main():
    # 1. Six clean algebraic benchmarks: A01, A02, A03, A04, A05, A07
    clean_rows = []
    for aid in ["A01", "A02", "A03", "A04", "A05", "A07"]:
        spec = get_algebraic_spec(aid)
        df = pd.read_csv(f"data/synthetic/algebraic/{aid}/observations.csv")
        vnames = list(spec.variables)
        X = df[vnames].to_numpy()
        y = df["y"].to_numpy()
        X_tr, X_tmp, y_tr, y_tmp = train_test_split(X, y, test_size=0.4, random_state=42)
        X_va, X_te, y_va, y_te = train_test_split(X_tmp, y_tmp, test_size=0.5, random_state=42)

        info, cand_df, _ = run_single_pysr(
            X_tr, y_tr, X_va, y_va, X_te, y_te,
            vnames, spec.sympy_str, spec.train_domain,
            niterations=25, populations=6, population_size=30, seed=42,
            out_dir=f"results/phase_12/checkpoints/{aid}",
        )
        cand_df.to_csv(f"results/phase_12/equations/{aid}_equations.csv", index=False)
        pf = extract_pareto_front(cand_df)
        pf.to_csv(f"results/phase_12/pareto_fronts/{aid}_pareto.csv", index=False)
        clean_rows.append({"dataset_id": aid, "ground_truth": spec.sympy_str, **(info or {})})
        print(f"[Clean {aid}] -> {info['normalized_equation']} | test_rmse={info['test_rmse']:.5f} | equiv={info['numeric_equivalent']}")

    pd.DataFrame(clean_rows).to_csv("results/phase_12/metrics/clean_benchmarks.csv", index=False)

    # 2. Search-space ablation (S01..S06) on A02 and A03
    spaces = yaml.safe_load(Path("configs/algorithms/search_spaces/ablation_spaces.yaml").read_text())["search_spaces"]
    abl_rows = []
    for aid in ["A02", "A03"]:
        spec = get_algebraic_spec(aid)
        df = pd.read_csv(f"data/synthetic/algebraic/{aid}/observations.csv")
        X = df[list(spec.variables)].to_numpy()
        y = df["y"].to_numpy()
        X_tr, X_tmp, y_tr, y_tmp = train_test_split(X, y, test_size=0.4, random_state=42)
        X_va, X_te, y_va, y_te = train_test_split(X_tmp, y_tmp, test_size=0.5, random_state=42)
        for s_name, s_ops in spaces.items():
            info, _, _ = run_single_pysr(
                X_tr, y_tr, X_va, y_va, X_te, y_te,
                list(spec.variables), spec.sympy_str, spec.train_domain,
                bin_ops=s_ops["binary"], un_ops=s_ops["unary"],
                niterations=20, populations=4, population_size=25, seed=42,
                out_dir=f"results/phase_12/checkpoints/abl_{aid}_{s_name}",
            )
            abl_rows.append({"dataset_id": aid, "search_space": s_name, **(info or {})})
    pd.DataFrame(abl_rows).to_csv("results/phase_12/metrics/search_space_ablation.csv", index=False)

    # 3. Noise robustness (0%, 5%, 10%, 20%, 30%) x 5 seeds on A02
    noise_rows = []
    spec_a2 = get_algebraic_spec("A02")
    for nl in [0.0, 0.05, 0.10, 0.20, 0.30]:
        exprs = []
        for seed in [0, 1, 2, 3, 4]:
            b = generate_algebraic_dataset("A02", sample_count=300, noise_level=nl, seed=seed)
            df = b["df"]
            X = df[["x"]].to_numpy()
            y = df["y"].to_numpy()
            y_clean = df["y_clean"].to_numpy()
            X_tr, X_tmp, y_tr, y_tmp, _, yc_tmp = train_test_split(X, y, y_clean, test_size=0.4, random_state=seed)
            X_va, X_te, y_va, _, _, yc_te = train_test_split(X_tmp, y_tmp, yc_tmp, test_size=0.5, random_state=seed)
            info, _, _ = run_single_pysr(
                X_tr, y_tr, X_va, y_va, X_te, yc_te,
                ["x"], spec_a2.sympy_str, spec_a2.train_domain,
                bin_ops=["+", "-", "*"], un_ops=["square"],
                niterations=15, populations=4, population_size=25, seed=seed,
                out_dir=f"results/phase_12/checkpoints/noise_{int(nl*100)}_s{seed}",
            )
            exprs.append(info["normalized_equation"] if info else "None")
            noise_rows.append({"noise_pct": int(nl * 100), "seed": seed, **(info or {})})
        stab = compute_expression_stability(exprs)
        print(f"[Noise {int(nl*100)}%] modal={stab['modal_expression']} ({stab['modal_fraction']})")

    noise_df = pd.DataFrame(noise_rows)
    noise_df.to_csv("results/phase_12/metrics/noise_robustness_5seeds.csv", index=False)

    # 4. Plots
    pf_a2 = pd.read_csv("results/phase_12/pareto_fronts/A02_pareto.csv")
    plt.figure(figsize=(7.5, 4.2))
    plt.plot(pf_a2["complexity"], pf_a2["validation_rmse"], "bo-")
    plt.yscale("log")
    plt.xlabel("Expression Complexity"); plt.ylabel("Validation RMSE (log)")
    plt.title("A02 Pareto Frontier (PySR)")
    plt.grid(True, alpha=0.3); plt.tight_layout()
    plt.savefig("results/phase_12/plots/A02_pareto_front.png", dpi=150)
    plt.close()

    nsum = noise_df.groupby("noise_pct", as_index=False).agg(
        test_rmse_mean=("test_rmse", "mean"),
        test_rmse_std=("test_rmse", "std"),
        equiv_rate=("numeric_equivalent", "mean"),
    )
    fig, ax1 = plt.subplots(figsize=(7.5, 4.2))
    ax1.errorbar(nsum["noise_pct"], nsum["test_rmse_mean"], yerr=nsum["test_rmse_std"], fmt="ro-", label="Clean-Target Test RMSE")
    ax1.set_xlabel("Noise (%)"); ax1.set_ylabel("Test RMSE", color="r")
    ax2 = ax1.twinx()
    ax2.plot(nsum["noise_pct"], nsum["equiv_rate"] * 100, "bs--", label="Structural Recovery (%)")
    ax2.set_ylabel("Recovery Rate (%)", color="b")
    plt.title("A02 PySR Noise Robustness (5 Seeds)")
    plt.tight_layout()
    plt.savefig("results/phase_12/plots/noise_recovery_and_rmse.png", dpi=150)
    plt.close()

    print("Phase 12 experiments and plots completed.")


if __name__ == "__main__":
    main()
