"""PySR adapter for Phase 23 Track A comparisons."""

from pathlib import Path
import time
import tracemalloc
import numpy as np
import sympy as sp

from cosmos.discovery.algebraic.pysr_engine import COSMOSPySREngine
from cosmos.equations.complexity import analyze_complexity
from cosmos.evaluation.structure import evaluate_structural_recovery
from experiments.phase_23.adapters.base import BenchmarkResult


class PySRAdapter:
    name = "PySR"

    def run(self, dataset: dict, config: dict) -> BenchmarkResult:
        tracemalloc.start()
        t0 = time.perf_counter()

        X_tr, y_tr = dataset["X_train"], dataset["y_train"]
        X_te, y_te = dataset["X_test"], dataset["y_test"]
        X_ood, y_ood = dataset["X_ood"], dataset["y_ood"]
        vars_list = dataset["feature_names"]
        seed = config["seed"]

        engine = COSMOSPySREngine(
            niterations=config.get("niterations", 18),
            populations=config.get("populations", 4),
            population_size=config.get("population_size", 24),
            procs=0,
            maxsize=16,
            maxdepth=6,
            unary_operators=dataset.get("unary_operators", ["square", "sin", "exp"]),
            random_state=seed,
            output_directory=Path("experiments/phase_23/results/checkpoints") / f"pysr_{dataset['benchmark_id']}_{config['condition']}_s{seed}",
        )
        engine.fit(X_tr, y_tr, variable_names=vars_list)
        eq_str = str(engine.model.sympy())

        syms = [sp.Symbol(v) for v in vars_list]
        expr = sp.sympify(eq_str, locals={v: s for v, s in zip(vars_list, syms)})
        fn = sp.lambdify(syms, expr, modules=["numpy"])

        def _pred(X):
            with np.errstate(all="ignore"):
                out = np.asarray(fn(*[X[:, i] for i in range(X.shape[1])]), dtype=float)
            if out.ndim == 0:
                out = np.full(len(X), float(out), dtype=float)
            return out

        p_te = _pred(X_te)
        p_ood = _pred(X_ood)
        rmse_te = float(np.sqrt(np.mean((y_te - p_te) ** 2))) if np.all(np.isfinite(p_te)) else float("inf")
        rmse_ood = float(np.sqrt(np.mean((y_ood - p_ood) ** 2))) if np.all(np.isfinite(p_ood)) else float("inf")

        rec = evaluate_structural_recovery(eq_str, dataset["ground_truth"], domain=dataset["domain"])
        used_vars = {s.name for s in expr.free_symbols}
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
            equations=[eq_str],
            prediction_rmse=round(rmse_te, 6),
            ood_rmse=round(rmse_ood, 6),
            structural_recovery=bool(rec["numeric_equivalent"]),
            variable_f1=round(var_f1, 4),
            complexity=float(analyze_complexity(eq_str)["node_count"]),
            runtime_seconds=round(runtime, 4),
            peak_memory_mb=round(peak / (1024 * 1024), 3),
        )
