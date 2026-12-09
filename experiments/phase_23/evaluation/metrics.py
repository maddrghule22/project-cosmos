"""Unified Phase 23 evaluation helpers."""

from typing import Dict
import numpy as np


def compute_coefficient_error(estimated: np.ndarray, true: np.ndarray, eps: float = 1e-8) -> float:
    est = np.asarray(estimated, dtype=float)
    tr = np.asarray(true, dtype=float)
    return float(np.linalg.norm(est - tr) / (np.linalg.norm(tr) + eps))
