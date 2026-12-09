"""Unified Phase 15 Missing-Data & Recovery Experimental Suite."""

import os
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

from cosmos.generators import generate_ode_dataset, get_algebraic_spec
from cosmos.preprocessing.missing_data import (
    random_missingness,
    block_missingness,
    variable_missingness,
    trajectory_missingness,
    mar_missingness,
    mnar_missingness,
)
from cosmos.preprocessing.imputation import (
    mean_imputation,
    median_imputation,
    linear_interpolation,
    spline_interpolation,
    evaluate_imputation_quality,
)
from cosmos.preprocessing.noise import add_gaussian_noise
from cosmos.discovery.algebraic.robust_search import run_pysr_with_loss
from cosmos.discovery.ode.sparse_discovery import SparseODEDiscovery
from cosmos.discovery.ode.weak_form import WeakFormODEDiscovery
from cosmos.evaluation.structure import evaluate_structural_recovery

ROOT = Path(r"c:\Users\darsh\OneDrive\Desktop\project cosmos")
os.chdir(ROOT)
SEEDS = [0, 1, 2, 3, 4]


def run_imputation_vs_observed_a02():
    rows = []
    x = np.linspace(-5.0, 5.0, 300)
    y_clean = 2.0 * x**2 + 3.0 * x + 1.0

    for miss_frac in [0.0, 0.05, 0.10, 0.20, 0.30, 0.40, 0.50]:
        for seed in SEEDS:
            rng = np.random.default_rng(seed)
            y_miss, mask = random_missingness(y_clean, miss_frac, rng)
            # Keep boundary points observed so interpolation is strictly interior
            if miss_frac > 0:
                y_miss[0], y_miss[-1] = y_clean[0], y_clean[-1]
                mask[0], mask[-1] = False, False

            idx = np.arange(len(x))
            tr_idx, tmp_idx = train_test_split(idx, test_size=0.4, random_state=seed)
            va_idx, te_idx = train_test_split(tmp_idx, test_size=0.5, random_state=seed)

            X_all = x.reshape(-1, 1)
            X_te, y_te_clean = X_all[te_idx], y_clean[te_idx]

            # Build strategies on training targets
            strat_targets = {}
            obs_tr_mask = ~mask[tr_idx]
            obs_va_mask = ~mask[va_idx]
            strat_targets["I01_observed_only"] = (
                X_all[tr_idx][obs_tr_mask], y_clean[tr_idx][obs_tr_mask],
                X_all[va_idx][obs_va_mask], y_clean[va_idx][obs_va_mask],
                {"imp_rmse": 0.0, "imp_mae": 0.0},
            )

            # Mean & Median fit strictly on train observed
            y_tr_imp_mean, imp_m = mean_imputation(y_miss[tr_idx].reshape(-1, 1))
            y_va_imp_mean = imp_m.transform(y_miss[va_idx].reshape(-1, 1)).ravel()
            q_mean = evaluate_imputation_quality(y_clean[tr_idx], y_tr_imp_mean.ravel(), mask[tr_idx]) if mask[tr_idx].any() else {"imp_rmse": 0.0, "imp_mae": 0.0}
            strat_targets["I02_mean"] = (X_all[tr_idx], y_tr_imp_mean.ravel(), X_all[va_idx], y_va_imp_mean, q_mean)

            y_tr_imp_med, imp_med = median_imputation(y_miss[tr_idx].reshape(-1, 1))
            y_va_imp_med = imp_med.transform(y_miss[va_idx].reshape(-1, 1)).ravel()
            q_med = evaluate_imputation_quality(y_clean[tr_idx], y_tr_imp_med.ravel(), mask[tr_idx]) if mask[tr_idx].any() else {"imp_rmse": 0.0, "imp_mae": 0.0}
            strat_targets["I02b_median"] = (X_all[tr_idx], y_tr_imp_med.ravel(), X_all[va_idx], y_va_imp_med, q_med)

            # Linear & Spline interpolation on sorted training indices only
            tr_sorted = np.sort(tr_idx)
            y_tr_lin = linear_interpolation(x[tr_sorted], y_miss[tr_sorted])
            y_tr_spl = spline_interpolation(x[tr_sorted], y_miss[tr_sorted])
            # Fill any edge NaNs in train-only interpolation with train mean
            tr_mean_val = float(np.nanmean(y_miss[tr_sorted]))
            y_tr_lin = np.where(np.isfinite(y_tr_lin), y_tr_lin, tr_mean_val)
            y_tr_spl = np.where(np.isfinite(y_tr_spl), y_tr_spl, tr_mean_val)
            q_lin = evaluate_imputation_quality(y_clean[tr_sorted], y_tr_lin, mask[tr_sorted]) if mask[tr_sorted].any() else {"imp_rmse": 0.0, "imp_mae": 0.0}
            q_spl = evaluate_imputation_quality(y_clean[tr_sorted], y_tr_spl, mask[tr_sorted]) if mask[tr_sorted].any() else {"imp_rmse": 0.0, "imp_mae": 0.0}
            strat_targets["I03_linear_interp"] = (X_all[tr_sorted], y_tr_lin, X_all[va_idx][obs_va_mask], y_clean[va_idx][obs_va_mask], q_lin)
            strat_targets["I04_spline_interp"] = (X_all[tr_sorted], y_tr_spl, X_all[va_idx][obs_va_mask], y_clean[va_idx][obs_va_mask], q_spl)

            for s_name, (Xtr_s, ytr_s, Xva_s, yva_s, q_imp) in strat_targets.items():
                res = run_pysr_with_loss(
                    Xtr_s, ytr_s, Xva_s, yva_s, X_te, y_te_clean, ["x"],
                    niterations=12, populations=4, population_size=25, seed=seed,
                    output_dir=f"results/phase_15/raw_experiments/ckpt_{s_name}_M{int(miss_frac*100)}_s{seed}",
                )
                norm_eq = res.get("normalized_equation") or ""
                st = evaluate_structural_recovery(norm_eq, "2*x**2 + 3*x + 1", domain={"x": (-5.0, 5.0)})
                rows.append({
                    "missing_pct": int(miss_frac * 100),
                    "strategy": s_name,
                    "seed": seed,
                    "imp_rmse": q_imp["imp_rmse"],
                    "imp_mae": q_imp["imp_mae"],
                    "clean_test_rmse": res["test_rmse"],
                    "complexity": res["complexity"],
                    "recovered": st["numeric_equivalent"],
                })
    df = pd.DataFrame(rows)
    df.to_csv("results/phase_15/metrics/imputation_vs_observed_a02.csv", index=False)
    return df


