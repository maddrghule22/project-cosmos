"""Mutual information screening selector."""

from typing import List
import numpy as np
from sklearn.feature_selection import mutual_info_regression

from .base import SelectionResult


def select_with_mutual_information(
    X_train: np.ndarray,
    y_train: np.ndarray,
    feature_names: List[str],
    mi_threshold: float = 0.05,
    seed: int = 42,
) -> SelectionResult:
    """Screen variables using mutual information (detects nonlinear associations)."""
    mi = mutual_info_regression(X_train, y_train, random_state=seed)
    scores = {name: round(float(val), 4) for name, val in zip(feature_names, mi)}
    selected = [name for name, val in scores.items() if val >= mi_threshold]
    return SelectionResult(
        method="mutual_information",
        selected_variables=selected,
        scores=scores,
        metadata={"mi_threshold": mi_threshold},
    )
