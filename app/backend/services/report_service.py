"""Reproducible research report export (Markdown, JSON, CSV, PDF)."""

import json
from pathlib import Path
from typing import Tuple
from uuid import uuid4
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
import pandas as pd

from app.backend.database.models import (
    Candidate,
    Dataset,
    Evaluation,
    Experiment,
    Report,
    ValidationRecord,
)

REPORT_DIR = Path("storage/reports")
REPORT_DIR.mkdir(parents=True, exist_ok=True)


def generate_candidate_report(db, candidate_id: str, fmt: str = "markdown") -> Tuple[Path, str]:
    cand = db.get(Candidate, candidate_id)
    if cand is None:
        raise ValueError(f"Candidate {candidate_id} not found")
    exp = db.get(Experiment, cand.experiment_id)
    ds = db.get(Dataset, exp.dataset_id)
    evals = {
        e.metric_name: e.value
        for e in db.query(Evaluation).filter(Evaluation.candidate_id == candidate_id).all()
    }
    vals = [
        {"type": v.validation_type, "status": v.status, "details": json.loads(v.details_json)}
        for v in db.query(ValidationRecord).filter(ValidationRecord.candidate_id == candidate_id).all()
    ]

    payload = {
        "experiment_id": exp.id,
        "experiment_name": exp.name,
        "track": exp.track,
        "dataset": {"id": ds.id, "name": ds.name, "checksum": ds.checksum},
        "configuration": json.loads(exp.configuration_json),
        "candidate": {
            "id": cand.id,
            "expression": cand.expression,
            "complexity": cand.complexity,
            "variables": json.loads(cand.variables_json),
        },
        "evaluations": evals,
        "validations": vals,
    }

    rep_id = f"rep_{uuid4().hex[:8]}"
    fmt = fmt.lower()
    if fmt == "json":
        out = REPORT_DIR / f"{rep_id}_{candidate_id}.json"
        out.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        media = "application/json"
    elif fmt == "csv":
        out = REPORT_DIR / f"{rep_id}_{candidate_id}.csv"
        flat = {"candidate_id": cand.id, "expression": cand.expression, "complexity": cand.complexity, **evals}
        pd.DataFrame([flat]).to_csv(out, index=False)
        media = "text/csv"
    elif fmt == "pdf":
        out = REPORT_DIR / f"{rep_id}_{candidate_id}.pdf"
        with PdfPages(out) as pdf:
            fig, ax = plt.subplots(figsize=(8.27, 11.69))
            ax.axis("off")
            lines = [
                "COSMOS Studio — Reproducible Scientific Discovery Report",
                f"Experiment: {exp.name} ({exp.id})",
                f"Track: {exp.track.upper()} | Dataset: {ds.name} ({ds.checksum[:12]}...)",
                "",
                f"Candidate ID: {cand.id}",
                f"Expression: {cand.expression}",
                f"Complexity: {cand.complexity}",
                "",
                "Evaluation Metrics:",
                *[f"  - {k}: {v}" for k, v in evals.items()],
                "",
                "Validation Checks:",
                *[f"  - {v['type']}: {v['status']}" for v in vals],
            ]
            ax.text(0.06, 0.94, "\n".join(lines), va="top", fontsize=10, family="monospace")
            pdf.savefig(fig)
            plt.close(fig)
        media = "application/pdf"
    else:
        out = REPORT_DIR / f"{rep_id}_{candidate_id}.md"
        md = [
            f"# COSMOS Studio Research Report",
            f"- **Experiment:** {exp.name} (`{exp.id}`, track `{exp.track}`)",
            f"- **Dataset:** {ds.name} (SHA-256: `{ds.checksum[:16]}...`)",
            f"- **Candidate ID:** `{cand.id}`",
            f"- **Expression:** `{cand.expression}`",
            f"- **Complexity:** {cand.complexity}",
            "\n## Evaluation Metrics",
            *[f"- `{k}`: `{v}`" for k, v in evals.items()],
            "\n## Scientific Validation",
            *[f"- `{v['type']}`: **{v['status']}**" for v in vals],
        ]
        out.write_text("\n".join(md), encoding="utf-8")
        media = "text/markdown"

    db.add(Report(id=rep_id, experiment_id=exp.id, format=fmt, file_path=str(out)))
    db.commit()
    return out, media
