"""Polynomial Regression + Lasso adapter for Phase 23 Track A."""

import time
import tracemalloc
import numpy as np
from sklearn.linear_model import LassoCV
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures, StandardScaler

from experiments.phase_23.adapters.base import BenchmarkResult


class LassoPolyAdapter:
    name = "PolyLasso"

    def run(self, dataset: dict, config: dict) -> BenchmarkResult:
        tracemalloc.start()
        t0 = time.perf_counter()

        X_tr, y_tr = dataset["X_train"], dataset["y_train"]
        X_te, y_te = dataset["X_test"], dataset["y_test"]
        X_ood, y_ood = dataset["X_ood"], dataset["y_ood"]

        poly = PolynomialFeatures(degree=3, include_bias=False)
        pipe = make_pipeline(poly, StandardScaler(), LassoCV(cv=3, random_state=config["seed"], max_iter=5000))
        pipe.fit(X_tr, y_tr)

        p_te = pipe.predict(X_te)
        p_ood = pipe.predict(X_ood)
        rmse_te = float(np.sqrt(np.mean((y_te - p_te) ** 2)))
        rmse_ood = float(np.sqrt(np.mean((y_ood - p_ood) ** 2)))

        lasso = pipe.named_steps["lassocv"]
        active = int(np.sum(np.abs(lasso.coef_) > 1e-6)) + 1
        feat_names = poly.get_feature_names_out(dataset["feature_names"])
        used_vars = set()
        for fname, coef in zip(feat_names, lasso.coef_):
            if abs(coef) > 1e-6:
                for v in dataset["feature_names"]:
                    if v in fname.split(" ") or any(tok.startswith(f"{v}^") or tok == v for tok in fname.split(" ")):
                        used_vars.add(v)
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
            equations=[f"LassoPoly3({active} terms)"],
            prediction_rmse=round(rmse_te, 6),
            ood_rmse=round(rmse_ood, 6),
            structural_recovery=False,
            variable_f1=round(var_f1, 4),
            complexity=float(active),
            runtime_seconds=round(runtime, 4),
            peak_memory_mb=round(peak / (1024 * 1024), 3),
        )
