"""Shared evaluation metrics for Phase 11 baselines."""

from typing import Dict, Iterable, Set
import numpy as np
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score


def evaluate_regression(y_true: np.ndarray, y_pred: np.ndarray) -> Dict[str, float]:
    """Compute MAE, RMSE, and R2 for regression predictions."""
    y_t = np.asarray(y_true, dtype=float)
    y_p = np.asarray(y_pred, dtype=float)
    return {
        "mae": float(mean_absolute_error(y_t, y_p)),
        "rmse": float(np.sqrt(mean_squared_error(y_t, y_p))),
        "r2": float(r2_score(y_t, y_p)),
    }


def evaluate_variable_selection(
    selected_vars: Iterable[str],
    true_vars: Iterable[str],
) -> Dict[str, float]:
    """Compute Precision, Recall, and F1 for variable/term selection."""
    sel: Set[str] = set(selected_vars)
    true: Set[str] = set(true_vars)
    tp = len(sel & true)
    precision = tp / len(sel) if sel else (1.0 if not true else 0.0)
    recall = tp / len(true) if true else 1.0
    f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) > 0 else 0.0
    return {
        "precision": round(float(precision), 4),
        "recall": round(float(recall), 4),
        "f1": round(float(f1), 4),
        "n_selected": len(sel),
    }
