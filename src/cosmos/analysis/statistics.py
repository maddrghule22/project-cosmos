"""Basic statistical analysis for algebraic datasets."""

from pathlib import Path
from typing import Dict, List
import numpy as np
import pandas as pd


def compute_algebraic_statistics(data_root: str | Path = "data/synthetic/algebraic") -> pd.DataFrame:
    """Compute descriptive statistics, missingness, infinities, and duplicates for A01-A08."""
    root = Path(data_root)
    rows: List[Dict] = []
    for ds_dir in sorted(root.iterdir()):
        if not ds_dir.is_dir():
            continue
        df = pd.read_csv(ds_dir / "observations.csv")
        feature_cols = [c for c in df.columns if c not in ("y", "y_clean")]
        y = df["y"].to_numpy(dtype=float)
        rows.append({
            "dataset_id": ds_dir.name,
            "n_obs": len(df),
            "n_features": len(feature_cols),
            "y_min": float(np.nanmin(y)),
            "y_max": float(np.nanmax(y)),
            "y_mean": float(np.nanmean(y)),
            "y_median": float(np.nanmedian(y)),
            "y_std": float(np.nanstd(y)),
            "y_var": float(np.nanvar(y)),
            "y_q25": float(np.nanpercentile(y, 25)),
            "y_q75": float(np.nanpercentile(y, 75)),
            "missing_count": int(df.isna().sum().sum()),
            "inf_count": int(np.isinf(df.select_dtypes(include=[np.number]).to_numpy()).sum()),
            "duplicate_rows": int(df.duplicated().sum()),
        })
    return pd.DataFrame(rows)
