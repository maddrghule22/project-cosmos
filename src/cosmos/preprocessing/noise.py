"""Controlled noise injection models (Gaussian, Uniform, Relative Gaussian, Outlier)."""

from typing import Optional
import numpy as np


def add_gaussian_noise(
    y: np.ndarray,
    noise_fraction: float,
    rng: Optional[np.random.Generator] = None,
) -> np.ndarray:
    y = np.asarray(y, dtype=float)
    if noise_fraction < 0:
        raise ValueError("Noise fraction cannot be negative")
    rng = rng if rng is not None else np.random.default_rng()
    scale = float(np.std(y))
    if scale == 0:
        return y.copy()
    noise = rng.normal(loc=0.0, scale=noise_fraction * scale, size=y.shape)
    return y + noise


def add_uniform_noise(
    y: np.ndarray,
    noise_fraction: float,
    rng: Optional[np.random.Generator] = None,
) -> np.ndarray:
    y = np.asarray(y, dtype=float)
    if noise_fraction < 0:
        raise ValueError("Noise fraction cannot be negative")
    rng = rng if rng is not None else np.random.default_rng()
    scale = float(np.std(y))
    if scale == 0:
        return y.copy()
    amplitude = noise_fraction * scale * np.sqrt(3.0)
    noise = rng.uniform(-amplitude, amplitude, size=y.shape)
    return y + noise


def add_relative_gaussian_noise(
    y: np.ndarray,
    relative_fraction: float,
    noise_floor: float = 0.0,
    rng: Optional[np.random.Generator] = None,
) -> np.ndarray:
    y = np.asarray(y, dtype=float)
    if relative_fraction < 0 or noise_floor < 0:
        raise ValueError("Noise parameters must be nonnegative")
    rng = rng if rng is not None else np.random.default_rng()
    scale = np.sqrt((relative_fraction * np.abs(y)) ** 2 + noise_floor ** 2)
    noise = rng.normal(loc=0.0, scale=scale, size=y.shape)
    return y + noise


def outlier_noise(
    y: np.ndarray,
    probability: float,
    magnitude: float,
    rng: Optional[np.random.Generator] = None,
) -> np.ndarray:
    """Inject extreme outlier errors with given probability and magnitude * std(y)."""
    y = np.asarray(y, dtype=float)
    if not (0.0 <= probability <= 1.0):
        raise ValueError("Outlier probability must be in [0, 1]")
    if magnitude < 0:
        raise ValueError("Outlier magnitude must be nonnegative")
    rng = rng if rng is not None else np.random.default_rng()
    result = y.copy()
    mask = rng.random(y.shape) < probability
    scale = float(np.std(y))
    if scale > 0 and np.any(mask):
        result[mask] += rng.normal(0.0, magnitude * scale, size=int(mask.sum()))
    return result


# Aliases matching alternate Phase 14 naming
gaussian_noise = add_gaussian_noise
uniform_noise = add_uniform_noise
relative_gaussian_noise = add_relative_gaussian_noise
