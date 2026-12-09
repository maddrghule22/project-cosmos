"""Physical parameter constraint validation."""

from typing import Any, Dict


def validate_parameter_constraints(
    parameters: Dict[str, float],
    constraints: Dict[str, Dict[str, float | bool]],
) -> Dict[str, Any]:
    """Validate parameter values against model-assumption constraints."""
    results: Dict[str, Any] = {}
    all_valid = True
    for name, value in parameters.items():
        rule = constraints.get(name)
        if rule is None:
            results[name] = {"valid": None, "reason": "No constraint specified"}
            continue
        minimum = rule.get("minimum")
        maximum = rule.get("maximum")
        strict_min = bool(rule.get("strict_min", False))
        strict_max = bool(rule.get("strict_max", False))
        valid = True
        if minimum is not None:
            valid &= (value > minimum) if strict_min else (value >= minimum)
        if maximum is not None:
            valid &= (value < maximum) if strict_max else (value <= maximum)
        all_valid &= bool(valid)
        results[name] = {
            "valid": bool(valid),
            "value": float(value),
            "minimum": minimum,
            "maximum": maximum,
        }
    return {"all_valid": bool(all_valid), "details": results}
