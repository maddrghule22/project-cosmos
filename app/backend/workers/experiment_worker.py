"""Background worker executing COSMOS discovery experiments."""

import json
from pathlib import Path
import threading
from uuid import uuid4
import pandas as pd

from cosmos.algorithm import COSMOSConfig, cosmos_discover
from cosmos.equations.complexity import analyze_complexity
from cosmos.equations.domain_analysis import inspect_real_domain
from app.backend.database.models import (
    Candidate,
    Dataset,
    Evaluation,
    Experiment,
    ExperimentLog,
    SessionLocal,
    ValidationRecord,
)


def _log(db, exp_id: str, msg: str) -> None:
    db.add(ExperimentLog(experiment_id=exp_id, message=msg))
    db.commit()


def run_experiment_task(experiment_id: str) -> None:
    """Execute a queued COSMOS discovery experiment and persist results."""
    with SessionLocal() as db:
        exp = db.get(Experiment, experiment_id)
        if exp is None:
            return
        if exp.cancel_requested:
            exp.status = "cancelled"
            _log(db, experiment_id, "Experiment cancelled before start.")
            db.commit()
            return

        exp.status = "running"
        db.commit()
        _log(db, experiment_id, f"Started {exp.track} discovery experiment '{exp.name}'.")

        ds = db.get(Dataset, exp.dataset_id)
        if ds is None:
            exp.status = "failed"
            _log(db, experiment_id, f"Dataset {exp.dataset_id} not found.")
            db.commit()
            return

        cfg_dict = json.loads(exp.configuration_json)
        df = pd.read_csv(ds.path)
        meta = json.loads(ds.metadata_json)

        try:
            _log(db, experiment_id, f"Loaded dataset {ds.name} ({len(df)} rows). Running COSMOS pipeline...")
            c_cfg = COSMOSConfig(
                seeds=cfg_dict.get("seeds", [0, 1]),
                niterations=cfg_dict.get("niterations", 15),
                populations=cfg_dict.get("populations", 4),
                population_size=cfg_dict.get("population_size", 24),
                unary_operators=["square", "sin", "cos", "exp"],
                ode_degree=cfg_dict.get("ode_degree", 2),
                ode_threshold=cfg_dict.get("ode_threshold", 0.1),
                use_variable_screening=cfg_dict.get("use_variable_screening", True),
                use_complexity_selection=cfg_dict.get("use_complexity_selection", True),
                use_uncertainty_estimation=cfg_dict.get("use_uncertainty_estimation", True),
                use_physics_validation=cfg_dict.get("use_physics_validation", True),
                ground_truth=meta.get("ground_truth"),
                checkpoint_dir=f"storage/experiments/{experiment_id}/checkpoints",
            )
            res = cosmos_discover({"df": df}, track=exp.track, config=c_cfg)

            db.refresh(exp)
            if exp.cancel_requested:
                exp.status = "cancelled"
                _log(db, experiment_id, "Experiment cancelled by user.")
                db.commit()
                return

            eval_map = {e.equation_id: e for e in res.evaluations}
            selected_db_id = None
            for c in res.candidates:
                cid = f"cand_{uuid4().hex[:10]}"
                if c.equation_id == res.selected_candidate_id:
                    selected_db_id = cid

                extra = {}
                if exp.track == "algebraic":
                    try:
                        extra["tree_metrics"] = analyze_complexity(c.expression)
                        extra["domain"] = inspect_real_domain(c.expression, c.variables[0] if c.variables else "x")
                    except Exception:
                        pass
                db.add(Candidate(
                    id=cid,
                    experiment_id=experiment_id,
                    expression=c.expression,
                    complexity=c.complexity,
                    variables_json=json.dumps(c.variables),
                    metadata_json=json.dumps({**c.metadata, **extra}),
                ))

                ev = eval_map[c.equation_id]
                for mname, mval in [
                    ("validation_rmse", ev.validation_rmse),
                    ("test_rmse", ev.test_rmse),
                    ("ood_rmse", ev.ood_rmse),
                    ("structural_score", ev.structural_score),
                    ("stability_score", ev.stability_score),
                ]:
                    db.add(Evaluation(candidate_id=cid, metric_name=mname, value=mval))

                db.add(ValidationRecord(
                    candidate_id=cid,
                    validation_type="physics_pipeline",
                    status=ev.physical_status,
                    details_json=json.dumps(ev.uncertainty),
                ))

            exp.selected_candidate_id = selected_db_id
            exp.status = "completed"
            _log(db, experiment_id, f"Completed with {len(res.candidates)} candidate(s). Selected: {selected_db_id}.")
            db.commit()
        except Exception as exc:
            exp.status = "failed"
            _log(db, experiment_id, f"Experiment failed: {exc}")
            db.commit()


def launch_experiment_worker(experiment_id: str) -> None:
    t = threading.Thread(target=run_experiment_task, args=(experiment_id,), daemon=True)
    t.start()
