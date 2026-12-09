"""Minimum Description Length (MDL) equation scoring and selection."""

from typing import Dict, List
import numpy as np


def compute_mdl_score(
    validation_mse: float,
    complexity: int,
    n_samples: int,
    bits_per_symbol: float = 4.0,
) -> float:
    """Compute L_MDL = L(E) + L(D|E) using Gaussian negative log-likelihood + code length."""
    mse = max(float(validation_mse), 1e-16)
    l_data = 0.5 * n_samples * np.log(mse)
    l_model = float(complexity) * bits_per_symbol
    return float(l_model + l_data)


def select_mdl_candidate(
    candidates: List[Dict],
    n_samples: int,
    bits_per_symbol: float = 4.0,
) -> Dict:
    """Select candidate minimizing MDL score."""
    if not candidates:
        raise ValueError("No candidates provided")
    scored = []
    for c in candidates:
        mdl = compute_mdl_score(c["validation_error"] ** 2, c["complexity"], n_samples, bits_per_symbol)
        scored.append((mdl, c))
    return min(scored, key=lambda item: item[0])[1]
