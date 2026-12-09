"""Active domain expansion using candidate disagreement."""

from typing import Dict, List, Tuple
import numpy as np

from .candidate_disagreement import compute_candidate_disagreement


def propose_next_sample_point(
    expressions: List[str],
    search_range: Tuple[float, float] = (-5.0, 5.0),
    n_grid: int = 400,
    variable: str = "x",
) -> Dict[str, float]:
    """Propose the input location x* maximizing candidate prediction variance A(x)."""
    x_grid = np.linspace(search_range[0], search_range[1], n_grid)
    res = compute_candidate_disagreement(expressions, x_grid, variable=variable)
    disagreement = res["disagreement"]
    finite_mask = np.isfinite(disagreement)
    if not np.any(finite_mask):
        raise ValueError("No finite disagreement values found on search grid")
    masked = np.where(finite_mask, disagreement, -np.inf)
    idx = int(np.argmax(masked))
    return {
        "proposed_x": float(x_grid[idx]),
        "max_disagreement": float(disagreement[idx]),
        "mean_disagreement": float(np.mean(disagreement[finite_mask])),
    }
