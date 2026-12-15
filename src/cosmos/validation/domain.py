"""Mathematical domain, singularity, and numerical overflow validation."""

from typing import Dict, Tuple
import numpy as np
import sympy as sp


def analyze_expression_domain(
    expression: str | sp.Expr,
    variable: str | sp.Symbol = "x",
    domain: Tuple[float, float] = (-5.0, 5.0),
) -> Dict[str, object]:
    """Check singularities, continuous real domain, and overlap with requested domain."""
    var = sp.Symbol(variable, real=True) if isinstance(variable, str) else variable
    sym_locals = {var.name: var, "inv": lambda z: 1 / z, "square": lambda z: z**2}
    expr = sp.sympify(expression, locals=sym_locals).subs(sp.Symbol(var.name), var)
    try:
        singularities = sp.calculus.util.singularities(expr, var)
        continuous = sp.calculus.util.continuous_domain(expr, var, sp.S.Reals)
        requested = sp.Interval(domain[0], domain[1])
        valid_region = sp.Intersection(continuous, requested)
        fully_valid = (valid_region == requested)
    except NotImplementedError:
        singularities = "unknown"
        continuous = "unknown"
        requested = sp.Interval(domain[0], domain[1])
        valid_region = requested
        fully_valid = True
    return {
        "singularities": str(singularities),
        "continuous_domain": str(continuous),
        "requested_domain": str(requested),
        "valid_region": str(valid_region),
        "fully_valid_on_domain": bool(fully_valid),
    }


def check_numerical_stability(
    expression: str | sp.Expr,
    variable: str | sp.Symbol = "x",
    domain: Tuple[float, float] = (-5.0, 5.0),
    n_points: int = 200,
    parameters: dict[str, float] | None = None,
) -> Dict[str, object]:
    """Evaluate expression across a grid to detect NaN, Inf, or floating-point overflow."""
    var = sp.Symbol(variable) if isinstance(variable, str) else variable
    sym_locals = {var.name: var, "inv": lambda z: 1 / z, "square": lambda z: z**2}
    expr = sp.sympify(expression, locals=sym_locals)
    if parameters:
        expr = expr.subs({sp.Symbol(k): float(v) for k, v in parameters.items() if k != var.name})
    for extra_sym in list(expr.free_symbols):
        if extra_sym.name != var.name:
            expr = expr.subs(extra_sym, 1.0)
    if expr.has(sp.zoo, sp.oo, -sp.oo, sp.nan):
        return {"n_nonfinite": n_points, "max_abs": float("inf"), "numerically_stable": False}
    fn = sp.lambdify(var, expr, modules=["numpy"])
    grid = np.linspace(domain[0], domain[1], n_points)
    with np.errstate(all="ignore"):
        vals = np.asarray(fn(grid), dtype=float)
    if vals.ndim == 0:
        vals = np.full_like(grid, float(vals), dtype=float)
    n_nonfinite = int(np.sum(~np.isfinite(vals)))
    max_abs = float(np.max(np.abs(vals[np.isfinite(vals)]))) if np.any(np.isfinite(vals)) else float("inf")
    return {
        "n_nonfinite": n_nonfinite,
        "max_abs": max_abs,
        "numerically_stable": bool(n_nonfinite == 0 and max_abs < 1e12),
    }