def run_six_benchmarks_missingness():
    rows = []
    for aid in ["A01", "A02", "A03", "A04", "A05", "A07"]:
        spec = get_algebraic_spec(aid)
        low, high = spec.train_domain["x"]
        x = np.linspace(low, high, 300)
        y_clean = spec.func({"x": x})
        X_all = x.reshape(-1, 1)
        ops_u = ["square", "sin", "cos", "exp", "sqrt"]
        for seed in SEEDS:
            rng = np.random.default_rng(seed)
            y_miss, mask = random_missingness(y_clean, 0.20, rng)
            idx = np.arange(len(x))
            tr_idx, tmp_idx = train_test_split(idx, test_size=0.4, random_state=seed)
            va_idx, te_idx = train_test_split(tmp_idx, test_size=0.5, random_state=seed)

            obs_tr, obs_va = ~mask[tr_idx], ~mask[va_idx]
            y_tr_mean, _ = mean_imputation(y_miss[tr_idx].reshape(-1, 1))
            for s_name, Xtr, ytr in [
                ("observed_only", X_all[tr_idx][obs_tr], y_clean[tr_idx][obs_tr]),
                ("mean_imputed", X_all[tr_idx], y_tr_mean.ravel()),
            ]:
                res = run_pysr_with_loss(
                    Xtr, ytr, X_all[va_idx][obs_va], y_clean[va_idx][obs_va], X_all[te_idx], y_clean[te_idx],
                    ["x"], binary_operators=["+", "-", "*", "/"], unary_operators=ops_u,
                    niterations=12, populations=4, population_size=25, seed=seed,
                    output_dir=f"results/phase_15/raw_experiments/ckpt_b6_{aid}_{s_name}_s{seed}",
                )
                st = evaluate_structural_recovery(res.get("normalized_equation") or "", spec.sympy_str, domain=spec.train_domain)
                rows.append({"dataset_id": aid, "strategy": s_name, "seed": seed, "clean_test_rmse": res["test_rmse"], "recovered": st["numeric_equivalent"]})
    df = pd.DataFrame(rows)
    df.to_csv("results/phase_15/metrics/six_benchmarks_20pct_missing.csv", index=False)
    return df


