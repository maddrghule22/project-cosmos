"""Variable dependency and irrelevant-variable correlation analysis."""

from typing import Dict, List
import numpy as np
import pandas as pd
from scipy.stats import spearmanr

from cosmos.generators import generate_algebraic_dataset


def analyze_variable_dependencies(
    dataset_id: str = "A06",
    n_dummy_vars: int = 5,
    seed: int = 42,
) -> pd.DataFrame:
    """Compute Pearson & Spearman correlations between all features (including dummies) and y."""
    bundle = generate_algebraic_dataset(
        dataset_id, sample_count=500, noise_level=0.05, n_dummy_vars=n_dummy_vars, seed=seed
    )
    df = bundle["df"]
    feature_cols = [c for c in df.columns if c not in ("y", "y_clean")]
    y = df["y"].to_numpy()
    rows: List[Dict] = []
    for col in feature_cols:
        x = df[col].to_numpy()
        pearson = float(np.corrcoef(x, y)[0, 1])
        spearman, pval = spearmanr(x, y)
        rows.append({
            "dataset_id": dataset_id,
            "variable": col,
            "is_dummy": col.startswith("dummy_"),
            "pearson_r": round(pearson, 4),
            "spearman_rho": round(float(spearman), 4),
            "spearman_pval": round(float(pval), 4),
        })
    return pd.DataFrame(rows)
