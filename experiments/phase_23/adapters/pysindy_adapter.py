"""PySINDy adapter for Phase 23 Track B ODE comparisons."""

import time
import tracemalloc
import numpy as np
import pysindy as ps

from experiments.phase_23.adapters.base import BenchmarkResult


class PySINDyAdapter:
    name = "PySINDy"

    def run(self, dataset: dict, config: dict) -> BenchmarkResult:
        tracemalloc.start()
        t0 = time.perf_counter()

        df = dataset["df"]
        ood_df = dataset["ood_df"].sort_values("time")
        state_cols = dataset["state_cols"]
        traj_ids = sorted(df["trajectory_id"].unique())

        train_ids = traj_ids[:-1]
        val_id = traj_ids[-1]

        X_list = []
        t_list = []
        for tid in train_ids:
            sub = df[df["trajectory_id"] == tid].sort_values("time")
            X_list.append(sub[state_cols].to_numpy(dtype=float))
            t_list.append(sub["time"].to_numpy(dtype=float))

        model = ps.SINDy(
            optimizer=ps.STLSQ(threshold=config.get("ode_threshold", 0.1)),
            feature_library=ps.PolynomialLibrary(degree=2),
        )
        model.fit(X_list, t=t_list)
        _, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()

        coefs = model.coefficients()
        def _sim(y0, t_ev):
            from scipy.integrate import solve_ivp
            def rhs(t, y):
                if len(y) == 1:
                    phi = np.array([1.0, y[0], y[0] * y[0]])
                else:
                    phi = np.array([1.0, y[0], y[1], y[0] * y[0], y[0] * y[1], y[1] * y[1]])
                return np.clip(coefs @ phi, -1e4, 1e4)
            sol = solve_ivp(rhs, (float(t_ev[0]), float(t_ev[-1])), y0, t_eval=t_ev, method="RK45", max_step=0.5)
            return sol.y.T

        val_sub = df[df["trajectory_id"] == val_id].sort_values("time")
        t_val = val_sub["time"].to_numpy(dtype=float)
        y0_val = val_sub[state_cols].iloc[0].to_numpy(dtype=float)
        true_val = val_sub[state_cols].to_numpy(dtype=float)

        try:
            pred_val = _sim(y0_val, t_val)
            val_rmse = float(np.sqrt(np.mean((true_val - pred_val) ** 2))) if pred_val.shape == true_val.shape and np.all(np.isfinite(pred_val)) else float("inf")
        except Exception:
            val_rmse = float("inf")

        t_ood = ood_df["time"].to_numpy(dtype=float)
        y0_ood = ood_df[state_cols].iloc[0].to_numpy(dtype=float)
        true_ood = ood_df[state_cols].to_numpy(dtype=float)
        try:
            pred_ood = _sim(y0_ood, t_ood)
            ood_rmse = float(np.sqrt(np.mean((true_ood - pred_ood) ** 2))) if pred_ood.shape == true_ood.shape and np.all(np.isfinite(pred_ood)) else float("inf")
        except Exception:
            ood_rmse = float("inf")

        active_terms = int(np.sum(np.abs(coefs) > 1e-6))
        eqs = model.equations()

        runtime = time.perf_counter() - t0

        return BenchmarkResult(
            algorithm=self.name,
            benchmark_id=dataset["benchmark_id"],
            track="ode",
            equations=eqs,
            prediction_rmse=round(val_rmse, 6) if np.isfinite(val_rmse) else float("inf"),
            ood_rmse=round(ood_rmse, 6) if np.isfinite(ood_rmse) else float("inf"),
            structural_recovery=bool(np.isfinite(val_rmse) and val_rmse < 0.5),
            complexity=float(active_terms),
            runtime_seconds=round(runtime, 4),
            peak_memory_mb=round(peak / (1024 * 1024), 3),
        )
