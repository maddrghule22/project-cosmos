"""SymPy equation normalization and equivalence checking."""

from typing import Dict, Tuple
import numpy as np
import sympy as sp


def normalize_expression(expression: str | sp.Expr) -> sp.Expr:
    """Parse, factor, expand, and simplify a symbolic expression."""
    expr = sp.sympify(expression)
    return sp.simplify(sp.expand(sp.factor(expr)))


def normalize_equation(expression: str | sp.Expr) -> sp.Expr:
    """Alias for normalize_expression (Phase 12 compatibility)."""
    return normalize_expression(expression)


def are_symbolically_equivalent(expression_a: str | sp.Expr, expression_b: str | sp.Expr) -> bool:
    """Check symbolic equivalence via SymPy simplification of (a - b)."""
    try:
        a = sp.sympify(expression_a)
        b = sp.sympify(expression_b)
        return sp.simplify(a - b) == 0
    except Exception:
        return False


def compare_equations(discovered: str | sp.Expr, ground_truth: str | sp.Expr) -> bool:
    """Exact symbolic equivalence check (Phase 12 compatibility)."""
    return are_symbolically_equivalent(discovered, ground_truth)


def compare_equations_numeric(
    discovered: str | sp.Expr,
    ground_truth: str | sp.Expr,
    domain: Dict[str, Tuple[float, float]],
    rtol: float = 1e-3,
    atol: float = 1e-4,
    n_points: int = 200,
    seed: int = 42,
) -> bool:
    """Domain-aware numerical equivalence check for floating-point symbolic fits."""
    try:
        e_disc = sp.sympify(discovered)
        e_true = sp.sympify(ground_truth)
        vars_sorted = sorted(domain.keys())
        syms = [sp.Symbol(v) for v in vars_sorted]
        f_disc = sp.lambdify(syms, e_disc, modules="numpy")
        f_true = sp.lambdify(syms, e_true, modules="numpy")

        rng = np.random.default_rng(seed)
        args = [rng.uniform(domain[v][0], domain[v][1], size=n_points) for v in vars_list_from(vars_sorted)]
        y_d = np.broadcast_to(np.asarray(f_disc(*args), dtype=float), (n_points,))
        y_t = np.broadcast_to(np.asarray(f_true(*args), dtype=float), (n_points,))
        if not (np.isfinite(y_d).all() and np.isfinite(y_t).all()):
            return False
        return bool(np.allclose(y_d, y_t, rtol=rtol, atol=atol))
    except Exception:
        return False


def vars_list_from(vars_sorted):
    return vars_sorted
