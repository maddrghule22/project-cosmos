"""Missing observation models for PROJECT COSMOS."""

from typing import Tuple
import numpy as np


def apply_random_missingness(
    values: np.ndarray,
    missing_fraction: float,
    seed: int = 42,
) -> Tuple[np.ndarray, np.ndarray]:
    """Randomly mask observations independently (MCAR); returns (observed, observed_mask)."""
    arr = np.asarray(values, dtype=float).copy()
    if not (0.0 <= missing_fraction < 1.0):
        raise ValueError("Invalid missing fraction; must be in [0.0, 1.0)")
    if missing_fraction == 0.0:
        return arr, np.ones(arr.shape, dtype=bool)
    rng = np.random.default_rng(seed)
    mask = rng.random(arr.shape) >= missing_fraction
    observed = arr.copy()
    observed[~mask] = np.nan
    return observed, mask


def apply_block_missingness(
    values: np.ndarray,
    missing_fraction: float,
    block_length: int = 10,
    seed: int = 42,
) -> Tuple[np.ndarray, np.ndarray]:
    """Remove contiguous blocks of observations; returns (observed, observed_mask)."""
    arr = np.asarray(values, dtype=float).copy()
    if not (0.0 <= missing_fraction < 1.0):
        raise ValueError("Invalid missing fraction; must be in [0.0, 1.0)")
    if missing_fraction == 0.0:
        return arr, np.ones(arr.shape, dtype=bool)
    n = arr.shape[0]
    target_missing = int(round(n * missing_fraction))
    rng = np.random.default_rng(seed)
    mask = np.ones(arr.shape, dtype=bool)
    removed = 0
    attempts = 0
    while removed < target_missing and attempts < n * 2:
        start = int(rng.integers(0, max(1, n - block_length + 1)))
        end = min(n, start + block_length)
        mask[start:end] = False
        removed = int(np.sum(~mask)) if arr.ndim == 1 else int(np.sum(~mask[:, 0]))
        attempts += 1
    observed = arr.copy()
    observed[~mask] = np.nan
    return observed, mask


def apply_missingness(
    values: np.ndarray,
    missing_type: str = "random",
    missing_fraction: float = 0.0,
    seed: int = 42,
    block_length: int = 10,
) -> Tuple[np.ndarray, np.ndarray]:
    """Dispatch to random or block missingness."""
    if missing_type == "random":
        return apply_random_missingness(values, missing_fraction, seed=seed)
    if missing_type == "block":
        return apply_block_missingness(values, missing_fraction, block_length=block_length, seed=seed)
    raise ValueError(f"Unsupported missing_type: {missing_type}")
