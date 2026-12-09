"""Dataset import, inspection, and synthetic preset generation."""

import hashlib
import io
import json
from pathlib import Path
from typing import Any, Dict, Tuple
from uuid import uuid4
import numpy as np
import pandas as pd

from cosmos.generators import generate_algebraic_dataset, generate_ode_dataset

DATASET_DIR = Path("storage/datasets")
DATASET_DIR.mkdir(parents=True, exist_ok=True)


def parse_uploaded_dataframe(filename: str, raw_bytes: bytes) -> pd.DataFrame:
    ext = Path(filename).suffix.lower()
    buf = io.BytesIO(raw_bytes)
    if ext == ".csv":
        return pd.read_csv(buf)
    if ext == ".json":
        return pd.read_json(buf)
    if ext == ".parquet":
        return pd.read_parquet(buf)
    if ext == ".npy":
        arr = np.load(buf, allow_pickle=False)
        if arr.ndim == 1:
            arr = arr.reshape(-1, 1)
        cols = [f"col_{i}" for i in range(arr.shape[1])]
        return pd.DataFrame(arr, columns=cols)
    raise ValueError(f"Unsupported extension: {ext}")


def inspect_dataframe(df: pd.DataFrame) -> Dict[str, Any]:
    missing_counts = {col: int(df[col].isna().sum()) for col in df.columns}
    dtypes = {col: str(df[col].dtype) for col in df.columns}
    summary = {}
    for col in df.select_dtypes(include=[np.number]).columns:
        vals = df[col].dropna()
        summary[col] = {
            "min": round(float(vals.min()), 4) if len(vals) else None,
            "max": round(float(vals.max()), 4) if len(vals) else None,
            "mean": round(float(vals.mean()), 4) if len(vals) else None,
            "std": round(float(vals.std()), 4) if len(vals) > 1 else 0.0,
        }
    return {
        "n_rows": int(len(df)),
        "n_cols": int(df.shape[1]),
        "columns": list(df.columns),
        "dtypes": dtypes,
        "missing_counts": missing_counts,
        "numeric_summary": summary,
        "preview": df.head(15).fillna("").to_dict(orient="records"),
    }


def save_dataset_to_storage(
    name: str,
    track: str,
    df: pd.DataFrame,
    extra_meta: Dict[str, Any] | None = None,
) -> Tuple[str, str, str, Dict[str, Any]]:
    ds_id = f"ds_{uuid4().hex[:10]}"
    csv_path = DATASET_DIR / f"{ds_id}.csv"
    df.to_csv(csv_path, index=False)
    checksum = hashlib.sha256(csv_path.read_bytes()).hexdigest()
    meta = inspect_dataframe(df)
    if extra_meta:
        meta.update(extra_meta)
    return ds_id, str(csv_path), checksum, meta


def create_preset_dataset(preset: str, noise_level: float = 0.02, seed: int = 42) -> Tuple[str, str, str, str, str, Dict[str, Any]]:
    if preset == "A02_polynomial":
        b = generate_algebraic_dataset("A02", sample_count=200, noise_level=noise_level, n_dummy_vars=1, seed=seed)
        df = b["df"].drop(columns=["y_clean"])
        ds_id, path, checksum, meta = save_dataset_to_storage(
            "A02_Polynomial_Demo",
            "algebraic",
            df,
            {"source": "synthetic", "ground_truth_available": True, "ground_truth": b["spec"].sympy_str},
        )
        return ds_id, "A02_Polynomial_Demo", "algebraic", path, checksum, meta

    b = generate_ode_dataset("O03", n_trajectories=3, n_points=200, noise_level=noise_level, seed=seed)
    df = b["df"][["trajectory_id", "time", "x", "v"]].copy()
    ds_id, path, checksum, meta = save_dataset_to_storage(
        "O03_Harmonic_Oscillator_Demo",
        "ode",
        df,
        {"source": "synthetic", "ground_truth_available": True, "ground_truth": "dx/dt = v; dv/dt = -4*x"},
    )
    return ds_id, "O03_Harmonic_Oscillator_Demo", "ode", path, checksum, meta
