"""Unified Phase 16 Runner: V01-V12 Irrelevant Variable Detection (5 Seeds)."""

import os
import time
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

from cosmos.generators import generate_ode_dataset
from cosmos.preprocessing.irrelevant_features import add_irrelevant_features
from cosmos.preprocessing.correlated_features import (
    add_correlated_redundant,
    add_noisy_proxy,
    add_nonlinear_irrelevant,
)
from cosmos.preprocessing.noise import add_gaussian_noise
from cosmos.feature_selection import (
    select_with_lasso,
    select_with_elasticnet,
    select_with_mutual_information,
    select_with_permutation_importance,
    select_with_pysr,
    select_ode_variables_sindy,
)
from cosmos.evaluation.variable_selection import compute_selection_metrics
from cosmos.evaluation.selection_stability import compute_selection_stability

ROOT = Path(r"c:\Users\darsh\OneDrive\Desktop\project cosmos")
os.chdir(ROOT)
SEEDS = [0, 1, 2, 3, 4]


A16_BENCHMARKS = {
    "A16-01": (2, lambda X: 3.0 * X[:, 0] + 2.0 * (X[:, 1] ** 2), ["x1", "x2"]),
    "A16-02": (2, lambda X: 4.0 * (X[:, 0] ** 2) - X[:, 1], ["x1", "x2"]),
    "A16-03": (2, lambda X: np.sin(X[:, 0]) + X[:, 1], ["x1", "x2"]),
    "A16-04": (2, lambda X: np.exp(-X[:, 0]) + (X[:, 1] ** 2), ["x1", "x2"]),
    "A16-05": (3, lambda X: X[:, 0] * X[:, 1] + X[:, 2], ["x1", "x2", "x3"]),
}


def run_scaling_v01_v06():
    """V01-V06: N_irrelevant in {0, 2, 5, 10, 20, 50} on A16-01 across 5 seeds."""
    rows = []
    stab_rows = []
    levels = [("V01", 0), ("V02", 2), ("V03", 5), ("V04", 10), ("V05", 20), ("V06", 50)]
    for exp_id, n_irr in levels:
        sel_by_method = {"lasso": [], "elasticnet": [], "mutual_info": [], "perm_imp": [], "pysr": []}
        for seed in SEEDS:
            rng = np.random.default_rng(seed)
            X_base = rng.uniform(-3.0, 3.0, size=(300, 2))
            y = 3.0 * X_base[:, 0] + 2.0 * (X_base[:, 1] ** 2)
            X_aug, _, _ = add_irrelevant_features(X_base, n_irrelevant=n_irr, seed=seed + 10)
            names = [f"x{i+1}" for i in range(X_aug.shape[1])]
            X_tr, X_tmp, y_tr, y_tmp = train_test_split(X_aug, y, test_size=0.4, random_state=seed)
            X_va, X_te, y_va, y_te = train_test_split(X_tmp, y_tmp, test_size=0.5, random_state=seed)

            deg = 1 if n_irr >= 50 else 2
            r_las = select_with_lasso(X_tr, y_tr, X_va, y_va, names, poly_degree=deg)
            r_en = select_with_elasticnet(X_tr, y_tr, X_va, y_va, names, poly_degree=deg)
            r_mi = select_with_mutual_information(X_tr, y_tr, names, seed=seed)
            r_pi = select_with_permutation_importance(X_tr, y_tr, X_va, y_va, names, seed=seed)

            # Run PySR up to N_irrelevant <= 20 (practical search space); at 50, screen top-10 MI first
            if n_irr <= 20:
                r_py = select_with_pysr(
                    X_tr, y_tr, X_va, y_va, X_te, y_te, names,
                    unary_operators=["square"], niterations=12, seed=seed,
                    output_dir=f"results/phase_16/algebraic/ckpt_{exp_id}_s{seed}",
                )
            else:
                top10 = sorted(r_mi.scores.items(), key=lambda kv: kv[1], reverse=True)[:10]
                top_names = [k for k, _ in top10]
                idx_map = [names.index(k) for k in top_names]
                r_py = select_with_pysr(
                    X_tr[:, idx_map], y_tr, X_va[:, idx_map], y_va, X_te[:, idx_map], y_te, top_names,
                    unary_operators=["square"], niterations=12, seed=seed,
                    output_dir=f"results/phase_16/algebraic/ckpt_{exp_id}_s{seed}",
                )

            for mkey, res in [("lasso", r_las), ("elasticnet", r_en), ("mutual_info", r_mi), ("perm_imp", r_pi), ("pysr", r_py)]:
                m = compute_selection_metrics(res.selected_variables, ["x1", "x2"], all_vars=names)
                rows.append({"exp_id": exp_id, "n_irrelevant": n_irr, "seed": seed, "method": mkey, **m})
                sel_by_method[mkey].append(res.selected_variables)

        for mkey, s_lists in sel_by_method.items():
            st = compute_selection_stability(s_lists)
            stab_rows.append({"exp_id": exp_id, "n_irrelevant": n_irr, "method": mkey, "mean_jaccard": st["mean_jaccard"]})

    df_scale = pd.DataFrame(rows)
    df_stab = pd.DataFrame(stab_rows)
    df_scale.to_csv("results/phase_16/robustness/irrelevant_feature_scaling.csv", index=False)
    df_stab.to_csv("results/phase_16/robustness/seed_stability.csv", index=False)
    return df_scale, df_stab


