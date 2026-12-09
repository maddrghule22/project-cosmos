"""Versioned REST API v1 for COSMOS Studio."""

import json
from pathlib import Path
from typing import Optional
from uuid import uuid4
from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile
from fastapi.responses import FileResponse
import pandas as pd
from sqlalchemy.orm import Session

from cosmos.validation.validation_engine import PhysicsValidationEngine
from app.backend.database.models import (
    Candidate,
    Dataset,
    Evaluation,
    Experiment,
    ExperimentLog,
    ValidationRecord,
    get_db,
)
from app.backend.schemas.studio import (
    BenchmarkRunRequest,
    CandidateValidateRequest,
    ExperimentCreateRequest,
    SampleDatasetRequest,
)
from app.backend.security.validation import validate_upload
from app.backend.services.dataset_service import (
    create_preset_dataset,
    parse_uploaded_dataframe,
    save_dataset_to_storage,
)
from app.backend.services.report_service import generate_candidate_report
from app.backend.workers.experiment_worker import launch_experiment_worker

router = APIRouter(prefix="/api/v1")


@router.get("/health")
def health():
    return {"application": "COSMOS Studio", "status": "healthy", "version": "0.1.0"}


@router.get("/dashboard")
def get_dashboard(db: Session = Depends(get_db)):
    exps = db.query(Experiment).order_by(Experiment.created_at.desc()).all()
    datasets = db.query(Dataset).order_by(Dataset.created_at.desc()).all()
    return {
        "total_experiments": len(exps),
        "completed": sum(1 for e in exps if e.status == "completed"),
        "failed": sum(1 for e in exps if e.status == "failed"),
        "running": sum(1 for e in exps if e.status == "running"),
        "algebraic_runs": sum(1 for e in exps if e.track == "algebraic"),
        "ode_runs": sum(1 for e in exps if e.track == "ode"),
        "dataset_count": len(datasets),
        "recent_experiments": [
            {"id": e.id, "name": e.name, "track": e.track, "status": e.status, "selected_candidate_id": e.selected_candidate_id}
            for e in exps[:10]
        ],
    }


@router.post("/datasets")
async def import_dataset(
    file: UploadFile = File(...),
    name: Optional[str] = Form(None),
    track: str = Form("algebraic"),
    db: Session = Depends(get_db),
):
    raw = await file.read()
    try:
        safe_name = validate_upload(file.filename or "dataset.csv", raw)
        df = parse_uploaded_dataframe(safe_name, raw)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    ds_name = name or Path(safe_name).stem
    ds_id, path, checksum, meta = save_dataset_to_storage(
        ds_name, track, df, {"source": "uploaded", "ground_truth_available": False}
    )
    row = Dataset(
        id=ds_id, name=ds_name, track=track, path=path, checksum=checksum, metadata_json=json.dumps(meta)
    )
    db.add(row)
    db.commit()
    return {"id": ds_id, "name": ds_name, "track": track, "checksum": checksum, "metadata": meta}


@router.post("/datasets/sample")
def create_sample_dataset(req: SampleDatasetRequest, db: Session = Depends(get_db)):
    ds_id, ds_name, track, path, checksum, meta = create_preset_dataset(
        req.preset, noise_level=req.noise_level, seed=req.seed
    )
    row = Dataset(
        id=ds_id, name=ds_name, track=track, path=path, checksum=checksum, metadata_json=json.dumps(meta)
    )
    db.add(row)
    db.commit()
    return {"id": ds_id, "name": ds_name, "track": track, "checksum": checksum, "metadata": meta}


@router.get("/datasets")
def list_datasets(db: Session = Depends(get_db)):
    rows = db.query(Dataset).order_by(Dataset.created_at.desc()).all()
    return [
        {
            "id": r.id,
            "name": r.name,
            "track": r.track,
            "checksum": r.checksum,
            "metadata": json.loads(r.metadata_json),
        }
        for r in rows
    ]


