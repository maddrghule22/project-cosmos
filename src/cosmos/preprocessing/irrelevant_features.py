"""Independent irrelevant-feature generation for Phase 16."""

from typing import List, Tuple
import numpy as np


def add_irrelevant_features(
    X: np.ndarray,
    n_irrelevant: int = 10,
    seed: int = 42,
) -> Tuple[np.ndarray, List[int], List[int]]:
    """Append n_irrelevant standard-normal distractor columns to X."""
    X = np.asarray(X, dtype=float)
    if n_irrelevant == 0:
        return X.copy(), list(range(X.shape[1])), []
    rng = np.random.default_rng(seed)
    noise_features = rng.normal(0.0, 1.0, size=(X.shape[0], n_irrelevant))
    X_augmented = np.column_stack([X, noise_features])
    relevant_indices = list(range(X.shape[1]))
    irrelevant_indices = list(range(X.shape[1], X_augmented.shape[1]))
    return X_augmented, relevant_indices, irrelevant_indices
