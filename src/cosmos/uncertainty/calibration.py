"""Empirical conformal calibration across nominal alpha levels."""

from typing import Dict, List, Sequence
import numpy as np

from .conformal import conformal_radius, prediction_interval


def calibration_curve_empirical(
    y_cal: np.ndarray,
    pred_cal: np.ndarray,
    y_test: np.ndarray,
    pred_test: np.ndarray,
    nominal_levels: Sequence[float] = (0.5, 0.7, 0.8, 0.9, 0.95),
) -> List[Dict[str, float]]:
    """Evaluate empirical coverage and interval width across nominal confidence levels."""
    rows = []
    y_t = np.asarray(y_test, dtype=float)
    for nom in nominal_levels:
        alpha = 1.0 - float(nom)
        q = conformal_radius(y_cal, pred_cal, alpha=alpha)
        lo, hi = prediction_interval(pred_test, q)
        cov = float(np.mean((y_t >= lo) & (y_t <= hi)))
        rows.append({
            "nominal_coverage": round(float(nom), 3),
            "empirical_coverage": round(cov, 4),
            "coverage_error": round(cov - float(nom), 4),
            "interval_width": round(2.0 * q, 5),
        })
    return rows
