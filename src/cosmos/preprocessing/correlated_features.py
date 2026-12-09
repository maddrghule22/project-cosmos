"""Correlated, noisy-proxy, and nonlinearly related irrelevant-feature generators."""

from typing import Tuple
import numpy as np


def add_correlated_redundant(
    X: np.ndarray,
    source_col: int = 0,
    n_copies: int = 2,
    noise_std: float = 0.05,
    seed: int = 42,
) -> np.ndarray:
    """Append near-duplicate correlated copies of a relevant feature."""
    X = np.asarray(X, dtype=float)
    rng = np.random.default_rng(seed)
    cols = [X[:, source_col] + rng.normal(0.0, noise_std, size=len(X)) for _ in range(n_copies)]
    return np.column_stack([X, *cols])


def add_noisy_proxy(
    X: np.ndarray,
    source_col: int = 0,
    proxy_noise_std: float = 0.25,
    seed: int = 42,
) -> np.ndarray:
    """Append a noisy proxy x_proxy = x_source + eps."""
    X = np.asarray(X, dtype=float)
    rng = np.random.default_rng(seed)
    proxy = X[:, source_col] + rng.normal(0.0, proxy_noise_std, size=len(X))
    return np.column_stack([X, proxy])


def add_nonlinear_irrelevant(
    X: np.ndarray,
    source_col: int = 0,
    seed: int = 42,
) -> np.ndarray:
    """Append nonlinear transformations of a relevant variable (misleading associations)."""
    X = np.asarray(X, dtype=float)
    rng = np.random.default_rng(seed)
    z_cos = np.cos(X[:, source_col]) + rng.normal(0.0, 0.05, size=len(X))
    z_abs = np.abs(X[:, source_col]) + rng.normal(0.0, 0.05, size=len(X))
    return np.column_stack([X, z_cos, z_abs])
