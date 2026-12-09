"""Candidate equation ensemble disagreement."""

from typing import Dict
import numpy as np


def evaluate_equation_ensemble(prediction_matrix: np.ndarray) -> Dict[str, np.ndarray]:
    """Compute ensemble mean and structural disagreement across (n_equations, n_samples)."""
    predictions = np.asarray(prediction_matrix, dtype=float)
    if predictions.ndim != 2:
        raise ValueError("Expected a 2D prediction matrix")
    if predictions.shape[0] < 2:
        raise ValueError("At least two equations are required")
    mean_prediction = predictions.mean(axis=0)
    disagreement = predictions.var(axis=0, ddof=1)
    return {
        "mean_prediction": mean_prediction,
        "structural_disagreement": disagreement,
        "std_prediction": np.sqrt(disagreement),
    }
