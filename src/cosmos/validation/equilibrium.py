"""Equilibrium detection for scalar and vector autonomous ODEs."""

from typing import Dict, List
import sympy as sp


def find_equilibria(
    equations: List[str | sp.Expr],
    variables: List[str | sp.Symbol],
) -> List[Dict[str, object]]:
    """Solve f(x) = 0 symbolically for autonomous equilibrium states."""
    syms = [sp.Symbol(v) if isinstance(v, str) else v for v in variables]
    exprs = [sp.sympify(e, locals={s.name: s for s in syms}) for e in equations]
    sols = sp.solve(exprs, syms, dict=True)
    return [{str(k): str(v) for k, v in sol.items()} for sol in sols]
