"""Multi-seed reliability and structural stability estimation."""

from collections import Counter
from typing import Dict, List


def compute_multi_seed_stability(
    normalized_expressions: List[str],
    total_seeds: int,
) -> Dict[str, Dict[str, float | int]]:
    """Compute cross-seed recurrence frequency and stability score in [0, 1] per expression."""
    if total_seeds <= 0:
        raise ValueError("total_seeds must be positive")
    counts = Counter(normalized_expressions)
    out: Dict[str, Dict[str, float | int]] = {}
    for expr, count in counts.items():
        freq = min(1.0, float(count) / float(total_seeds))
        out[expr] = {
            "seed_count": int(count),
            "total_seeds": int(total_seeds),
            "stability_score": round(freq, 4),
        }
    return out