@router.get("/datasets/{dataset_id}")
def get_dataset(dataset_id: str, db: Session = Depends(get_db)):
    row = db.get(Dataset, dataset_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Dataset not found")
    return {
        "id": row.id,
        "name": row.name,
        "track": row.track,
        "path": row.path,
        "checksum": row.checksum,
        "metadata": json.loads(row.metadata_json),
    }


@router.post("/experiments")
def create_experiment(req: ExperimentCreateRequest, db: Session = Depends(get_db)):
    if db.get(Dataset, req.dataset_id) is None:
        raise HTTPException(status_code=404, detail="Dataset not found")
    exp_id = f"exp_{uuid4().hex[:10]}"
    row = Experiment(
        id=exp_id,
        dataset_id=req.dataset_id,
        name=req.name,
        track=req.track,
        status="created",
        configuration_json=json.dumps(req.model_dump()),
    )
    db.add(row)
    db.add(ExperimentLog(experiment_id=exp_id, message="Experiment created."))
    db.commit()
    return {"experiment_id": exp_id, "status": "created", "configuration": req.model_dump()}


@router.get("/experiments")
def list_experiments(db: Session = Depends(get_db)):
    rows = db.query(Experiment).order_by(Experiment.created_at.desc()).all()
    return [
        {
            "id": r.id,
            "dataset_id": r.dataset_id,
            "name": r.name,
            "track": r.track,
            "status": r.status,
            "selected_candidate_id": r.selected_candidate_id,
        }
        for r in rows
    ]


@router.get("/experiments/{experiment_id}")
def get_experiment(experiment_id: str, db: Session = Depends(get_db)):
    row = db.get(Experiment, experiment_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Experiment not found")
    return {
        "id": row.id,
        "dataset_id": row.dataset_id,
        "name": row.name,
        "track": row.track,
        "status": row.status,
        "selected_candidate_id": row.selected_candidate_id,
        "configuration": json.loads(row.configuration_json),
    }


@router.post("/experiments/{experiment_id}/run")
def run_experiment(experiment_id: str, db: Session = Depends(get_db)):
    row = db.get(Experiment, experiment_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Experiment not found")
    if row.status == "running":
        return {"experiment_id": experiment_id, "status": "running"}
    row.cancel_requested = False
    row.status = "queued"
    db.commit()
    launch_experiment_worker(experiment_id)
    return {"experiment_id": experiment_id, "status": "queued"}


@router.post("/experiments/{experiment_id}/cancel")
def cancel_experiment(experiment_id: str, db: Session = Depends(get_db)):
    row = db.get(Experiment, experiment_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Experiment not found")
    row.cancel_requested = True
    if row.status in ("created", "queued"):
        row.status = "cancelled"
    db.add(ExperimentLog(experiment_id=experiment_id, message="Cancellation requested."))
    db.commit()
    return {"experiment_id": experiment_id, "status": row.status, "cancel_requested": True}


@router.get("/experiments/{experiment_id}/logs")
def get_experiment_logs(experiment_id: str, db: Session = Depends(get_db)):
    if db.get(Experiment, experiment_id) is None:
        raise HTTPException(status_code=404, detail="Experiment not found")
    logs = (
        db.query(ExperimentLog)
        .filter(ExperimentLog.experiment_id == experiment_id)
        .order_by(ExperimentLog.id.asc())
        .all()
    )
    return [{"id": l.id, "timestamp": l.timestamp.isoformat(), "message": l.message} for l in logs]


@router.get("/experiments/{experiment_id}/candidates")
def list_candidates(experiment_id: str, db: Session = Depends(get_db)):
    if db.get(Experiment, experiment_id) is None:
        raise HTTPException(status_code=404, detail="Experiment not found")
    cands = db.query(Candidate).filter(Candidate.experiment_id == experiment_id).all()
    out = []
    for c in cands:
        evals = {
            e.metric_name: e.value
            for e in db.query(Evaluation).filter(Evaluation.candidate_id == c.id).all()
        }
        vals = [
            {"validation_type": v.validation_type, "status": v.status, "details": json.loads(v.details_json)}
            for v in db.query(ValidationRecord).filter(ValidationRecord.candidate_id == c.id).all()
        ]
        out.append({
            "id": c.id,
            "expression": c.expression,
            "complexity": c.complexity,
            "variables": json.loads(c.variables_json),
            "metadata": json.loads(c.metadata_json),
            "evaluations": evals,
            "validations": vals,
        })
    return out


@router.post("/candidates/{candidate_id}/validate")
def validate_candidate(candidate_id: str, req: CandidateValidateRequest, db: Session = Depends(get_db)):
    cand = db.get(Candidate, candidate_id)
    if cand is None:
        raise HTTPException(status_code=404, detail="Candidate not found")
    engine = PhysicsValidationEngine()
    rep = engine.validate_equation(
        rhs_expr=cand.expression,
        domain_variable=req.domain_variable,
        domain_range=(req.domain_min, req.domain_max),
    )
    db.add(ValidationRecord(
        candidate_id=candidate_id,
        validation_type="manual_domain_check",
        status=rep.status,
        details_json=json.dumps(rep.checks),
    ))
    db.commit()
    return rep.to_dict()


@router.get("/candidates/{candidate_id}/report")
def export_candidate_report(
    candidate_id: str,
    format: str = Query("markdown", pattern="^(markdown|json|csv|pdf)$"),
    db: Session = Depends(get_db),
):
    try:
        out_path, media = generate_candidate_report(db, candidate_id, fmt=format)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    return FileResponse(path=str(out_path), media_type=media, filename=out_path.name)


@router.post("/benchmarks/run")
def run_benchmark_summary(req: BenchmarkRunRequest):
    bid = f"bench_{req.track}"
    return {"benchmark_id": bid, "track": req.track, "status": "completed"}


@router.get("/benchmarks/{benchmark_id}")
def get_benchmark_results(benchmark_id: str):
    if "ode" in benchmark_id:
        p = Path("experiments/phase_23/results/tables/track_b_overall.csv")
    else:
        p = Path("experiments/phase_23/results/tables/track_a_overall.csv")
    if not p.exists():
        return {"benchmark_id": benchmark_id, "rows": []}
    df = pd.read_csv(p)
    return {"benchmark_id": benchmark_id, "rows": df.fillna("").to_dict(orient="records")}