def run_mechanisms_and_combined():
    # 1. MCAR vs MAR vs MNAR vs Block (20% missing on A02, observed_only vs mean_imputed)
    x = np.linspace(-5.0, 5.0, 300)
    y_clean = 2.0 * x**2 + 3.0 * x + 1.0
    X_all = x.reshape(-1, 1)
    mech_rows = []
    for mech in ["MCAR", "MAR", "MNAR", "Block"]:
        for seed in SEEDS:
            rng = np.random.default_rng(seed)
            if mech == "MCAR":
                y_miss, mask = random_missingness(y_clean, 0.20, rng)
            elif mech == "MAR":
                y_miss, mask = mar_missingness(y_clean, np.abs(x), 0.20, rng)
            elif mech == "MNAR":
                y_miss, mask = mnar_missingness(y_clean, 0.20)
            else:
                y_miss, mask = block_missingness(y_clean, 0.20, rng)

            idx = np.arange(len(x))
            tr_idx, tmp_idx = train_test_split(idx, test_size=0.4, random_state=seed)
            va_idx, te_idx = train_test_split(tmp_idx, test_size=0.5, random_state=seed)
            obs_tr, obs_va = ~mask[tr_idx], ~mask[va_idx]
            y_tr_m, _ = mean_imputation(y_miss[tr_idx].reshape(-1, 1))
            for s_name, Xtr, ytr in [
                ("observed_only", X_all[tr_idx][obs_tr], y_clean[tr_idx][obs_tr]),
                ("mean_imputed", X_all[tr_idx], y_tr_m.ravel()),
            ]:
                res = run_pysr_with_loss(
                    Xtr, ytr, X_all[va_idx][obs_va], y_clean[va_idx][obs_va], X_all[te_idx], y_clean[te_idx],
                    ["x"], niterations=12, populations=4, population_size=25, seed=seed,
                    output_dir=f"results/phase_15/raw_experiments/ckpt_mech_{mech}_{s_name}_s{seed}",
                )
                mech_rows.append({"mechanism": mech, "strategy": s_name, "seed": seed, "clean_test_rmse": res["test_rmse"]})
    df_mech = pd.DataFrame(mech_rows)
    df_mech.to_csv("results/phase_15/metrics/mechanisms_comparison.csv", index=False)

    # 2. Variable-specific missingness on A06 (y = x1^2 + 2*x2, 20% missing in x2)
    var_rows = []
    for seed in SEEDS:
        rng = np.random.default_rng(seed)
        X6 = rng.uniform(-3.0, 3.0, size=(300, 2))
        y6 = X6[:, 0] ** 2 + 2.0 * X6[:, 1]
        X6_miss, mask6 = variable_missingness(X6, column=1, missing_fraction=0.20, rng=rng)
        tr_idx, tmp_idx = train_test_split(np.arange(300), test_size=0.4, random_state=seed)
        va_idx, te_idx = train_test_split(tmp_idx, test_size=0.5, random_state=seed)
        X6_tr_imp, imp6 = mean_imputation(X6_miss[tr_idx])
        X6_va_imp = imp6.transform(X6_miss[va_idx])
        res = run_pysr_with_loss(
            X6_tr_imp, y6[tr_idx], X6_va_imp, y6[va_idx], X6[te_idx], y6[te_idx],
            ["x1", "x2"], niterations=12, populations=4, population_size=25, seed=seed,
            output_dir=f"results/phase_15/raw_experiments/ckpt_A06_var_s{seed}",
        )
        var_rows.append({"seed": seed, "clean_test_rmse": res["test_rmse"], "equation": res["normalized_equation"]})
    pd.DataFrame(var_rows).to_csv("results/phase_15/metrics/variable_missingness_a06.csv", index=False)

    # 3. Combined noise + missingness (C01..C07) on A02
    comb_matrix = [
        ("C01", 0.05, 0.05), ("C02", 0.05, 0.20), ("C03", 0.10, 0.10),
        ("C04", 0.10, 0.30), ("C05", 0.20, 0.10), ("C06", 0.20, 0.30), ("C07", 0.30, 0.40),
    ]
    comb_rows = []
    for cid, nl, ml in comb_matrix:
        for seed in SEEDS:
            rng = np.random.default_rng(seed)
            y_noisy = add_gaussian_noise(y_clean, nl, rng=np.random.default_rng(seed + 100))
            y_miss, mask = random_missingness(y_noisy, ml, rng=np.random.default_rng(seed + 200))
            tr_idx, tmp_idx = train_test_split(np.arange(len(x)), test_size=0.4, random_state=seed)
            va_idx, te_idx = train_test_split(tmp_idx, test_size=0.5, random_state=seed)
            obs_tr, obs_va = ~mask[tr_idx], ~mask[va_idx]
            res = run_pysr_with_loss(
                X_all[tr_idx][obs_tr], y_miss[tr_idx][obs_tr],
                X_all[va_idx][obs_va], y_miss[va_idx][obs_va],
                X_all[te_idx], y_clean[te_idx],
                ["x"], niterations=12, populations=4, population_size=25, seed=seed,
                output_dir=f"results/phase_15/raw_experiments/ckpt_{cid}_s{seed}",
            )
            comb_rows.append({"exp_id": cid, "noise_pct": int(nl * 100), "missing_pct": int(ml * 100), "seed": seed, "clean_test_rmse": res["test_rmse"]})
    df_comb = pd.DataFrame(comb_rows)
    df_comb.to_csv("results/phase_15/metrics/combined_noise_missingness.csv", index=False)
    return df_mech, df_comb


