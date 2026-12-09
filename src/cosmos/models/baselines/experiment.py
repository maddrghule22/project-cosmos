"""Experiment runner helpers for Phase 11 baselines."""

from typing import Dict, List, Tuple
import numpy as np
import pandas as pd

from cosmos.generators import generate_algebraic_dataset, generate_ode_dataset
from .algebraic import extract_model_complexity, train_models
from .metrics import evaluate_regression, evaluate_variable_selection
from .ode import SparseODEBaseline, estimate_ode_derivatives


def run_algebraic_condition(
    dataset_id: str,
    noise_level: float = 0.0,
    missing_rate: float = 0.0,
    n_dummy_vars: int = 0,
    poly_degree: int = 2,
    seeds: Tuple[int, ...] = (0, 1, 2, 3, 4),
) -> pd.DataFrame:
    """Evaluate all 7 algebraic baselines across multiple seeds, reporting in-domain and OOD metrics."""
    rows: List[Dict] = []
    for seed in seeds:
        train_bundle = generate_algebraic_dataset(
            dataset_id, sample_count=500, noise_level=noise_level,
            missing_rate=missing_rate, n_dummy_vars=n_dummy_vars, seed=seed, use_ood_domain=False
        )
        ood_bundle = generate_algebraic_dataset(
            dataset_id, sample_count=200, noise_level=0.0,
            missing_rate=0.0, n_dummy_vars=n_dummy_vars, seed=seed + 1000, use_ood_domain=True
        )
        df_tr = train_bundle["df"]
        df_ood = ood_bundle["df"]
        feat_cols = [c for c in df_tr.columns if c not in ("y", "y_clean")]

        # 80/20 split within train_bundle; drop rows where target y is NaN for training
        n = len(df_tr)
        split_idx = int(0.8 * n)
        X_tr = df_tr[feat_cols].iloc[:split_idx].to_numpy()
        y_tr = df_tr["y"].iloc[:split_idx].to_numpy()
        valid_tr = ~np.isnan(y_tr)
        X_tr, y_tr = X_tr[valid_tr], y_tr[valid_tr]

        X_te = df_tr[feat_cols].iloc[split_idx:].to_numpy()
        y_te_clean = df_tr["y_clean"].iloc[split_idx:].to_numpy()
        X_ood = df_ood[feat_cols].to_numpy()
        y_ood_clean = df_ood["y_clean"].to_numpy()

        impute = missing_rate > 0.0
        models = train_models(X_tr, y_tr, seed=seed, poly_degree=poly_degree, impute_missing=impute)

        for name, model in models.items():
            in_m = evaluate_regression(y_te_clean, model.predict(X_te))
            ood_m = evaluate_regression(y_ood_clean, model.predict(X_ood))
            comp = extract_model_complexity(name, model)
            rows.append({
                "dataset_id": dataset_id,
                "seed": seed,
                "noise_pct": int(noise_level * 100),
                "missing_pct": int(missing_rate * 100),
                "n_dummy": n_dummy_vars,
                "model": name,
                "in_rmse": in_m["rmse"],
                "in_r2": in_m["r2"],
                "ood_rmse": ood_m["rmse"],
                "ood_r2": ood_m["r2"],
                "complexity_type": comp["complexity_type"],
                "complexity_value": comp["complexity_value"],
            })
    return pd.DataFrame(rows)


def run_ode_condition(
    dataset_id: str,
    noise_level: float = 0.0,
    diff_method: str = "gradient",
    reg_method: str = "lasso",
    alpha: float = 0.001,
    seeds: Tuple[int, ...] = (0, 1, 2, 3, 4),
) -> pd.DataFrame:
    """Evaluate ODE baseline on held-out trajectory (trajectory_id == 4) across 5 seeds."""
    rows: List[Dict] = []
    for seed in seeds:
        bundle = generate_ode_dataset(dataset_id, n_trajectories=5, n_points=200, noise_level=noise_level, seed=seed)
        df = bundle["df"]
        spec = bundle["spec"]
        state_cols = list(spec.state_variables)
        clean_cols = [f"{v}_clean" for v in state_cols]

        train_df = df[df["trajectory_id"] < 4]
        test_df = df[df["trajectory_id"] == 4].sort_values("time")

        X_tr, dX_tr = estimate_ode_derivatives(train_df, state_cols, method=diff_method)
        X_te_clean = test_df[clean_cols].to_numpy()
        t_te = test_df["time"].to_numpy()
        dX_te_true = np.vstack([spec.rhs(t_te[i], X_te_clean[i], spec.parameters) for i in range(len(t_te))])

        model = SparseODEBaseline(degree=2, method=reg_method, alpha=alpha)
        model.fit(X_tr, dX_tr, state_names=state_cols)
        dX_pred = model.predict(X_te_clean)
        deriv_m = evaluate_regression(dX_te_true.ravel(), dX_pred.ravel())

        try:
            X_sim = model.simulate_trajectory(X_te_clean[0], t_te)
            traj_rmse = float(np.sqrt(np.mean((X_te_clean - X_sim) ** 2)))
        except Exception:
            traj_rmse = float("nan")

        rows.append({
            "dataset_id": dataset_id,
            "seed": seed,
            "noise_pct": int(noise_level * 100),
            "diff_method": diff_method,
            "reg_method": reg_method,
            "deriv_rmse": deriv_m["rmse"],
            "deriv_r2": deriv_m["r2"],
            "traj_rmse": traj_rmse,
            "active_terms": model.count_active_terms(),
        })
    return pd.DataFrame(rows)