def run_benchmarks_and_v10():
    """Run A16-01..A16-05 (10 irrelevant vars) and V10 (10% noise + 10 irrelevant vars)."""
    rows = []
    for bid, (n_rel, fn, true_vars) in A16_BENCHMARKS.items():
        for noise_pct in ([0, 10] if bid == "A16-01" else [0]):
            for seed in SEEDS:
                rng = np.random.default_rng(seed)
                X_base = rng.uniform(-3.0, 3.0, size=(300, n_rel))
                y_clean = fn(X_base)
                y = add_gaussian_noise(y_clean, noise_pct / 100.0, rng=np.random.default_rng(seed + 50)) if noise_pct > 0 else y_clean
                X_aug, _, _ = add_irrelevant_features(X_base, n_irrelevant=10, seed=seed + 20)
                names = [f"x{i+1}" for i in range(X_aug.shape[1])]
                X_tr, X_tmp, y_tr, y_tmp = train_test_split(X_aug, y, test_size=0.4, random_state=seed)
                X_va, X_te, y_va, y_te = train_test_split(X_tmp, y_tmp, test_size=0.5, random_state=seed)

                r_las = select_with_lasso(X_tr, y_tr, X_va, y_va, names)
                r_mi = select_with_mutual_information(X_tr, y_tr, names, seed=seed)
                r_py = select_with_pysr(
                    X_tr, y_tr, X_va, y_va, X_te, y_te, names,
                    unary_operators=["square", "sin", "exp"], niterations=12, seed=seed,
                    output_dir=f"results/phase_16/algebraic/ckpt_{bid}_n{noise_pct}_s{seed}",
                )
                for mkey, res in [("lasso", r_las), ("mutual_info", r_mi), ("pysr", r_py)]:
                    m = compute_selection_metrics(res.selected_variables, true_vars, all_vars=names)
                    rows.append({"dataset_id": bid, "noise_pct": noise_pct, "seed": seed, "method": mkey, **m})
    df_b = pd.DataFrame(rows)
    df_b.to_csv("results/phase_16/algebraic/selected_variables.csv", index=False)
    return df_b


def run_v07_v09_correlated():
    """V07 Correlated redundant, V08 Noisy proxy, V09 Nonlinear irrelevant on A16-01."""
    rows = []
    for exp_id, kind in [("V07_correlated", "corr"), ("V08_noisy_proxy", "proxy"), ("V09_nonlinear", "nonlin")]:
        for seed in SEEDS:
            rng = np.random.default_rng(seed)
            X_base = rng.uniform(-3.0, 3.0, size=(300, 2))
            y = 3.0 * X_base[:, 0] + 2.0 * (X_base[:, 1] ** 2)
            if kind == "corr":
                X_aug = add_correlated_redundant(X_base, source_col=0, n_copies=2, noise_std=0.05, seed=seed)
                names = ["x1", "x2", "x1_copy1", "x1_copy2"]
                group_x1 = {"x1", "x1_copy1", "x1_copy2"}
            elif kind == "proxy":
                X_aug = add_noisy_proxy(X_base, source_col=0, proxy_noise_std=0.25, seed=seed)
                names = ["x1", "x2", "x1_proxy"]
                group_x1 = {"x1", "x1_proxy"}
            else:
                X_aug = add_nonlinear_irrelevant(X_base, source_col=0, seed=seed)
                names = ["x1", "x2", "cos_x1", "abs_x1"]
                group_x1 = {"x1"}

            X_tr, X_tmp, y_tr, y_tmp = train_test_split(X_aug, y, test_size=0.4, random_state=seed)
            X_va, X_te, y_va, y_te = train_test_split(X_tmp, y_tmp, test_size=0.5, random_state=seed)

            r_las = select_with_lasso(X_tr, y_tr, X_va, y_va, names)
            r_en = select_with_elasticnet(X_tr, y_tr, X_va, y_va, names)
            r_py = select_with_pysr(
                X_tr, y_tr, X_va, y_va, X_te, y_te, names,
                unary_operators=["square"], niterations=12, seed=seed,
                output_dir=f"results/phase_16/algebraic/ckpt_{exp_id}_s{seed}",
            )
            for mkey, res in [("lasso", r_las), ("elasticnet", r_en), ("pysr", r_py)]:
                exact_m = compute_selection_metrics(res.selected_variables, ["x1", "x2"], all_vars=names)
                sel_set = set(res.selected_variables)
                grp_hit = (len(sel_set & group_x1) > 0) and ("x2" in sel_set)
                rows.append({
                    "exp_id": exp_id, "seed": seed, "method": mkey,
                    "exact_f1": exact_m["f1"], "exact_fdr": exact_m["fdr"],
                    "group_recovered": grp_hit, "selected": ",".join(res.selected_variables),
                })
    df_c = pd.DataFrame(rows)
    df_c.to_csv("results/phase_16/robustness/correlation_analysis.csv", index=False)
    return df_c