def run_ode_missingness_suite():
    ode_rows = []
    for oid in ["O01", "O03", "O04"]:
        for ml in [0.0, 0.10, 0.20, 0.30]:
            for seed in SEEDS:
                b = generate_ode_dataset(oid, n_trajectories=5, n_points=200, noise_level=0.05, seed=seed)
                df = b["df"]
                spec = b["spec"]
                scols = list(spec.state_variables)
                ccols = [f"{v}_clean" for v in scols]
                tr_raw = df[df["trajectory_id"] < 4].copy()
                te_df = df[df["trajectory_id"] == 4].sort_values("time")
                X_te, t_te = te_df[ccols].to_numpy(), te_df["time"].to_numpy()

                # Apply missingness (keep endpoints so interpolation is well-defined)
                rng = np.random.default_rng(seed + 500)
                tr_obs_frames = []
                tr_lin_frames = []
                tr_spl_frames = []
                for tid, grp in tr_raw.groupby("trajectory_id"):
                    grp = grp.sort_values("time").reset_index(drop=True)
                    t_g = grp["time"].to_numpy()
                    if ml > 0:
                        keep = rng.random(len(grp)) >= ml
                        keep[0], keep[-1] = True, True
                    else:
                        keep = np.ones(len(grp), dtype=bool)
                    tr_obs_frames.append(grp.loc[keep].copy())

                    g_lin = grp.copy()
                    g_spl = grp.copy()
                    for c in scols:
                        vals = grp[c].to_numpy().copy()
                        vals[~keep] = np.nan
                        g_lin[c] = linear_interpolation(t_g, vals)
                        g_spl[c] = spline_interpolation(t_g, vals)
                    tr_lin_frames.append(g_lin)
                    tr_spl_frames.append(g_spl)

                df_obs = pd.concat(tr_obs_frames, ignore_index=True)
                df_lin = pd.concat(tr_lin_frames, ignore_index=True)
                df_spl = pd.concat(tr_spl_frames, ignore_index=True)

                for mname, model, data_in in [
                    ("linear_interp_stlsq", SparseODEDiscovery(degree=2, threshold=0.1, diff_method="fd"), df_lin),
                    ("spline_interp_stlsq", SparseODEDiscovery(degree=2, threshold=0.1, diff_method="fd"), df_spl),
                    ("weak_form_observed", WeakFormODEDiscovery(degree=2, threshold=0.1), df_obs),
                ]:
                    model.fit(data_in, scols)
                    try:
                        sim = model.simulate_trajectory(X_te[0], t_te)
                        t_rmse = float(np.sqrt(np.mean((X_te - sim) ** 2)))
                    except Exception:
                        t_rmse = float("nan")
                    ode_rows.append({"dataset_id": oid, "missing_pct": int(ml * 100), "seed": seed, "method": mname, "traj_rmse": t_rmse})
    df_ode = pd.DataFrame(ode_rows)
    df_ode.to_csv("results/phase_15/ode/ode_missingness_results.csv", index=False)
    return df_ode


