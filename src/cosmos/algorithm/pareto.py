"""Pareto-frontier extraction and knee selection for COSMOS candidates."""

from typing import Dict, List
import numpy as np


def compute_pareto_frontier(
    items: List[Dict],
    error_key: str = "validation_rmse",
    complexity_key: str = "complexity",
) -> List[Dict]:
    """Return non-dominated items minimizing validation error and expression complexity."""
    if not items:
        return []
    frontier = []
    for cand in items:
        dominated = False
        for other in items:
            if other is cand:
                continue
            no_worse = (
                other[error_key] <= cand[error_key]
                and other[complexity_key] <= cand[complexity_key]
            )
            strictly_better = (
                other[error_key] < cand[error_key]
                or other[complexity_key] < cand[complexity_key]
            )
            if no_worse and strictly_better:
                dominated = True
                break
        if not dominated:
            frontier.append(cand)
    return sorted(frontier, key=lambda item: (item[complexity_key], item[error_key]))


def select_pareto_knee(
    frontier: List[Dict],
    error_key: str = "validation_rmse",
    complexity_key: str = "complexity",
) -> Dict:
    """Select the Pareto-optimal candidate closest to the normalized utopia point."""
    if not frontier:
        raise ValueError("Pareto frontier is empty")
    if len(frontier) == 1:
        return frontier[0]
    errs = np.array([float(item[error_key]) for item in frontier], dtype=float)
    comps = np.array([float(item[complexity_key]) for item in frontier], dtype=float)
    e_norm = (errs - errs.min()) / (errs.max() - errs.min() + 1e-12)
    c_norm = (comps - comps.min()) / (comps.max() - comps.min() + 1e-12)
    dists = np.sqrt(e_norm**2 + c_norm**2)
    return frontier[int(np.argmin(dists))]
