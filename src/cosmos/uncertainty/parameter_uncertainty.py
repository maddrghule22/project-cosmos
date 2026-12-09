"""Parameter uncertainty summarization across repeated runs."""

from typing import Dict, Sequence
import numpy as np


def summarize_parameter_estimates(estimates: Sequence[float]) -> Dict[str, float]:
    """Compute sample mean, SD, and coefficient of variation across runs."""
    arr = np.asarray(estimates, dtype=float)
    if len(arr) == 0:
        raise ValueError("estimates cannot be empty")
    mean = float(np.mean(arr))
    std = float(np.std(arr, ddof=1)) if len(arr) > 1 else 0.0
    cv = float(std / max(abs(mean), 1e-12))
    return {"mean": mean, "std": std, "cv": cv, "n": len(arr)}
