"""Unified scientific interpretation and validation pipeline."""

from typing import Any, Dict, Optional, Tuple
from cosmos.equations.analyzer import analyze_expression
from cosmos.equations.normalization import normalize_expression
from .dimensions import Dimension, check_dimensional_consistency
from .domains import validate_domain
from .constraints import validate_parameter_constraints


def interpret_and_validate_equation(
    equation_id: str,
    expression: str,
    domain: Optional[Dict[str, Tuple[float, float]]] = None,
    lhs_dim: Optional[Dimension] = None,
    var_dims: Optional[Dict[str, Dimension]] = None,
    parameters: Optional[Dict[str, float]] = None,
    constraints: Optional[Dict[str, str]] = None,
) -> Dict[str, Any]:
    """Produce a structured report keeping mathematical, dimensional, and physical validity separate."""
    analysis = analyze_expression(expression)
    normalized = str(normalize_expression(expression))

    domain_report = validate_domain(expression, domain) if domain is not None else {"domain_valid": None}
    dim_report = (
        check_dimensional_consistency(lhs_dim, expression, var_dims)
        if (lhs_dim is not None and var_dims is not None)
        else {"dimensionally_consistent": None}
    )
    constraint_report = (
        validate_parameter_constraints(parameters or {}, constraints)
        if constraints is not None
        else []
    )

    return {
        "equation_id": equation_id,
        "original_expression": expression,
        "normalized_expression": normalized,
        "structure": analysis,
        "mathematical_validity": domain_report,
        "dimensional_validity": {
            "consistent": dim_report.get("dimensionally_consistent"),
            "error": dim_report.get("error"),
        },
        "physical_plausibility": constraint_report,
    }
