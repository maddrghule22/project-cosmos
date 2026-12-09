"""Variable-selection stability across repeated random seeds."""

from collections import Counter
from typing import Dict, Iterable, List, Set
import numpy as np


def compute_selection_stability(selected_sets: List[Iterable[str]]) -> Dict[str, object]:
    """Compute mean pairwise Jaccard similarity and per-variable selection frequencies."""
    sets: List[Set[str]] = [set(s) for s in selected_sets]
    n = len(sets)
    if n < 2:
        return {"mean_jaccard": 1.0 if n == 1 else 0.0, "freq": {}}

    jaccards = []
    for i in range(n):
        for j in range(i + 1, n):
            union = len(sets[i] | sets[j])
            inter = len(sets[i] & sets[j])
            jaccards.append(inter / union if union > 0 else 1.0)

    counts = Counter(v for s in sets for v in s)
    freq = {k: round(v / n, 4) for k, v in counts.items()}
    return {
        "mean_jaccard": round(float(np.mean(jaccards)), 4),
        "freq": freq,
    }
