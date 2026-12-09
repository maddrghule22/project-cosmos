"""Equilibrium stability analysis for scalar and multidimensional systems."""

from typing import Dict, List
import numpy as np
import sympy as sp


def scalar_equilibrium_analysis(
    expression: str | sp.Expr,
    variable: str | sp.Symbol,
    equilibrium: float | sp.Expr,
) -> Dict[str, object]:
    """Classify scalar equilibrium stability via f'(x*)."""
    var = sp.Symbol(variable, real=True) if isinstance(variable, str) else variable
    expr = sp.sympify(expression, locals={var.name: var})
    derivative = sp.diff(expr, var)
    slope = derivative.subs(var, equilibrium)
    if slope.is_negative:
        stability = "locally asymptotically stable"
    elif slope.is_positive:
        stability = "unstable"
    else:
        try:
            val = float(slope.evalf())
            if val < -1e-12:
                stability = "locally asymptotically stable"
            elif val > 1e-12:
                stability = "unstable"
            else:
                stability = "inconclusive from linearization"
        except Exception:
            stability = "inconclusive from linearization"
    return {
        "equilibrium": str(equilibrium),
        "derivative": str(derivative),
        "slope_at_equilibrium": str(slope),
        "stability": stability,
    }


def jacobian_stability_analysis(
    equations: List[str | sp.Expr],
    variables: List[str | sp.Symbol],
    equilibrium: Dict[str, float],
) -> Dict[str, object]:
    """Compute Jacobian eigenvalues at an equilibrium point."""
    syms = [sp.Symbol(v, real=True) if isinstance(v, str) else v for v in variables]
    exprs = [sp.sympify(e, locals={s.name: s for s in syms}) for e in equations]
    J = sp.Matrix(exprs).jacobian(syms)
    subs_map = {sp.Symbol(k, real=True): float(v) for k, v in equilibrium.items()}
    J_num = np.array(J.subs(subs_map).evalf(), dtype=float)
    eigvals = np.linalg.eigvals(J_num)
    max_real = float(np.max(np.real(eigvals)))
    if max_real < -1e-9:
        stability = "locally asymptotically stable"
    elif max_real > 1e-9:
        stability = "unstable"
    else:
        stability = "marginal / center"
    return {
        "eigenvalues": [complex(ev) for ev in eigvals],
        "max_real_part": max_real,
        "stability": stability,
    }
