"""Run all 5 experimental stages across 5 random seeds for Phase 11 baselines."""

import os
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from cosmos.generators import generate_algebraic_dataset, generate_ode_dataset
from cosmos.models.baselines.algebraic import train_models
from cosmos.models.baselines.experiment import run_algebraic_condition, run_ode_condition
from cosmos.models.baselines.metrics import evaluate_regression, evaluate_variable_selection
from cosmos.models.baselines.ode import SparseODEBaseline, estimate_ode_derivatives

SEEDS = (0, 1, 2, 3, 4)
ROOT = Path(r"c:\Users\darsh\OneDrive\Desktop\project cosmos")
os.chdir(ROOT)


def main():
    # Stage 1 & 5: Clean In-Domain & OOD across 6 algebraic benchmarks (5 seeds)
    alg_frames = []
    for aid in ["A01", "A02", "A03", "A04", "A06", "A07"]:
        alg_frames.append(run_algebraic_condition(aid, noise_level=0.0, seeds=SEEDS))
    alg_all = pd.concat(alg_frames, ignore_index=True)
    alg_summary = (
        alg_all.groupby(["dataset_id", "model"], as_index=False)
        .agg(
            in_rmse_mean=("in_rmse", "mean"),
            in_rmse_std=("in_rmse", "std"),
            in_r2_mean=("in_r2", "mean"),
            ood_rmse_mean=("ood_rmse", "mean"),
            ood_r2_mean=("ood_r2", "mean"),
            complexity_mean=("complexity_value", "mean"),
        )
    )
    alg_summary.to_csv("results/phase_11/comparisons/algorithm_comparison.csv", index=False)

    # Stage 5 summary: In-domain vs OOD generalization
    gen_summary = (
        alg_all.groupby("model", as_index=False)
        .agg(
            mean_in_rmse=("in_rmse", "mean"),
            mean_in_r2=("in_r2", "mean"),
            mean_ood_rmse=("ood_rmse", "mean"),
            mean_ood_r2=("ood_r2", "mean"),
        )
    )
    gen_summary.to_csv("results/phase_11/comparisons/generalization_comparison.csv", index=False)

    # Stage 2 & 3: Noise (0..30%) and Missingness (0..30%) robustness on A02
    rob_frames = []
    for nl in [0.0, 0.01, 0.05, 0.10, 0.20, 0.30]:
        rob_frames.append(run_algebraic_condition("A02", noise_level=nl, missing_rate=0.0, seeds=SEEDS))
    for mr in [0.10, 0.20, 0.30]:
        rob_frames.append(run_algebraic_condition("A02", noise_level=0.05, missing_rate=mr, seeds=SEEDS))
    rob_all = pd.concat(rob_frames, ignore_index=True)
    rob_summary = (
        rob_all.groupby(["noise_pct", "missing_pct", "model"], as_index=False)
        .agg(in_rmse_mean=("in_rmse", "mean"), in_rmse_std=("in_rmse", "std"), ood_rmse_mean=("ood_rmse", "mean"))
    )
    rob_summary.to_csv("results/phase_11/comparisons/robustness_comparison.csv", index=False)

    # Stage 4: Irrelevant variables (2 & 5 dummies) on A06 (y = x1^2 + 2*x2) with Lasso
    dummy_rows = []
    for n_dum in [2, 5]:
        for seed in SEEDS:
            b = generate_algebraic_dataset("A06", sample_count=500, noise_level=0.05, n_dummy_vars=n_dum, seed=seed)
            df = b["df"]
            feat_cols = [c for c in df.columns if c not in ("y", "y_clean")]
            X = df[feat_cols].to_numpy()
            y = df["y"].to_numpy()
            models = train_models(X[:400], y[:400], seed=seed, poly_degree=2)
            # Check which base variables appear in nonzero Lasso polynomial terms
            lasso_pipe = models["lasso"]
            poly_names = lasso_pipe.named_steps["polynomialfeatures"].get_feature_names_out(feat_cols)
            coefs = lasso_pipe.named_steps["lasso"].coef_
            selected_vars = set()
            for pname, c in zip(poly_names, coefs):
                if abs(c) > 1e-2:
                    for v in feat_cols:
                        if v in pname.split(" ") or pname.startswith(f"{v}^") or f" {v}" in pname or f"{v} " in pname:
                            selected_vars.add(v)
            vs = evaluate_variable_selection(selected_vars, ["x1", "x2"])
            dummy_rows.append({"dataset_id": "A06", "n_dummy": n_dum, "seed": seed, **vs})
    dummy_df = pd.DataFrame(dummy_rows)
    dummy_df.to_csv("results/phase_11/comparisons/dummy_variable_f1.csv", index=False)

    # Track B: ODE baselines across O01, O03, O04, O05 (clean + noisy gradient vs savgol)
    ode_frames = []
    for oid in ["O01", "O03", "O04", "O05"]:
        ode_frames.append(run_ode_condition(oid, noise_level=0.0, diff_method="gradient", reg_method="lasso", seeds=SEEDS))
    for nl in [0.05, 0.10, 0.20]:
        ode_frames.append(run_ode_condition("O03", noise_level=nl, diff_method="gradient", reg_method="lasso", seeds=SEEDS))
        ode_frames.append(run_ode_condition("O03", noise_level=nl, diff_method="savgol", reg_method="lasso", seeds=SEEDS))
    ode_all = pd.concat(ode_frames, ignore_index=True)
    ode_summary = (
        ode_all.groupby(["dataset_id", "noise_pct", "diff_method", "reg_method"], as_index=False)
        .agg(
            deriv_rmse_mean=("deriv_rmse", "mean"),
            deriv_r2_mean=("deriv_r2", "mean"),
            traj_rmse_mean=("traj_rmse", "mean"),
            active_terms_mean=("active_terms", "mean"),
        )
    )
    ode_summary.to_csv("results/phase_11/comparisons/ode_comparison.csv", index=False)

    # Visualizations
    # 1. Actual vs Predicted & Residuals on A02 (5% noise)
    b_a2 = generate_algebraic_dataset("A02", sample_count=500, noise_level=0.05, seed=42)
    b_a2_ood = generate_algebraic_dataset("A02", sample_count=150, noise_level=0.0, seed=43, use_ood_domain=True)
    df_tr = b_a2["df"].sort_values("x")
    df_ood = b_a2_ood["df"].sort_values("x")
    m_a2 = train_models(df_tr[["x"]].to_numpy(), df_tr["y"].to_numpy(), seed=42, poly_degree=2)

    plt.figure(figsize=(9, 4.5))
    plt.scatter(df_tr["x"], df_tr["y"], s=10, alpha=0.3, color="gray", label="Train (noisy)")
    plt.plot(df_ood["x"], df_ood["y_clean"], "k--", linewidth=2, label="True OOD")
    for name in ["polynomial", "lasso", "random_forest", "svr"]:
        x_all = np.vstack([df_tr[["x"]].to_numpy(), df_ood[["x"]].to_numpy()])
        plt.plot(x_all[:, 0], m_a2[name].predict(x_all), label=name)
    plt.axvline(5.0, color="red", linestyle=":", label="OOD boundary (x=5)")
    plt.xlabel("x"); plt.ylabel("y"); plt.title("A02 Actual vs Predicted (In-Domain + OOD Extrapolation)")
    plt.legend(); plt.tight_layout()
    plt.savefig("results/phase_11/algebraic/plots/actual_vs_predicted.png", dpi=150)
    plt.close()

    # 2. Residual analysis on A03 (sin(x))
    b_a3 = generate_algebraic_dataset("A03", sample_count=500, noise_level=0.05, seed=42)
    df3 = b_a3["df"]
    m_a3 = train_models(df3[["x"]].to_numpy()[:400], df3["y"].to_numpy()[:400], seed=42, poly_degree=2)
    x_te3 = df3[["x"]].to_numpy()[400:]
    y_te3 = df3["y_clean"].to_numpy()[400:]
    plt.figure(figsize=(8, 4))
    for name in ["polynomial", "random_forest", "gradient_boosting"]:
        res = y_te3 - m_a3[name].predict(x_te3)
        plt.scatter(x_te3[:, 0], res, s=15, alpha=0.6, label=name)
    plt.axhline(0, color="k", linestyle="--")
    plt.xlabel("x"); plt.ylabel("Residual (y_true - y_hat)"); plt.title("A03 sin(x) Test Residuals")
    plt.legend(); plt.tight_layout()
    plt.savefig("results/phase_11/algebraic/plots/residual_analysis.png", dpi=150)
    plt.close()

    # 3. Algorithm comparison bar plot (In-Domain vs OOD RMSE on A02/A03)
    sub_alg = alg_summary[alg_summary["dataset_id"] == "A02"]
    x_pos = np.arange(len(sub_alg))
    plt.figure(figsize=(9, 4.2))
    plt.bar(x_pos - 0.18, sub_alg["in_rmse_mean"], width=0.36, label="In-Domain RMSE")
    plt.bar(x_pos + 0.18, sub_alg["ood_rmse_mean"], width=0.36, label="OOD Extrapolation RMSE")
    plt.xticks(x_pos, sub_alg["model"], rotation=25)
    plt.yscale("log")
    plt.ylabel("RMSE (log scale)"); plt.title("A02 Baseline Comparison: In-Domain vs OOD")
    plt.legend(); plt.tight_layout()
    plt.savefig("results/phase_11/algebraic/plots/algorithm_comparison.png", dpi=150)
    plt.close()

    # 4. ODE trajectory comparison on O03 (held-out trajectory 4)
    b_o3 = generate_ode_dataset("O03", n_trajectories=5, n_points=200, noise_level=0.05, seed=42)
    df_o3 = b_o3["df"]
    tr_o3 = df_o3[df_o3["trajectory_id"] < 4]
    te_o3 = df_o3[df_o3["trajectory_id"] == 4].sort_values("time")
    X_tr_fd, dX_tr_fd = estimate_ode_derivatives(tr_o3, ["x", "v"], method="gradient")
    X_tr_sg, dX_tr_sg = estimate_ode_derivatives(tr_o3, ["x", "v"], method="savgol")
    m_fd = SparseODEBaseline(degree=2, method="lasso", alpha=0.005).fit(X_tr_fd, dX_tr_fd, ["x", "v"])
    m_sg = SparseODEBaseline(degree=2, method="lasso", alpha=0.005).fit(X_tr_sg, dX_tr_sg, ["x", "v"])
    t_te = te_o3["time"].to_numpy()
    y0_te = te_o3[["x_clean", "v_clean"]].to_numpy()[0]
    sim_fd = m_fd.simulate_trajectory(y0_te, t_te)
    sim_sg = m_sg.simulate_trajectory(y0_te, t_te)

    plt.figure(figsize=(8.5, 4.2))
    plt.plot(t_te, te_o3["x_clean"], "k-", linewidth=2, label="True x(t)")
    plt.plot(t_te, sim_fd[:, 0], "r--", label="Lasso + Finite Diff")
    plt.plot(t_te, sim_sg[:, 0], "b-.", label="Lasso + Savitzky-Golay")
    plt.xlabel("Time (s)"); plt.ylabel("x(t)"); plt.title("O03 Held-Out Trajectory Prediction (5% Noise)")
    plt.legend(); plt.tight_layout()
    plt.savefig("results/phase_11/ode/plots/ode_trajectory_comparison.png", dpi=150)
    plt.close()

    print("Phase 11 experiments and visualizations completed.")


if __name__ == "__main__":
    main()
