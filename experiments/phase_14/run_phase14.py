"""Unified Phase 14 Noise Robustness Benchmark Runner."""

import os
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

from cosmos.generators import generate_ode_dataset, get_algebraic_spec
from cosmos.preprocessing.noise import (
    add_gaussian_noise,
    add_uniform_noise,
    add_relative_gaussian_noise,
)
from cosmos.preprocessing.derivatives import (
    finite_difference_derivative,
    savgol_derivative,
    spline_derivative,
)
from cosmos.discovery.algebraic.robust_search import run_pysr_with_loss
from cosmos.discovery.ode.weak_form import WeakFormODEDiscovery, estimate_decay_constant_weak
from cosmos.discovery.ode.sparse_discovery import SparseODEDiscovery
from cosmos.discovery.ode.ensemble import run_ensemble_ode
from cosmos.equations.coefficients import extract_polynomial_coefficients, coefficient_recovery_error
from cosmos.evaluation.noise_robustness import calculate_noise_robustness
from cosmos.evaluation.structure import evaluate_structural_recovery

ROOT = Path(r"c:\Users\darsh\OneDrive\Desktop\project cosmos")
os.chdir(ROOT)
SEEDS = [0, 1, 2, 3, 4]


def _eval_a02_pysr(X_tr, y_tr, X_va, y_va, X_te, yc_te, seed, **kwargs):
    res = run_pysr_with_loss(
        X_tr, y_tr, X_va, y_va, X_te, yc_te,
        variable_names=["x"], niterations=12, populations=4, population_size=25, seed=seed, **kwargs
    )
    norm_eq = res.get("normalized_equation") or ""
    struct = evaluate_structural_recovery(norm_eq, "2*x**2 + 3*x + 1", domain={"x": (-5.0, 5.0)})
    try:
        c_d = extract_polynomial_coefficients(norm_eq.replace("square(x)", "x**2"), "x")["coefficients"]
        coeff_err = coefficient_recovery_error(c_d, [2.0, 3.0, 1.0])
    except Exception:
        coeff_err = float("nan")
    return {**res, **struct, "coeff_error": coeff_err}


