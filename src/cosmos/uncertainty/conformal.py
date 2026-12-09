"""Split conformal prediction intervals."""

from typing import Tuple
import numpy as np


def conformal_radius(
    y_calibration: np.ndarray,
    prediction_calibration: np.ndarray,
    alpha: float = 0.05,
) -> float:
    """Compute split-conformal residual quantile q."""
    residuals = np.abs(np.asarray(y_calibration, dtype=float) - np.asarray(prediction_calibration, dtype=float))
    n = len(residuals)
    if n == 0:
        raise ValueError("Calibration data cannot be empty")
    level = np.ceil((n + 1) * (1.0 - alpha)) / n
    level = min(float(level), 1.0)
    return float(np.quantile(residuals, level, method="higher"))


def prediction_interval(
    prediction: np.ndarray,
    radius: float,
) -> Tuple[np.ndarray, np.ndarray]:
    """Construct symmetric conformal prediction interval [y_hat - q, y_hat + q]."""
    pred = np.asarray(prediction, dtype=float)
    return pred - radius, pred + radius
