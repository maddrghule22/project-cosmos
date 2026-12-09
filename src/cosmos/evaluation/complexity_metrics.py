"""Complexity summary metrics across candidate equations."""

from typing import Dict, List
import numpy as np
from cosmos.equations.complexity import analyze_complexity


def summarize_candidate_complexities(expressions: List[str]) -> Dict[str, float]:
    """Compute mean/min/max node_count and operator_count across a set of expressions."""
    if not expressions:
        return {"mean_nodes": 0.0, "mean_ops": 0.0}
    stats = [analyze_complexity(e) for e in expressions]
    return {
        "mean_nodes": round(float(np.mean([s["node_count"] for s in stats])), 3),
        "mean_ops": round(float(np.mean([s["operator_count"] for s in stats])), 3),
        "mean_depth": round(float(np.mean([s["tree_depth"] for s in stats])), 3),
    }