def run_algebraic_noise_suite():
    # 1. Gaussian, Uniform, Relative Gaussian across 0%, 1%, 5%, 10%, 20%, 30% (5 seeds) on A02
    nm_path = Path("results/phase_14/algebraic/noise_models_5seeds.csv")
    if nm_path.exists():
        df_models = pd.read_csv(nm_path)
    else:
        rows = []
        for nl in [0.0, 0.01, 0.05, 0.10, 0.20, 0.30]:
            for model_name in ["gaussian", "uniform", "relative_gaussian"]:
                for seed in SEEDS:
                    rng = np.random.default_rng(seed)
                    x = rng.uniform(-5.0, 5.0, 300)
                    y_clean = 2.0 * x**2 + 3.0 * x + 1.0
                    if nl == 0.0:
                        y_obs = y_clean.copy()
                    elif model_name == "gaussian":
                        y_obs = add_gaussian_noise(y_clean, nl, rng=np.random.default_rng(seed + 100))
                    elif model_name == "uniform":
                        y_obs = add_uniform_noise(y_clean, nl, rng=np.random.default_rng(seed + 200))
                    else:
                        y_obs = add_relative_gaussian_noise(y_clean, nl, noise_floor=0.05, rng=np.random.default_rng(seed + 300))

                    X = x.reshape(-1, 1)
                    X_tr, X_tmp, y_tr, y_tmp, _, yc_tmp = train_test_split(X, y_obs, y_clean, test_size=0.4, random_state=seed)
                    X_va, X_te, y_va, _, _, yc_te = train_test_split(X_tmp, y_tmp, yc_tmp, test_size=0.5, random_state=seed)
                    info = _eval_a02_pysr(
                        X_tr, y_tr, X_va, y_va, X_te, yc_te, seed,
                        output_dir=f"results/phase_14/algebraic/ckpt_{model_name}_{int(nl*100)}_s{seed}",
                    )
                    rows.append({"noise_model": model_name, "noise_pct": int(nl * 100), "seed": seed, **info})
        df_models = pd.DataFrame(rows)
        df_models.to_csv(nm_path, index=False)

    # 2. Strategy comparison (Direct L2 vs Savitzky-Golay vs HuberLoss) at 10% and 20% Gaussian noise
    st_path = Path("results/phase_14/algebraic/strategy_comparison.csv")
    if st_path.exists():
        df_strat = pd.read_csv(st_path)
    else:
        strat_rows = []
        for nl in [0.10, 0.20]:
            for strat, kw in [
                ("direct_l2", {"elementwise_loss": "L2DistLoss()", "smooth_1d_window": None}),
                ("savgol_15", {"elementwise_loss": "L2DistLoss()", "smooth_1d_window": 15}),
                ("huber_loss", {"elementwise_loss": "HuberLoss(1.0)", "smooth_1d_window": None}),
            ]:
                for seed in SEEDS:
                    rng = np.random.default_rng(seed)
                    x = rng.uniform(-5.0, 5.0, 300)
                    y_clean = 2.0 * x**2 + 3.0 * x + 1.0
                    y_obs = add_gaussian_noise(y_clean, nl, rng=np.random.default_rng(seed + 500))
                    X = x.reshape(-1, 1)
                    X_tr, X_tmp, y_tr, y_tmp, _, yc_tmp = train_test_split(X, y_obs, y_clean, test_size=0.4, random_state=seed)
                    X_va, X_te, y_va, _, _, yc_te = train_test_split(X_tmp, y_tmp, yc_tmp, test_size=0.5, random_state=seed)
                    info = _eval_a02_pysr(
                        X_tr, y_tr, X_va, y_va, X_te, yc_te, seed,
                        output_dir=f"results/phase_14/algebraic/ckpt_{strat}_{int(nl*100)}_s{seed}", **kw
                    )
                    strat_rows.append({"strategy": strat, "noise_pct": int(nl * 100), "seed": seed, **info})
        df_strat = pd.DataFrame(strat_rows)
        df_strat.to_csv(st_path, index=False)

    # 3. Input measurement noise (N-X01..N-X05)
    nx_matrix = [
        ("N-X01", 0.00, 0.10),
        ("N-X02", 0.01, 0.00),
        ("N-X03", 0.05, 0.00),
        ("N-X04", 0.05, 0.05),
        ("N-X05", 0.10, 0.10),
    ]
    nx_rows = []
    for exp_id, xn, yn in nx_matrix:
        for seed in SEEDS:
            rng = np.random.default_rng(seed)
            x_true = rng.uniform(-5.0, 5.0, 300)
            y_true = 2.0 * x_true**2 + 3.0 * x_true + 1.0
            x_obs = add_gaussian_noise(x_true, xn, rng=np.random.default_rng(seed + 700)) if xn > 0 else x_true.copy()
            y_obs = add_gaussian_noise(y_true, yn, rng=np.random.default_rng(seed + 800)) if yn > 0 else y_true.copy()
            X_obs = x_obs.reshape(-1, 1)
            X_tr, X_tmp, y_tr, y_tmp, _, Xt_tmp, _, yc_tmp = train_test_split(X_obs, y_obs, x_true.reshape(-1, 1), y_true, test_size=0.4, random_state=seed)
            # Evaluate against clean x_true -> y_true
            X_va, X_te_obs, y_va, _, _, X_te_clean, _, yc_te = train_test_split(X_tmp, y_tmp, Xt_tmp, yc_tmp, test_size=0.5, random_state=seed)
            info = _eval_a02_pysr(
                X_tr, y_tr, X_va, y_va, X_te_clean, yc_te, seed,
                output_dir=f"results/phase_14/algebraic/ckpt_{exp_id}_s{seed}",
            )
            nx_rows.append({"exp_id": exp_id, "x_noise_pct": int(xn * 100), "y_noise_pct": int(yn * 100), "seed": seed, **info})
    df_nx = pd.DataFrame(nx_rows)
    df_nx.to_csv("results/phase_14/algebraic/input_noise_experiments.csv", index=False)
    return df_models, df_strat, df_nx


