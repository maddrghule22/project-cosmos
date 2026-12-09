"""Missing-data patterns and mechanisms (MCAR, MAR, MNAR, Block, Variable, Trajectory)."""

from typing import Optional, Tuple
import numpy as np


def _validate_fraction(missing_fraction: float) -> None:
    if not (0.0 <= missing_fraction < 1.0):
        raise ValueError("missing_fraction must be in [0.0, 1.0)")


def random_missingness(
    X: np.ndarray,
    missing_fraction: float,
    rng: Optional[np.random.Generator] = None,
) -> Tuple[np.ndarray, np.ndarray]:
    """MCAR: Remove observations independently with Bernoulli(missing_fraction)."""
    _validate_fraction(missing_fraction)
    X = np.asarray(X, dtype=float)
    rng = rng if rng is not None else np.random.default_rng()
    mask = rng.random(X.shape) < missing_fraction
    result = X.copy()
    result[mask] = np.nan
    return result, mask


def block_missingness(
    X: np.ndarray,
    missing_fraction: float,
    rng: Optional[np.random.Generator] = None,
) -> Tuple[np.ndarray, np.ndarray]:
    """Remove a contiguous block of observations simulating sensor outage."""
    _validate_fraction(missing_fraction)
    X = np.asarray(X, dtype=float)
    result = X.copy()
    n = len(X)
    mask = np.zeros(X.shape, dtype=bool)
    if missing_fraction == 0.0 or n == 0:
        return result, mask
    rng = rng if rng is not None else np.random.default_rng()
    block_size = max(1, int(round(n * missing_fraction)))
    start = int(rng.integers(0, max(1, n - block_size + 1)))
    mask[start:start + block_size] = True
    result[mask] = np.nan
    return result, mask


def variable_missingness(
    X: np.ndarray,
    column: int,
    missing_fraction: float,
    rng: Optional[np.random.Generator] = None,
) -> Tuple[np.ndarray, np.ndarray]:
    """Remove observations from a single column while keeping other columns intact."""
    _validate_fraction(missing_fraction)
    X = np.asarray(X, dtype=float)
    if X.ndim != 2 or not (0 <= column < X.shape[1]):
        raise ValueError("X must be 2D and column must be valid")
    result = X.copy()
    n = len(X)
    mask = np.zeros(X.shape, dtype=bool)
    if missing_fraction == 0.0:
        return result, mask
    rng = rng if rng is not None else np.random.default_rng()
    n_miss = int(round(n * missing_fraction))
    missing_indices = rng.choice(n, size=n_miss, replace=False)
    mask[missing_indices, column] = True
    result[mask] = np.nan
    return result, mask


def trajectory_missingness(
    X: np.ndarray,
    start: int,
    end: int,
) -> Tuple[np.ndarray, np.ndarray]:
    """Remove a continuous [start:end] segment from an ODE trajectory."""
    X = np.asarray(X, dtype=float)
    if start < 0 or end > len(X) or start >= end:
        raise ValueError("Invalid trajectory missingness bounds")
    result = X.copy()
    mask = np.zeros(X.shape, dtype=bool)
    mask[start:end] = True
    result[mask] = np.nan
    return result, mask


def mar_missingness(
    target: np.ndarray,
    driver: np.ndarray,
    missing_fraction: float,
    rng: Optional[np.random.Generator] = None,
) -> Tuple[np.ndarray, np.ndarray]:
    """MAR: Missingness probability increases when observed driver variable is high."""
    _validate_fraction(missing_fraction)
    target = np.asarray(target, dtype=float)
    driver = np.asarray(driver, dtype=float)
    rng = rng if rng is not None else np.random.default_rng()
    if missing_fraction == 0.0:
        return target.copy(), np.zeros(target.shape, dtype=bool)
    # Score higher driver values with higher missing probability, calibrated to target fraction
    ranks = np.argsort(np.argsort(driver)) / max(1, len(driver) - 1)
    probs = np.clip(missing_fraction * (0.3 + 1.4 * ranks), 0.0, 0.95)
    mask = rng.random(target.shape) < probs
    result = target.copy()
    result[mask] = np.nan
    return result, mask


def mnar_missingness(
    values: np.ndarray,
    missing_fraction: float,
) -> Tuple[np.ndarray, np.ndarray]:
    """MNAR: Top missing_fraction largest values are censored (sensor saturation)."""
    _validate_fraction(missing_fraction)
    values = np.asarray(values, dtype=float)
    if missing_fraction == 0.0:
        return values.copy(), np.zeros(values.shape, dtype=bool)
    thresh = float(np.quantile(values, 1.0 - missing_fraction))
    mask = values >= thresh
    result = values.copy()
    result[mask] = np.nan
    return result, mask
