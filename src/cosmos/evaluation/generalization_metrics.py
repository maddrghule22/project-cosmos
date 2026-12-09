"""Generalization metrics for in-domain vs out-of-distribution evaluation."""

from typing import Dict
import numpy as np


def rmse(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    """Compute root mean squared error, returning inf if non-finite."""
    y_true = np.asarray(y_true, dtype=float)
    y_pred = np.asarray(y_pred, dtype=float)
    if not (np.all(np.isfinite(y_true)) and np.all(np.isfinite(y_pred))):
        return float("inf")
    return float(np.sqrt(np.mean((y_true - y_pred) ** 2)))


def compute_generalization_metrics(
    y_train_true: np.ndarray,
    y_train_pred: np.ndarray,
    y_id_true: np.ndarray,
    y_id_pred: np.ndarray,
    y_ood_true: np.ndarray,
    y_ood_pred: np.ndarray,
    eps: float = 1e-8,
) -> Dict[str, float]:
    """Compute train, in-domain, OOD RMSE, generalization gap G, and ratio R_G."""
    train_err = rmse(y_train_true, y_train_pred)
    id_err = rmse(y_id_true, y_id_pred)
    ood_err = rmse(y_ood_true, y_ood_pred)
    gap = ood_err - id_err if np.isfinite(ood_err) and np.isfinite(id_err) else float("inf")
    ratio = ood_err / (id_err + eps) if np.isfinite(ood_err) and np.isfinite(id_err) else float("inf")
    return {
        "train_rmse": train_err,
        "id_rmse": id_err,
        "ood_rmse": ood_err,
        "generalization_gap": float(gap),
        "generalization_ratio": float(ratio),
    }
