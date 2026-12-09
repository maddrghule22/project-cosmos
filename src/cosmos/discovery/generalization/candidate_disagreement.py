"""Candidate disagreement scoring across input domains."""

from typing import Dict, List
import numpy as np
import sympy as sp


def compute_candidate_disagreement(
    expressions: List[str],
    x_grid: np.ndarray,
    variable: str = "x",
) -> Dict[str, np.ndarray]:
    """Compute pointwise variance A(x) = Var(E_1(x), ..., E_m(x)) across candidates."""
    if len(expressions) < 2:
        raise ValueError("At least two candidate expressions are required")
    x_sym = sp.Symbol(variable)
    preds = []
    for expr_str in expressions:
        expr = sp.sympify(expr_str, locals={variable: x_sym})
        fn = sp.lambdify(x_sym, expr, modules=["numpy"])
        vals = np.asarray(fn(x_grid), dtype=float)
        if vals.ndim == 0:
            vals = np.full_like(x_grid, float(vals), dtype=float)
        preds.append(vals)
    mat = np.vstack(preds)
    disagreement = np.var(mat, axis=0)
    return {
        "x_grid": np.asarray(x_grid, dtype=float),
        "predictions": mat,
        "disagreement": disagreement,
    }
