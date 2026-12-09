"""Domain-aware symbolic equivalence checking."""

from typing import Dict
import sympy as sp
from sympy.calculus.util import continuous_domain


def check_equivalence_with_domain(
    expr_a: str | sp.Expr,
    expr_b: str | sp.Expr,
    variable: str = "x",
) -> Dict[str, object]:
    """Check symbolic equivalence and whether real domains match (catching cancelled singularities)."""
    x = sp.Symbol(variable, real=True)
    a = sp.sympify(expr_a, locals={variable: x}).subs(sp.Symbol(variable), x)
    b = sp.sympify(expr_b, locals={variable: x}).subs(sp.Symbol(variable), x)
    sym_eq = sp.simplify(a - b) == 0
    dom_a = continuous_domain(a, x, sp.S.Reals)
    dom_b = continuous_domain(b, x, sp.S.Reals)
    same_domain = (dom_a == dom_b)
    return {
        "symbolically_equivalent": bool(sym_eq),
        "same_real_domain": bool(same_domain),
        "strictly_equivalent": bool(sym_eq and same_domain),
        "domain_a": str(dom_a),
        "domain_b": str(dom_b),
    }
