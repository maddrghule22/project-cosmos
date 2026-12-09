"""Predictive uncertainty combining ensemble disagreement and conformal intervals."""

from typing import Dict
import numpy as np

from .conformal import conformal_radius, prediction_interval
from .equation_ensemble import evaluate_equation_ensemble


def compute_predictive_uncertainty(
    prediction_matrix_cal: np.ndarray,
    y_cal: np.ndarray,
    prediction_matrix_test: np.ndarray,
    alpha: float = 0.05,
) -> Dict[str, np.ndarray | float]:
    """Compute ensemble mean, structural disagreement, and split-conformal intervals."""
    ens_cal = evaluate_equation_ensemble(prediction_matrix_cal)
    ens_test = evaluate_equation_ensemble(prediction_matrix_test)
    q = conformal_radius(y_cal, ens_cal["mean_prediction"], alpha=alpha)
    lower, upper = prediction_interval(ens_test["mean_prediction"], q)
    return {
        "mean_prediction": ens_test["mean_prediction"],
        "structural_disagreement": ens_test["structural_disagreement"],
        "conformal_radius": q,
        "lower": lower,
        "upper": upper,
    }
