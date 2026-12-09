"""Input-domain coverage analysis for algebraic datasets."""

from pathlib import Path
from typing import Dict, List
import numpy as np
import pandas as pd


def compute_domain_coverage(data_root: str | Path = "data/synthetic/algebraic", n_bins: int = 20) -> pd.DataFrame:
    """Measure min/max coverage, bin occupancy, empty bins, and uniformity."""
    root = Path(data_root)
    rows: List[Dict] = []
    for ds_dir in sorted(root.iterdir()):
        if not ds_dir.is_dir():
            continue
        df = pd.read_csv(ds_dir / "observations.csv")
        feature_cols = [c for c in df.columns if c not in ("y", "y_clean") and not c.startswith("dummy_")]
        for col in feature_cols:
            vals = df[col].dropna().to_numpy(dtype=float)
            hist, edges = np.histogram(vals, bins=n_bins)
            empty_bins = int(np.sum(hist == 0))
            min_bin = int(np.min(hist))
            max_bin = int(np.max(hist))
            expected = len(vals) / n_bins
            cv_bin = float(np.std(hist) / expected) if expected > 0 else 0.0
            rows.append({
                "dataset_id": ds_dir.name,
                "variable": col,
                "min": float(np.min(vals)),
                "max": float(np.max(vals)),
                "span": float(np.max(vals) - np.min(vals)),
                "empty_bins": empty_bins,
                "min_bin_count": min_bin,
                "max_bin_count": max_bin,
                "bin_cv": round(cv_bin, 4),
            })
    return pd.DataFrame(rows)