def run_ode_noise_suite():
    # 1. Derivative estimation benchmark on O01
    deriv_rows = []
    t = np.linspace(0, 10, 500)
    k = 0.5
    x_clean = np.exp(-k * t)
    dx_true = -k * x_clean
    dt = float(t[1] - t[0])
    for nl in [0.0, 0.01, 0.05, 0.10, 0.20, 0.30]:
        for seed in SEEDS:
            x_obs = add_gaussian_noise(x_clean, nl, rng=np.random.default_rng(seed)) if nl > 0 else x_clean.copy()
            fd_rmse = float(np.sqrt(np.mean((finite_difference_derivative(x_obs, t) - dx_true) ** 2)))
            sg_rmse = float(np.sqrt(np.mean((savgol_derivative(x_obs, dt, window_length=21) - dx_true) ** 2)))
            sp_rmse = float(np.sqrt(np.mean((spline_derivative(x_obs, t) - dx_true) ** 2)))
            k_weak = estimate_decay_constant_weak(t, x_obs)
            deriv_rows.append({
                "noise_pct": int(nl * 100), "seed": seed,
                "fd_rmse": fd_rmse, "savgol_rmse": sg_rmse, "spline_rmse": sp_rmse,
                "weak_k_err": abs(k_weak - k),
            })
    df_deriv = pd.DataFrame(deriv_rows)
    df_deriv.to_csv("results/phase_14/derivative_analysis/derivative_methods.csv", index=False)

    # 2. ODE discovery comparison: FD vs SavGol vs Spline vs WeakForm across O01, O03, O04, O05
    ode_rows = []
    for oid in ["O01", "O03", "O04", "O05"]:
        for nl in [0.0, 0.05, 0.10, 0.20]:
            for seed in SEEDS:
                b = generate_ode_dataset(oid, n_trajectories=5, n_points=200, noise_level=nl, seed=seed)
                df = b["df"]
                spec = b["spec"]
                scols = list(spec.state_variables)
                ccols = [f"{v}_clean" for v in scols]
                tr_df = df[df["trajectory_id"] < 4]
                te_df = df[df["trajectory_id"] == 4].sort_values("time")
                X_te = te_df[ccols].to_numpy()
                t_te = te_df["time"].to_numpy()
                dX_te_true = np.vstack([spec.rhs(t_te[i], X_te[i], spec.parameters) for i in range(len(t_te))])

                for mname, model in [
                    ("fd_stlsq", SparseODEDiscovery(degree=2, threshold=0.1, diff_method="fd")),
                    ("savgol_stlsq", SparseODEDiscovery(degree=2, threshold=0.1, diff_method="savgol")),
                    ("spline_stlsq", SparseODEDiscovery(degree=2, threshold=0.1, diff_method="spline")),
                    ("weak_form_stlsq", WeakFormODEDiscovery(degree=2, threshold=0.1)),
                ]:
                    model.fit(tr_df, scols)
                    d_rmse = float(np.sqrt(np.mean((dX_te_true - model.predict_derivative(X_te)) ** 2)))
                    try:
                        sim = model.simulate_trajectory(X_te[0], t_te)
                        t_rmse = float(np.sqrt(np.mean((X_te - sim) ** 2)))
                    except Exception:
                        t_rmse = float("nan")
                    ode_rows.append({
                        "dataset_id": oid, "noise_pct": int(nl * 100), "seed": seed,
                        "method": mname, "deriv_rmse": d_rmse, "traj_rmse": t_rmse,
                        "active_terms": model.count_active_terms(),
                    })
    df_ode = pd.DataFrame(ode_rows)
    df_ode.to_csv("results/phase_14/ode/ode_noise_comparison.csv", index=False)

    # 3. Ensemble ODE uncertainty on O03 at 10% noise
    ens = run_ensemble_ode("O03", noise_level=0.10, seeds=SEEDS, threshold=0.1)
    ens_df = pd.DataFrame({
        "term": ens["feature_names"],
        "dx_inc_prob": ens["inclusion_prob"][0],
        "dx_mean": np.round(ens["mean_coef"][0], 4),
        "dx_std": np.round(ens["std_coef"][0], 4),
        "dv_inc_prob": ens["inclusion_prob"][1],
        "dv_mean": np.round(ens["mean_coef"][1], 4),
        "dv_std": np.round(ens["std_coef"][1], 4),
    })
    ens_df.to_csv("results/phase_14/coefficient_stability/O03_ensemble_10pct.csv", index=False)
    return df_deriv, df_ode, ens_df


