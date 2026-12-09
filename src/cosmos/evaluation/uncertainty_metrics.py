"""Combined uncertainty evaluation metrics."""

from typing import Dict
import numpy as np


def ood_uncertainty_ratio(id_disagreement: np.ndarray, ood_disagreement: np.ndarray) -> float:
    """Measure how strongly ensemble disagreement increases on OOD inputs."""
    id_mean = max(float(np.mean(id_disagreement)), 1e-12)
    ood_mean = float(np.mean(ood_disagreement))
    return round(ood_mean / id_mean, 4)
