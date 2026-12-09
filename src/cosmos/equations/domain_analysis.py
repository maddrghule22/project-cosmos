"""Domain analysis helpers for singularities and denominator conditions."""

from typing import Dict
import sympy as sp
from sympy.calculus.util import continuous_domain


def inspect_real_domain(expression: str | sp.Expr, variable: str = "x") -> Dict[str, str]:
    """Return continuous real domain and denominator expressions."""
    x = sp.Symbol(variable, real=True)
    expr = sp.sympify(expression, locals={variable: x}).subs(sp.Symbol(variable), x)
    _, denom = sp.fraction(expr)
    return {
        "expression": str(expr),
        "continuous_domain": str(continuous_domain(expr, x, sp.S.Reals)),
        "denominator": str(denom),
    }
