"""Sparse Polynomial ODE regression adapter (finite differences + Lasso)."""

import time
import tracemalloc
import numpy as np
from scipy.integrate import solve_ivp
from sklearn.linear_model import Lasso
from sklearn.preprocessing import PolynomialFeatures

from experiments.phase_23.adapters.base import BenchmarkResult


class SparsePolynomialODEAdapter:
    name = "SparsePolyODE"

    def run(self, dataset: dict, config: dict) -> BenchmarkResult:
        tracemalloc.start()
        t0 = time.perf_counter()

        df = dataset["df"]
        ood_df = dataset["ood_df"].sort_values("time")
        state_cols = dataset["state_cols"]
        traj_ids = sorted(df["trajectory_id"].unique())
        train_ids = traj_ids[:-1]
        val_id = traj_ids[-1]

        X_rows, dX_rows = [], []
        for tid in train_ids:
            sub = df[df["trajectory_id"] == tid].sort_values("time")
            t = sub["time"].to_numpy(dtype=float)
            X = sub[state_cols].to_numpy(dtype=float)
            dX = np.gradient(X, t, axis=0)
            X_rows.append(X)
            dX_rows.append(dX)

        X_all = np.vstack(X_rows)
        dX_all = np.vstack(dX_rows)
        poly = PolynomialFeatures(degree=2, include_bias=True)
        Theta = poly.fit_transform(X_all)

        coefs = []
        for j in range(dX_all.shape[1]):
            reg = Lasso(alpha=0.02, max_iter=5000).fit(Theta, dX_all[:, j])
            coefs.append(reg.coef_)
        coef_mat = np.vstack(coefs)
        _, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        active = int(np.sum(np.abs(coef_mat) > 1e-6))

        def _sim(y0, t_ev):
            def rhs(t, y):
                if len(y) == 1:
                    phi = np.array([1.0, y[0], y[0] * y[0]])
                else:
                    phi = np.array([1.0, y[0], y[1], y[0] * y[0], y[0] * y[1], y[1] * y[1]])
                return np.clip(coef_mat @ phi, -1e4, 1e4)
            sol = solve_ivp(rhs, (float(t_ev[0]), float(t_ev[-1])), y0, t_eval=t_ev, method="RK45", max_step=0.5)
            return sol.y.T

        val_sub = df[df["trajectory_id"] == val_id].sort_values("time")
        t_val = val_sub["time"].to_numpy(dtype=float)
        y0_val = val_sub[state_cols].iloc[0].to_numpy(dtype=float)
        true_val = val_sub[state_cols].to_numpy(dtype=float)
        try:
            p_val = _sim(y0_val, t_val)
            val_rmse = float(np.sqrt(np.mean((true_val - p_val) ** 2))) if p_val.shape == true_val.shape else float("inf")
        except Exception:
            val_rmse = float("inf")

        t_ood = ood_df["time"].to_numpy(dtype=float)
        y0_ood = ood_df[state_cols].iloc[0].to_numpy(dtype=float)
        true_ood = ood_df[state_cols].to_numpy(dtype=float)
        try:
            p_ood = _sim(y0_ood, t_ood)
            ood_rmse = float(np.sqrt(np.mean((true_ood - p_ood) ** 2))) if p_ood.shape == true_ood.shape else float("inf")
        except Exception:
            ood_rmse = float("inf")

        runtime = time.perf_counter() - t0

        return BenchmarkResult(
            algorithm=self.name,
            benchmark_id=dataset["benchmark_id"],
            track="ode",
            equations=[f"SparsePolyODE({active} terms)"],
            prediction_rmse=round(val_rmse, 6) if np.isfinite(val_rmse) else float("inf"),
            ood_rmse=round(ood_rmse, 6) if np.isfinite(ood_rmse) else float("inf"),
            structural_recovery=bool(np.isfinite(val_rmse) and val_rmse < 0.5),
            complexity=float(active),
            runtime_seconds=round(runtime, 4),
            peak_memory_mb=round(peak / (1024 * 1024), 3),
        )
