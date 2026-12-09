"""Conformal interval coverage and width metrics."""

from typing import Dict
import numpy as np


def evaluate_interval_coverage(
    y_true: np.ndarray,
    lower: np.ndarray,
    upper: np.ndarray,
    nominal: float = 0.95,
) -> Dict[str, float]:
    y = np.asarray(y_true, dtype=float)
    lo = np.asarray(lower, dtype=float)
    hi = np.asarray(upper, dtype=float)
    cov = float(np.mean((y >= lo) & (y <= hi)))
    width = float(np.mean(hi - lo))
    return {
        "nominal_coverage": nominal,
        "empirical_coverage": round(cov, 4),
        "coverage_error": round(cov - nominal, 4),
        "mean_interval_width": round(width, 5),
    }