def make_plots(df_models, df_strat, df_nx, df_deriv, df_ode):
    # 1. Algebraic noise models
    fig, ax = plt.subplots(figsize=(7.5, 4.2))
    for nm, grp in df_models.groupby("noise_model"):
        g = grp.groupby("noise_pct", as_index=False)["test_rmse"].mean()
        ax.plot(g["noise_pct"], g["test_rmse"], "o-", label=nm)
    ax.set_xlabel("Noise (%)"); ax.set_ylabel("Clean-Target Test RMSE")
    ax.set_title("A02 PySR Noise Models (5-Seed Mean)")
    ax.legend(); ax.grid(True, alpha=0.3); plt.tight_layout()
    plt.savefig("results/phase_14/robustness_plots/algebraic_noise_models.png", dpi=150)
    plt.close()

    # 2. Input noise N-X01..N-X05
    nx_sum = df_nx.groupby("exp_id", as_index=False)["test_rmse"].mean()
    plt.figure(figsize=(7, 4))
    plt.bar(nx_sum["exp_id"], nx_sum["test_rmse"], color="steelblue")
    plt.ylabel("Clean-Target Test RMSE"); plt.title("A02 Errors-in-Variables (Input + Output Noise)")
    plt.tight_layout()
    plt.savefig("results/phase_14/robustness_plots/input_noise_comparison.png", dpi=150)
    plt.close()

    # 3. Derivative estimation methods
    ds = df_deriv.groupby("noise_pct", as_index=False).mean()
    plt.figure(figsize=(7.5, 4.2))
    plt.plot(ds["noise_pct"], ds["fd_rmse"], "ro-", label="Finite Difference")
    plt.plot(ds["noise_pct"], ds["savgol_rmse"], "bs-", label="Savitzky-Golay")
    plt.plot(ds["noise_pct"], ds["spline_rmse"], "g^-", label="Smoothing Spline")
    plt.xlabel("Noise (%)"); plt.ylabel("Derivative RMSE")
    plt.title("O01 Derivative Estimation Error vs Noise")
    plt.legend(); plt.grid(True, alpha=0.3); plt.tight_layout()
    plt.savefig("results/phase_14/robustness_plots/ode_derivative_methods.png", dpi=150)
    plt.close()

    # 4. ODE Weak-Form vs FD vs SavGol trajectory RMSE on O03
    o3 = df_ode[df_ode["dataset_id"] == "O03"].groupby(["noise_pct", "method"], as_index=False)["traj_rmse"].mean()
    plt.figure(figsize=(7.5, 4.2))
    for m, grp in o3.groupby("method"):
        plt.plot(grp["noise_pct"], grp["traj_rmse"], "o-", label=m)
    plt.xlabel("Noise (%)"); plt.ylabel("Held-Out Trajectory RMSE")
    plt.title("O03 Harmonic Oscillator: Weak Form vs Derivative STLSQ")
    plt.legend(); plt.grid(True, alpha=0.3); plt.tight_layout()
    plt.savefig("results/phase_14/robustness_plots/ode_weak_vs_fd_trajectory.png", dpi=150)
    plt.close()


def main():
    df_models, df_strat, df_nx = run_algebraic_noise_suite()
    df_deriv, df_ode, ens_df = run_ode_noise_suite()
    make_plots(df_models, df_strat, df_nx, df_deriv, df_ode)
    print("Phase 14 experiments and plots completed.")


if __name__ == "__main__":
    main()
