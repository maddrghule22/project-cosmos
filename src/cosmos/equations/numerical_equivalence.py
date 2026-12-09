"""Numerical equivalence testing over sampled 1D or multivariable domains."""

from typing import Dict, List, Optional, Tuple
import numpy as np
import sympy as sp


def numerical_equivalence(
    expression_a: str | sp.Expr,
    expression_b: str | sp.Expr,
    variable: str | List[str] = "x",
    lower: float = -5.0,
    upper: float = 5.0,
    samples: int = 1000,
    tolerance: float = 1e-8,
    domain: Optional[Dict[str, Tuple[float, float]]] = None,
    seed: int = 42,
) -> Dict[str, object]:
    """Test numerical agreement between two expressions over a sampled domain."""
    expr_a = sp.sympify(expression_a)
    expr_b = sp.sympify(expression_b)

    if domain is not None:
        vars_list = sorted(domain.keys())
        syms = [sp.Symbol(v) for v in vars_list]
        rng = np.random.default_rng(seed)
        pts = [rng.uniform(domain[v][0], domain[v][1], size=samples) for v in vars_list]
    elif isinstance(variable, (list, tuple)):
        vars_list = list(variable)
        syms = [sp.Symbol(v) for v in vars_list]
        rng = np.random.default_rng(seed)
        pts = [rng.uniform(lower, upper, size=samples) for _ in vars_list]
    else:
        syms = [sp.Symbol(variable)]
        pts = [np.linspace(lower, upper, samples)]

    fn_a = sp.lambdify(syms, expr_a, modules="numpy")
    fn_b = sp.lambdify(syms, expr_b, modules="numpy")

    with np.errstate(divide="ignore", invalid="ignore", over="ignore"):
        val_a = np.broadcast_to(np.asarray(fn_a(*pts), dtype=float), (samples,))
        val_b = np.broadcast_to(np.asarray(fn_b(*pts), dtype=float), (samples,))

    valid = np.isfinite(val_a) & np.isfinite(val_b)
    if not np.any(valid):
        return {
            "equivalent_on_sampled_domain": False,
            "valid_samples": 0,
            "maximum_absolute_error": None,
        }
    errors = np.abs(val_a[valid] - val_b[valid])
    return {
        "equivalent_on_sampled_domain": bool(np.all(errors <= tolerance)),
        "valid_samples": int(valid.sum()),
        "maximum_absolute_error": float(errors.max()),
    }
