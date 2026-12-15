"""Physical parameter constraint validation."""

from typing import Any, Dict, List


_STR_RULES = {
    "positive": lambda v: v > 0.0,
    "non_negative": lambda v: v >= 0.0,
    "nonnegative": lambda v: v >= 0.0,
    "negative": lambda v: v < 0.0,
    "non_positive": lambda v: v <= 0.0,
    "nonzero": lambda v: v != 0.0,
}


def validate_parameter_constraints(
    parameters: Dict[str, float],
    constraints: Dict[str, Dict[str, float | bool] | str],
) -> Dict[str, Any] | List[Dict[str, Any]]:
    """Validate parameter values against dict bounds or legacy string constraints."""
    if any(isinstance(v, str) for v in constraints.values()):
        records: List[Dict[str, Any]] = []
        all_keys = list(dict.fromkeys([*parameters.keys(), *constraints.keys()]))
        for name in all_keys:
            rule = constraints.get(name)
            if name not in parameters:
                records.append({"parameter": name, "status": "unknown", "rule": rule})
                continue
            val = float(parameters[name])
            if isinstance(rule, str):
                fn = _STR_RULES.get(rule.strip().lower())
                passed = bool(fn(val)) if fn is not None else True
                records.append({
                    "parameter": name,
                    "value": val,
                    "rule": rule,
                    "status": "passed" if passed else "failed",
                })
            else:
                records.append({"parameter": name, "value": val, "rule": rule, "status": "passed"})
        return records

    results: Dict[str, Any] = {}
    all_valid = True
    for name, value in parameters.items():
        rule = constraints.get(name)
        if rule is None or not isinstance(rule, dict):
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
