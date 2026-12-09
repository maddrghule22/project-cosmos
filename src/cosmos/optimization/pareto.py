"""Pareto-frontier extraction and knee selection."""

from typing import Dict, List
import numpy as np


def pareto_frontier(candidates: List[Dict]) -> List[Dict]:
    """Extract non-dominated candidates minimizing validation_error and complexity."""
    frontier = []
    for candidate in candidates:
        dominated = False
        for other in candidates:
            if other is candidate:
                continue
            no_worse = (
                other["validation_error"] <= candidate["validation_error"]
                and other["complexity"] <= candidate["complexity"]
            )
            strictly_better = (
                other["validation_error"] < candidate["validation_error"]
                or other["complexity"] < candidate["complexity"]
            )
            if no_worse and strictly_better:
                dominated = True
                break
        if not dominated:
            frontier.append(candidate)
    return sorted(frontier, key=lambda item: (item["complexity"], item["validation_error"]))


def select_pareto_knee(candidates: List[Dict]) -> Dict:
    """Select the Pareto-optimal candidate closest to the normalized utopia point (0, 0)."""
    pf = pareto_frontier(candidates)
    if len(pf) == 1:
        return pf[0]
    errs = np.array([c["validation_error"] for c in pf], dtype=float)
    comps = np.array([c["complexity"] for c in pf], dtype=float)
    e_norm = (errs - errs.min()) / (errs.max() - errs.min() + 1e-12)
    c_norm = (comps - comps.min()) / (comps.max() - comps.min() + 1e-12)
    dists = np.sqrt(e_norm**2 + c_norm**2)
    return pf[int(np.argmin(dists))]
