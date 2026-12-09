"""Noise-robustness evaluation metrics for PROJECT COSMOS."""

from typing import Dict
import numpy as np


def calculate_noise_robustness(
    ground_truth: np.ndarray,
    discovered: np.ndarray,
    tolerance: float = 1e-8,
) -> Dict[str, object]:
    ground_truth = np.asarray(ground_truth, dtype=float)
    discovered = np.asarray(discovered, dtype=float)
    if ground_truth.shape != discovered.shape:
        raise ValueError("Arrays must have equal shapes")
    errors = discovered - ground_truth
    rmse = float(np.sqrt(np.mean(errors ** 2)))
    mae = float(np.mean(np.abs(errors)))
    relative_rmse = float(rmse / (np.std(ground_truth) + 1e-12))
    return {
        "rmse": rmse,
        "mae": mae,
        "relative_rmse": relative_rmse,
        "within_tolerance": bool(np.all(np.abs(errors) <= tolerance)),
    }


def robustness_degradation(metric_noisy: float, metric_clean: float, higher_is_better: bool = False) -> float:
    """Compute D(rho): positive values indicate degradation."""
    if higher_is_better:
        return float(metric_clean - metric_noisy)
    return float(metric_noisy - metric_clean)
