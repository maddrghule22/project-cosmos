"""Random Forest Regression adapter for Phase 23 Track A (predictive benchmark)."""

import time
import tracemalloc
import numpy as np
from sklearn.ensemble import RandomForestRegressor

from experiments.phase_23.adapters.base import BenchmarkResult


class RandomForestAdapter:
    name = "RandomForest"

    def run(self, dataset: dict, config: dict) -> BenchmarkResult:
        tracemalloc.start()
        t0 = time.perf_counter()

        rf = RandomForestRegressor(n_estimators=100, random_state=config["seed"])
        rf.fit(dataset["X_train"], dataset["y_train"])

        p_te = rf.predict(dataset["X_test"])
        p_ood = rf.predict(dataset["X_ood"])
        rmse_te = float(np.sqrt(np.mean((dataset["y_test"] - p_te) ** 2)))
        rmse_ood = float(np.sqrt(np.mean((dataset["y_ood"] - p_ood) ** 2)))

        # Variable F1 via feature importance > 0.05
        used_vars = {
            name for name, imp in zip(dataset["feature_names"], rf.feature_importances_) if imp > 0.05
        }
        true_vars = set(dataset["true_vars"])
        tp = len(true_vars & used_vars)
        fp = len(used_vars - true_vars)
        fn_cnt = len(true_vars - used_vars)
        var_f1 = (2 * tp) / max(1, 2 * tp + fp + fn_cnt)

        runtime = time.perf_counter() - t0
        _, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()

        return BenchmarkResult(
            algorithm=self.name,
            benchmark_id=dataset["benchmark_id"],
            track="algebraic",
            equations=["NonSymbolic(RandomForestRegressor)"],
            prediction_rmse=round(rmse_te, 6),
            ood_rmse=round(rmse_ood, 6),
            structural_recovery=False,
            variable_f1=round(var_f1, 4),
            complexity=float(rf.n_estimators * 20),
            runtime_seconds=round(runtime, 4),
            peak_memory_mb=round(peak / (1024 * 1024), 3),
        )
