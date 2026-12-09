"""Controlled noise models for PROJECT COSMOS."""

import numpy as np


def add_gaussian_noise(
    values: np.ndarray,
    noise_level: float,
    seed: int = 42,
    abs_floor: float = 0.0,
) -> np.ndarray:
    """Add zero-mean Gaussian noise scaled by noise_level * std(values)."""
    if not (0.0 <= noise_level <= 1.0):
        raise ValueError("noise_level must be in [0.0, 1.0]")
    arr = np.asarray(values, dtype=float)
    if noise_level == 0.0:
        return arr.copy()
    rng = np.random.default_rng(seed)
    scale = max(float(np.std(arr)), abs_floor)
    noise = rng.normal(loc=0.0, scale=noise_level * scale, size=arr.shape)
    return arr + noise


def add_uniform_noise(
    values: np.ndarray,
    noise_level: float,
    seed: int = 42,
) -> np.ndarray:
    """Add zero-mean Uniform[-a, a] noise where a = noise_level * std(values) * sqrt(3)."""
    if not (0.0 <= noise_level <= 1.0):
        raise ValueError("noise_level must be in [0.0, 1.0]")
    arr = np.asarray(values, dtype=float)
    if noise_level == 0.0:
        return arr.copy()
    rng = np.random.default_rng(seed)
    a = noise_level * float(np.std(arr)) * np.sqrt(3.0)
    noise = rng.uniform(low=-a, high=a, size=arr.shape)
    return arr + noise


def add_relative_gaussian_noise(
    values: np.ndarray,
    noise_level: float,
    seed: int = 42,
    floor: float = 1e-3,
) -> np.ndarray:
    """Add multiplicative/relative Gaussian noise with a configurable floor near zero."""
    if not (0.0 <= noise_level <= 1.0):
        raise ValueError("noise_level must be in [0.0, 1.0]")
    arr = np.asarray(values, dtype=float)
    if noise_level == 0.0:
        return arr.copy()
    rng = np.random.default_rng(seed)
    mag = np.maximum(np.abs(arr), floor)
    eps = rng.normal(loc=0.0, scale=noise_level, size=arr.shape)
    return arr + eps * mag


def apply_noise(
    values: np.ndarray,
    noise_type: str = "gaussian",
    noise_level: float = 0.0,
    seed: int = 42,
) -> np.ndarray:
    """Dispatch to the configured noise model."""
    if noise_type == "gaussian":
        return add_gaussian_noise(values, noise_level=noise_level, seed=seed)
    if noise_type == "uniform":
        return add_uniform_noise(values, noise_level=noise_level, seed=seed)
    if noise_type == "relative_gaussian":
        return add_relative_gaussian_noise(values, noise_level=noise_level, seed=seed)
    raise ValueError(f"Unsupported noise_type: {noise_type}")
