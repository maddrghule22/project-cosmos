"""Structural recovery metrics."""

from typing import Dict, Tuple
from cosmos.equations.normalization import compare_equations, compare_equations_numeric


def evaluate_structural_recovery(
    discovered: str,
    ground_truth: str,
    domain: Dict[str, Tuple[float, float]] | None = None,
) -> Dict[str, bool]:
    """Evaluate both exact symbolic recovery and tolerant numeric equivalence."""
    exact = compare_equations(discovered, ground_truth)
    numeric = exact or (compare_equations_numeric(discovered, ground_truth, domain) if domain else False)
    return {"exact_symbolic": exact, "numeric_equivalent": numeric}
