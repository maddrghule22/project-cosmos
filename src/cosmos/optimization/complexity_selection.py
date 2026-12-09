"""Complexity-aware tolerance selection."""

from typing import Dict, List


def select_simplest_acceptable(candidates: List[Dict], tolerance: float = 0.05) -> Dict:
    """Select simplest candidate within (1 + tolerance) * best_validation_error."""
    if not candidates:
        raise ValueError("No candidates provided")
    best_error = min(item["validation_error"] for item in candidates)
    threshold = max(best_error, 1e-12) * (1.0 + tolerance)
    acceptable = [item for item in candidates if item["validation_error"] <= threshold]
    return min(acceptable, key=lambda item: (item["complexity"], item["validation_error"]))
