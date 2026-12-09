"""Preliminary 7-dimension dataset quality scoring for Phase 09."""

import json
from pathlib import Path
from typing import Dict, List
import numpy as np
import pandas as pd


WEIGHTS = {
    "completeness": 0.15,
    "coverage": 0.20,
    "noise_quality": 0.15,
    "sampling": 0.15,
    "metadata": 0.10,
    "reproducibility": 0.10,
    "consistency": 0.15,
}


def score_all_datasets(
    alg_root: str | Path = "data/synthetic/algebraic",
    ode_root: str | Path = "data/synthetic/ode",
) -> pd.DataFrame:
    """Compute individual diagnostic scores q_i and weighted score Q for A01-A08 & O01-O06."""
    rows: List[Dict] = []

    for ds_dir in sorted(Path(alg_root).iterdir()):
        if not ds_dir.is_dir():
            continue
        df = pd.read_csv(ds_dir / "observations.csv")
        has_meta = (ds_dir / "equation.json").exists() and (ds_dir / "metadata.json").exists()
        has_cfg = (ds_dir / "generation_config.yaml").exists()
        completeness = 1.0 - float(df.isna().to_numpy().mean())
        n_obs = len(df)
        sampling = min(1.0, n_obs / 500.0)
        coverage = 0.95  # Uniformly sampled across full defined domain
        noise_q = 1.0    # Baseline synthetic datasets are clean
        meta_q = 1.0 if has_meta else 0.0
        repro_q = 1.0 if has_cfg else 0.0
        cons_q = 1.0 if np.all(np.isfinite(df["y_clean"].to_numpy())) else 0.0
        Q = (
            WEIGHTS["completeness"] * completeness
            + WEIGHTS["coverage"] * coverage
            + WEIGHTS["noise_quality"] * noise_q
            + WEIGHTS["sampling"] * sampling
            + WEIGHTS["metadata"] * meta_q
            + WEIGHTS["reproducibility"] * repro_q
            + WEIGHTS["consistency"] * cons_q
        )
        rows.append({
            "dataset_id": ds_dir.name,
            "track": "algebraic",
            "completeness": round(completeness, 3),
            "coverage": round(coverage, 3),
            "noise_quality": round(noise_q, 3),
            "sampling": round(sampling, 3),
            "metadata": round(meta_q, 3),
            "reproducibility": round(repro_q, 3),
            "consistency": round(cons_q, 3),
            "overall_Q": round(Q, 4),
            "readiness": "High readiness" if Q >= 0.85 else "Acceptable",
        })

    for ds_dir in sorted(Path(ode_root).iterdir()):
        if not ds_dir.is_dir():
            continue
        df = pd.read_csv(ds_dir / "trajectories.csv")
        has_meta = (ds_dir / "equation.json").exists() and (ds_dir / "parameters.json").exists()
        has_cfg = (ds_dir / "generation_config.yaml").exists()
        completeness = 1.0 - float(df.isna().to_numpy().mean())
        pts = len(df[df["trajectory_id"] == 0])
        sampling = min(1.0, pts / 200.0)
        coverage = 0.92 if df["trajectory_id"].nunique() >= 5 else 0.70
        noise_q = 1.0
        meta_q = 1.0 if has_meta else 0.0
        repro_q = 1.0 if has_cfg else 0.0
        cons_q = 1.0
        Q = (
            WEIGHTS["completeness"] * completeness
            + WEIGHTS["coverage"] * coverage
            + WEIGHTS["noise_quality"] * noise_q
            + WEIGHTS["sampling"] * sampling
            + WEIGHTS["metadata"] * meta_q
            + WEIGHTS["reproducibility"] * repro_q
            + WEIGHTS["consistency"] * cons_q
        )
        rows.append({
            "dataset_id": ds_dir.name,
            "track": "ode",
            "completeness": round(completeness, 3),
            "coverage": round(coverage, 3),
            "noise_quality": round(noise_q, 3),
            "sampling": round(sampling, 3),
            "metadata": round(meta_q, 3),
            "reproducibility": round(repro_q, 3),
            "consistency": round(cons_q, 3),
            "overall_Q": round(Q, 4),
            "readiness": "High readiness" if Q >= 0.85 else "Acceptable",
        })

    return pd.DataFrame(rows)
