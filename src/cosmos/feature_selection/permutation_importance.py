"""Permutation-importance variable selector evaluated on validation data."""

from typing import List
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.inspection import permutation_importance

from .base import SelectionResult


def select_with_permutation_importance(
    X_train: np.ndarray,
    y_train: np.ndarray,
    X_val: np.ndarray,
    y_val: np.ndarray,
    feature_names: List[str],
    importance_threshold: float = 0.02,
    seed: int = 42,
) -> SelectionResult:
    """Fit RandomForest on train and measure permutation importance on validation data."""
    rf = RandomForestRegressor(n_estimators=80, max_depth=12, random_state=seed, n_jobs=-1)
    rf.fit(X_train, y_train)
    perm = permutation_importance(rf, X_val, y_val, n_repeats=10, random_state=seed, n_jobs=-1)
    scores = {name: round(float(val), 4) for name, val in zip(feature_names, perm.importances_mean)}
    selected = [name for name, val in scores.items() if val >= importance_threshold]
    return SelectionResult(
        method="permutation_importance",
        selected_variables=selected,
        scores=scores,
        metadata={"importance_threshold": importance_threshold},
    )
