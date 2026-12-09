"""Overfitting detection comparing in-domain and out-of-domain errors."""

from typing import Dict


def detect_overfitting(
    in_domain_rmse: float,
    ood_rmse: float,
    ratio_threshold: float = 5.0,
) -> Dict[str, object]:
    """Flag severe OOD degradation relative to in-domain error."""
    ratio = float(ood_rmse / max(in_domain_rmse, 1e-12))
    return {
        "in_domain_rmse": float(in_domain_rmse),
        "ood_rmse": float(ood_rmse),
        "ood_to_in_ratio": round(ratio, 4),
        "overfitting_detected": bool(ratio > ratio_threshold),
    }
