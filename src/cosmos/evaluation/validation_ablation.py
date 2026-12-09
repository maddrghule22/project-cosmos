"""Validation ablation configurations (B0-B6)."""

from typing import Dict, List
import time

from cosmos.validation.dimensions import Dimension
from cosmos.validation.validation_engine import PhysicsValidationEngine


ABLATION_CONFIGS: List[str] = [
    "B0_baseline",
    "B1_dimensional",
    "B2_constraints",
    "B3_conservation",
    "B4_stability",
    "B5_domain",
    "B6_combined",
]


def evaluate_candidate_with_ablation(
    config_name: str,
    rhs_expr: str,
    lhs_symbol: str,
    symbol_dims: Dict[str, Dimension],
    parameters: Dict[str, float],
    parameter_constraints: Dict[str, Dict[str, float | bool]],
    domain_variable: str,
    domain_range: tuple[float, float],
    conservation_result: Dict[str, float | bool],
    stability_var: str,
    equilibrium_point: float,
    require_stable_eq: bool = False,
) -> Dict[str, object]:
    """Run one ablation configuration (B0-B6) and measure decision + overhead."""
    t0 = time.perf_counter()
    engine = PhysicsValidationEngine()

    if config_name == "B0_baseline":
        return {"accepted": True, "status": "Pass", "score": 1.0, "overhead_ms": 0.0}

    use_dim = config_name in ("B1_dimensional", "B6_combined")
    use_con = config_name in ("B2_constraints", "B6_combined")
    use_cons = config_name in ("B3_conservation", "B6_combined")
    use_stab = config_name in ("B4_stability", "B6_combined")
    use_dom = config_name in ("B5_domain", "B6_combined")

    report = engine.validate_equation(
        rhs_expr=rhs_expr,
        lhs_symbol=lhs_symbol if use_dim else None,
        symbol_dims=symbol_dims if use_dim else None,
        parameters=parameters if use_con else None,
        parameter_constraints=parameter_constraints if use_con else None,
        domain_variable=domain_variable if use_dom else None,
        domain_range=domain_range if use_dom else None,
        conservation_result=conservation_result if use_cons else None,
        stability_var=stability_var if use_stab else None,
        equilibrium_point=equilibrium_point if use_stab else None,
        require_stable_eq=require_stable_eq,
    )
    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    accepted = report.hard_gates_passed and (
        not (use_cons and report.status == "Warning")
    )
    return {
        "accepted": bool(accepted),
        "status": report.status,
        "score": report.score,
        "overhead_ms": round(elapsed_ms, 4),
    }
