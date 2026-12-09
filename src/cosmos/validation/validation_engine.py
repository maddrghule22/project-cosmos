"""Two-stage physics-informed validation engine (Stage A hard gates + Stage B evidence scoring)."""

from typing import Dict, Optional, Tuple
import numpy as np

from .constraints import validate_parameter_constraints
from .dimensions import Dimension, check_equation_dimensions
from .domain import analyze_expression_domain, check_numerical_stability
from .stability import scalar_equilibrium_analysis
from .validation_report import ValidationReport


class PhysicsValidationEngine:
    """Evaluates candidate equations across dimensional, constraint, domain, stability, and conservation checks."""

    def validate_equation(
        self,
        rhs_expr: str,
        lhs_symbol: Optional[str] = None,
        symbol_dims: Optional[Dict[str, Dimension]] = None,
        parameters: Optional[Dict[str, float]] = None,
        parameter_constraints: Optional[Dict[str, Dict[str, float | bool]]] = None,
        domain_variable: Optional[str] = None,
        domain_range: Optional[Tuple[float, float]] = None,
        conservation_result: Optional[Dict[str, float | bool]] = None,
        stability_var: Optional[str] = None,
        equilibrium_point: Optional[float] = None,
        require_stable_eq: bool = False,
    ) -> ValidationReport:
        checks: Dict[str, object] = {}
        reasons: list[str] = []
        hard_fail = False
        warning = False

        # Stage A.1: Dimensional consistency
        s_d = 1.0
        if lhs_symbol is not None and symbol_dims is not None:
            dim_ok, dim_msg = check_equation_dimensions(lhs_symbol, rhs_expr, symbol_dims)
            checks["dimensional"] = {"passed": dim_ok, "message": dim_msg}
            if not dim_ok:
                hard_fail = True
                s_d = 0.0
                reasons.append(f"Dimensional contradiction: {dim_msg}")

        # Stage A.2: Parameter constraints
        s_c = 1.0
        if parameters is not None and parameter_constraints is not None:
            c_res = validate_parameter_constraints(parameters, parameter_constraints)
            checks["constraints"] = c_res
            if not c_res["all_valid"]:
                hard_fail = True
                s_c = 0.0
                reasons.append("Parameter constraint violated")

        # Stage A.3: Mathematical domain & numerical stability
        s_m = 1.0
        if domain_variable is not None and domain_range is not None:
            dom_res = analyze_expression_domain(rhs_expr, domain_variable, domain_range)
            num_res = check_numerical_stability(
                rhs_expr, domain_variable, domain_range, parameters=parameters
            )
            checks["domain"] = dom_res
            checks["numerical"] = num_res
            if not dom_res["fully_valid_on_domain"] or not num_res["numerically_stable"]:
                hard_fail = True
                s_m = 0.0
                reasons.append("Undefined domain or numerical instability on evaluation interval")

        # Stage B.1: Conservation / dissipation evidence
        s_s = 1.0
        if conservation_result is not None:
            checks["conservation"] = conservation_result
            if "conserved" in conservation_result and not conservation_result["conserved"]:
                warning = True
                s_s = 0.4
                reasons.append("Conservation law drift exceeds tolerance")
            elif "dissipative" in conservation_result and not conservation_result["dissipative"]:
                warning = True
                s_s = 0.4
                reasons.append("Expected energy dissipation violated")

        # Stage B.2: Equilibrium stability
        if stability_var is not None and equilibrium_point is not None:
            eq_res = scalar_equilibrium_analysis(rhs_expr, stability_var, equilibrium_point)
            checks["stability"] = eq_res
            if require_stable_eq and eq_res["stability"] == "unstable":
                warning = True
                s_s = min(s_s, 0.3)
                reasons.append("Equilibrium is unstable under expected stable dynamics")

        score = float(np.mean([s_d, s_c, s_m, s_s]))
        if hard_fail:
            status = "Fail"
        elif warning:
            status = "Warning"
        else:
            status = "Pass"

        return ValidationReport(
            equation=rhs_expr,
            status=status,
            hard_gates_passed=not hard_fail,
            score=round(score, 4),
            checks=checks,
            reasons=reasons,
        )
