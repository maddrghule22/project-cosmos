"""Mathematical domain validation for symbolic expressions."""

from typing import Dict, Tuple
import numpy as np
import sympy as sp


def validate_domain(
    expression: str | sp.Expr,
    domain: Dict[str, Tuple[float, float]],
    n_points: int = 500,
    seed: int = 42,
) -> Dict[str, object]:
    """Check whether expression evaluates finitely and real-valued across domain."""
    expr = sp.sympify(expression)
    vars_sorted = sorted(domain.keys())
    syms = [sp.Symbol(v) for v in vars_sorted]
    fn = sp.lambdify(syms, expr, modules="numpy")

    if len(vars_sorted) == 1:
        v = vars_sorted[0]
        pts = [np.linspace(domain[v][0], domain[v][1], n_points)]
    else:
        rng = np.random.default_rng(seed)
        pts = [rng.uniform(domain[v][0], domain[v][1], size=n_points) for v in vars_sorted]

    with np.errstate(divide="ignore", invalid="ignore", over="ignore"):
        vals = np.broadcast_to(np.asarray(fn(*pts)), (n_points,))

    is_real = np.isreal(vals)
    vals_real = np.real(vals).astype(float)
    is_finite = np.isfinite(vals_real) & is_real
    n_invalid = int(n_points - np.sum(is_finite))
    return {
        "domain_valid": bool(n_invalid == 0),
        "total_points": n_points,
        "valid_points": int(np.sum(is_finite)),
        "invalid_points": n_invalid,
    }
