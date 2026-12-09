"""Input domain sampling utilities for PROJECT COSMOS."""

from typing import Dict, Tuple
import numpy as np


def sample_inputs(
    ranges: Dict[str, Tuple[float, float]],
    sample_count: int,
    method: str = "uniform",
    seed: int = 42,
) -> Dict[str, np.ndarray]:
    """Sample independent variables over configured domain ranges."""
    if sample_count <= 0:
        raise ValueError("sample_count must be positive")
    rng = np.random.default_rng(seed)
    out: Dict[str, np.ndarray] = {}
    for var, (low, high) in ranges.items():
        if high <= low:
            raise ValueError(f"Invalid range for {var}: [{low}, {high}]")
        if method == "uniform":
            out[var] = rng.uniform(low, high, size=sample_count)
        elif method == "grid":
            out[var] = np.linspace(low, high, sample_count)
        else:
            raise ValueError(f"Unsupported sampling method: {method}")
    return out
