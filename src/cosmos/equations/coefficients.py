"""Polynomial coefficient extraction and recovery error metrics."""

from typing import Dict, List
import numpy as np
import sympy as sp


def extract_polynomial_coefficients(expression: str | sp.Expr, variable: str = "x") -> Dict[str, object]:
    """Extract degree and ordered coefficients [c_d, ..., c_0] of a univariate polynomial."""
    x = sp.Symbol(variable)
    poly = sp.Poly(sp.expand(sp.sympify(expression)), x)
    return {
        "degree": int(poly.degree()),
        "coefficients": [float(v) for v in poly.all_coeffs()],
    }


def coefficient_recovery_error(
    discovered_coeffs: List[float],
    ground_truth_coeffs: List[float],
    eps: float = 1e-12,
) -> float:
    """Compute relative L2 coefficient error E_c = ||c_d - c_g||_2 / (||c_g||_2 + eps)."""
    cd = np.asarray(discovered_coeffs, dtype=float)
    cg = np.asarray(ground_truth_coeffs, dtype=float)
    # Pad shorter vector on the left (higher-degree leading zeros) if degrees differ
    max_len = max(len(cd), len(cg))
    if len(cd) < max_len:
        cd = np.pad(cd, (max_len - len(cd), 0))
    if len(cg) < max_len:
        cg = np.pad(cg, (max_len - len(cg), 0))
    return float(np.linalg.norm(cd - cg) / (np.linalg.norm(cg) + eps))
