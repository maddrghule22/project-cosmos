"""Confidence-aware equation reporting."""

from typing import Any, Dict, List, Optional


def classify_evidence_status(
    structural_stability: float,
    n_plausible: int,
    validation_rmse: float,
    ood_rmse: Optional[float],
    physics_passed: bool = True,
) -> str:
    """Assign an evidence category without equating frequency with physical truth."""
    if not physics_passed or structural_stability < 0.4:
        return "insufficient_evidence"
    if n_plausible > 1 and structural_stability < 0.8:
        return "ambiguous"
    if structural_stability >= 0.8 and (ood_rmse is None or ood_rmse <= max(validation_rmse * 5.0, 0.2)):
        return "strongly_supported"
    return "provisionally_supported"


def build_confidence_report(
    equation: str,
    equation_type: str,
    coefficient_estimate: Dict[str, float],
    structural_stability: float,
    validation_rmse: float,
    ood_rmse: Optional[float],
    n_plausible: int = 1,
    physics_passed: bool = True,
    limitations: Optional[List[str]] = None,
) -> Dict[str, Any]:
    status = classify_evidence_status(
        structural_stability, n_plausible, validation_rmse, ood_rmse, physics_passed
    )
    return {
        "equation": equation,
        "equation_type": equation_type,
        "coefficient_estimate": coefficient_estimate,
        "structural_stability": round(float(structural_stability), 4),
        "validation_rmse": round(float(validation_rmse), 6),
        "ood_rmse": round(float(ood_rmse), 6) if ood_rmse is not None else None,
        "uncertainty_status": status,
        "limitations": limitations or ["Not tested on real experimental data"],
    }
