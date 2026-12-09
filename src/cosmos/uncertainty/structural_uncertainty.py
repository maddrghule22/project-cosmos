"""Structural uncertainty and term-selection frequency analysis."""

from collections import Counter
from typing import Dict, List, Sequence


def compute_structural_ambiguity(
    validation_errors: Sequence[float],
    rel_tol: float = 0.25,
) -> Dict[str, object]:
    """Count how many distinct candidate equations explain the data within rel_tol of best error."""
    if not validation_errors:
        raise ValueError("validation_errors cannot be empty")
    best = min(validation_errors)
    thresh = max(best, 1e-6) * (1.0 + rel_tol)
    plausible = sum(1 for e in validation_errors if e <= thresh)
    return {
        "best_error": float(best),
        "n_plausible": int(plausible),
        "ambiguous": bool(plausible > 1),
    }


def term_selection_frequency(
    term_lists: List[List[str]],
) -> Dict[str, float]:
    """Compute selection frequency in [0, 1] for each symbolic term across runs."""
    n = len(term_lists)
    if n == 0:
        return {}
    counts: Counter[str] = Counter()
    for terms in term_lists:
        for t in set(terms):
            counts[t] += 1
    return {term: round(cnt / n, 4) for term, cnt in counts.items()}