def make_plots(df_imp, df_mech, df_comb, df_ode):
    # 1. Imputation vs Observed-only
    s = df_imp.groupby(["missing_pct", "strategy"], as_index=False)["clean_test_rmse"].mean()
    plt.figure(figsize=(8, 4.3))
    for st, grp in s.groupby("strategy"):
        plt.plot(grp["missing_pct"], grp["clean_test_rmse"], "o-", label=st)
    plt.yscale("log")
    plt.xlabel("Missingness (%)"); plt.ylabel("Clean-Target Test RMSE (log)")
    plt.title("A02 Missingness: Observed-Only vs Imputation Strategies")
    plt.legend(); plt.grid(True, alpha=0.3); plt.tight_layout()
    plt.savefig("results/phase_15/plots/imputation_vs_observed.png", dpi=150)
    plt.close()

    # 2. Mechanisms MCAR/MAR/MNAR/Block
    ms = df_mech.groupby(["mechanism", "strategy"], as_index=False)["clean_test_rmse"].mean()
    piv = ms.pivot(index="mechanism", columns="strategy", values="clean_test_rmse")
    piv.plot(kind="bar", figsize=(7.5, 4.2))
    plt.ylabel("Clean-Target Test RMSE"); plt.title("20% Missingness Mechanisms (A02)")
    plt.xticks(rotation=0); plt.tight_layout()
    plt.savefig("results/phase_15/plots/mechanisms_comparison.png", dpi=150)
    plt.close()

    # 3. Combined noise + missingness
    cs = df_comb.groupby("exp_id", as_index=False)["clean_test_rmse"].mean()
    plt.figure(figsize=(7.5, 4))
    plt.bar(cs["exp_id"], cs["clean_test_rmse"], color="coral")
    plt.ylabel("Clean-Target Test RMSE"); plt.title("Combined Noise + Missingness (C01-C07)")
    plt.tight_layout()
    plt.savefig("results/phase_15/plots/combined_noise_missingness.png", dpi=150)
    plt.close()

    # 4. ODE missingness
    os_df = df_ode[df_ode["dataset_id"] == "O03"].groupby(["missing_pct", "method"], as_index=False)["traj_rmse"].mean()
    plt.figure(figsize=(7.5, 4.2))
    for m, grp in os_df.groupby("method"):
        plt.plot(grp["missing_pct"], grp["traj_rmse"], "o-", label=m)
    plt.xlabel("Missingness (%)"); plt.ylabel("Held-Out Trajectory RMSE")
    plt.title("O03 Missing-Data ODE Discovery (5% Noise)")
    plt.legend(); plt.grid(True, alpha=0.3); plt.tight_layout()
    plt.savefig("results/phase_15/plots/ode_missing_trajectory.png", dpi=150)
    plt.close()


def main():
    df_imp = run_imputation_vs_observed_a02()
    run_six_benchmarks_missingness()
    df_mech, df_comb = run_mechanisms_and_combined()
    df_ode = run_ode_missingness_suite()
    make_plots(df_imp, df_mech, df_comb, df_ode)
    print("Phase 15 experiments and plots completed.")


if __name__ == "__main__":
    main()