def run_v11_ode():
    """V11: ODE state-variable selection on O01 (x) and O03 (x, v) with 3 irrelevant sensors."""
    rows = []
    for oid, true_states in [("O01", ["x"]), ("O03", ["x", "v"])]:
        for seed in SEEDS:
            b = generate_ode_dataset(oid, n_trajectories=5, n_points=200, noise_level=0.05, seed=seed)
            df = b["df"].copy()
            rng = np.random.default_rng(seed + 90)
            df["z1"] = rng.normal(0, 1, size=len(df))
            df["z2"] = rng.normal(0, 1, size=len(df))
            df["z3"] = df[true_states[0]] + rng.normal(0, 0.3, size=len(df))
            all_cols = true_states + ["z1", "z2", "z3"]
            tr_df = df[df["trajectory_id"] < 4]

            res = select_ode_variables_sindy(tr_df, all_cols, true_state_count=len(true_states), threshold=0.15)
            m = compute_selection_metrics(res.selected_variables, true_states, all_vars=all_cols)
            rows.append({
                "dataset_id": oid, "seed": seed,
                "selected": ",".join(res.selected_variables),
                "n_active_terms": len(res.metadata["active_terms"]), **m,
            })
    df_ode = pd.DataFrame(rows)
    df_ode.to_csv("results/phase_16/ode/selected_state_variables.csv", index=False)
    return df_ode


def make_plots(df_scale, df_stab, df_corr):
    # 1. Variable selection F1 vs N_irrelevant
    s = df_scale.groupby(["n_irrelevant", "method"], as_index=False)["f1"].mean()
    plt.figure(figsize=(8, 4.3))
    for m, grp in s.groupby("method"):
        plt.plot(grp["n_irrelevant"], grp["f1"], "o-", label=m)
    plt.xlabel("Number of Irrelevant Variables"); plt.ylabel("Variable Selection F1")
    plt.title("A16-01 Variable Selection F1 vs Dimensionality (5 Seeds)")
    plt.ylim(-0.05, 1.05); plt.legend(); plt.grid(True, alpha=0.3); plt.tight_layout()
    plt.savefig("results/phase_16/plots/variable_selection_f1.png", dpi=150)
    plt.close()

    # 2. False Discovery Rate
    f = df_scale.groupby(["n_irrelevant", "method"], as_index=False)["fdr"].mean()
    plt.figure(figsize=(8, 4.3))
    for m, grp in f.groupby("method"):
        plt.plot(grp["n_irrelevant"], grp["fdr"], "s--", label=m)
    plt.xlabel("Number of Irrelevant Variables"); plt.ylabel("False Discovery Rate (FDR)")
    plt.title("A16-01 False Discovery Rate vs Dimensionality (5 Seeds)")
    plt.ylim(-0.05, 1.05); plt.legend(); plt.grid(True, alpha=0.3); plt.tight_layout()
    plt.savefig("results/phase_16/plots/false_discovery_rate.png", dpi=150)
    plt.close()

    # 3. Correlated/Proxy/Nonlinear F1 comparison
    piv = df_corr.groupby(["exp_id", "method"], as_index=False)["exact_f1"].mean().pivot(index="exp_id", columns="method", values="exact_f1")
    piv.plot(kind="bar", figsize=(7.5, 4.2))
    plt.ylabel("Exact Variable F1"); plt.title("Correlated, Proxy, and Nonlinear Irrelevant Features")
    plt.xticks(rotation=15); plt.ylim(0, 1.05); plt.tight_layout()
    plt.savefig("results/phase_16/plots/feature_importance.png", dpi=150)
    plt.close()

    # 4. Selection Stability (Jaccard)
    plt.figure(figsize=(8, 4.3))
    for m, grp in df_stab.groupby("method"):
        plt.plot(grp["n_irrelevant"], grp["mean_jaccard"], "^-", label=m)
    plt.xlabel("Number of Irrelevant Variables"); plt.ylabel("Mean Pairwise Jaccard Stability")
    plt.title("Cross-Seed Selection Stability (V01-V06)")
    plt.ylim(-0.05, 1.05); plt.legend(); plt.grid(True, alpha=0.3); plt.tight_layout()
    plt.savefig("results/phase_16/plots/selection_stability.png", dpi=150)
    plt.close()


def main():
    df_scale, df_stab = run_scaling_v01_v06()
    run_benchmarks_and_v10()
    df_corr = run_v07_v09_correlated()
    run_v11_ode()
    make_plots(df_scale, df_stab, df_corr)
    print("Phase 16 experiments V01-V12 and plots completed.")


if __name__ == "__main__":
    main()
