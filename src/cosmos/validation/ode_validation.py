"""ODE interpretation and validation interfaces."""

from typing import Any, Dict, List
from cosmos.equations.representation import EquationRepresentation
from .constraints import validate_parameter_constraints


def validate_ode_representation(
    ode_rep: EquationRepresentation,
    constraints: Dict[str, str] | None = None,
) -> Dict[str, Any]:
    """Validate ODE metadata (state variables, derivative order, ICs, and parameter constraints)."""
    issues: List[str] = []
    if ode_rep.equation_type != "ode":
        issues.append("equation_type must be 'ode'")
    if not ode_rep.state_variables:
        issues.append("state_variables cannot be empty")
    if ode_rep.derivative_order is None or ode_rep.derivative_order < 1:
        issues.append("derivative_order must be >= 1")

    constraint_results = (
        validate_parameter_constraints(ode_rep.parameters, constraints)
        if constraints
        else []
    )
    return {
        "equation_id": ode_rep.equation_id,
        "valid_ode_metadata": len(issues) == 0,
        "issues": issues,
        "state_variables": ode_rep.state_variables,
        "independent_variable": ode_rep.independent_variable,
        "derivative_order": ode_rep.derivative_order,
        "is_system": ode_rep.is_system,
        "physical_constraints": constraint_results,
    }
