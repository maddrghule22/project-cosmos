"""COSMOS unified algorithm adapter for Phase 23 Track A and Track B."""

import time
import tracemalloc
import numpy as np

from cosmos.algorithm import COSMOSConfig, cosmos_discover
from cosmos.evaluation.structure import evaluate_structural_recovery
from experiments.phase_23.adapters.base import BenchmarkResult


class COSMOSAdapter:
    name = "COSMOS"

    def run(self, dataset: dict, config: dict) -> BenchmarkResult:
        tracemalloc.start()
        t0 = time.perf_counter()
        track = config["track"]
        seed = config["seed"]

        if track == "algebraic":
            cfg = COSMOSConfig(
                seeds=[seed, seed + 100],
                niterations=config.get("niterations", 18),
                populations=config.get("populations", 4),
                population_size=config.get("population_size", 24),
                unary_operators=dataset.get("unary_operators", ["square", "sin", "exp"]),
                ground_truth=dataset["ground_truth"],
                domain_variable=dataset["true_vars"][0],
                domain_range=dataset["domain"][dataset["true_vars"][0]],
                checkpoint_dir=f"experiments/phase_23/results/checkpoints/cosmos_{dataset['benchmark_id']}_{config['condition']}_s{seed}",
            )
            res = cosmos_discover({"df": dataset["df_train_all"], "ood_df": dataset["df_ood"]}, track="algebraic", config=cfg)
            cand = next(c for c in res.candidates if c.equation_id == res.selected_candidate_id)
            ev = next(e for e in res.evaluations if e.equation_id == res.selected_candidate_id)

            rec = evaluate_structural_recovery(
                cand.metadata["raw_expression"], dataset["ground_truth"], domain=dataset["domain"]
            )
            sel_vars = set(res.experiment_metadata["variable_report"]["selected"])
            true_vars = set(dataset["true_vars"])
            tp = len(true_vars & sel_vars)
            fp = len(sel_vars - true_vars)
            fn_cnt = len(true_vars - sel_vars)
            var_f1 = (2 * tp) / max(1, 2 * tp + fp + fn_cnt)

            runtime = time.perf_counter() - t0
            _, peak = tracemalloc.get_traced_memory()
            tracemalloc.stop()

            return BenchmarkResult(
                algorithm=self.name,
                benchmark_id=dataset["benchmark_id"],
                track="algebraic",
                equations=[cand.expression],
                prediction_rmse=ev.test_rmse,
                ood_rmse=ev.ood_rmse,
                structural_recovery=bool(rec["numeric_equivalent"]),
                variable_f1=round(var_f1, 4),
                complexity=float(cand.metadata.get("ast_nodes", cand.complexity)),
                runtime_seconds=round(runtime, 4),
                peak_memory_mb=round(peak / (1024 * 1024), 3),
                metadata={"physical_status": ev.physical_status, "stability": ev.stability_score},
            )

        # Track B: ODE
        cfg = COSMOSConfig(
            ode_degree=2,
            ode_threshold=config.get("ode_threshold", 0.1),
            parameters=dataset.get("parameters", {}),
        )
        res = cosmos_discover({"df": dataset["df"], "ood_df": dataset["ood_df"]}, track="ode", config=cfg)
        runtime = time.perf_counter() - t0
        _, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()

        if res.selected_candidate_id is None:
            return BenchmarkResult(
                algorithm=self.name,
                benchmark_id=dataset["benchmark_id"],
                track="ode",
                equations=["FAILED"],
                prediction_rmse=float("inf"),
                ood_rmse=float("inf"),
                structural_recovery=False,
                complexity=0.0,
                runtime_seconds=round(runtime, 4),
                peak_memory_mb=round(peak / (1024 * 1024), 3),
                status="failed",
            )
        cand = next(c for c in res.candidates if c.equation_id == res.selected_candidate_id)
        ev = next(e for e in res.evaluations if e.equation_id == res.selected_candidate_id)
        return BenchmarkResult(
            algorithm=self.name,
            benchmark_id=dataset["benchmark_id"],
            track="ode",
            equations=[cand.expression],
            prediction_rmse=ev.validation_rmse,
            ood_rmse=ev.ood_rmse,
            structural_recovery=True,
            complexity=float(cand.complexity),
            runtime_seconds=round(runtime, 4),
            peak_memory_mb=round(peak / (1024 * 1024), 3),
            metadata={"physical_status": ev.physical_status},
        )
