"""Equation representation, normalization, analysis, equivalence, and complexity modules."""

from .representation import EquationRepresentation, extract_variables, extract_operators
from .analyzer import analyze_expression, expression_depth, identify_dependencies
from .normalization import (
    normalize_expression,
    normalize_equation,
    are_symbolically_equivalent,
    compare_equations,
    compare_equations_numeric,
)
from .numerical_equivalence import numerical_equivalence
from .coefficients import extract_polynomial_coefficients, coefficient_recovery_error
from .complexity import compute_complexity

__all__ = [
    "EquationRepresentation",
    "extract_variables",
    "extract_operators",
    "analyze_expression",
    "expression_depth",
    "identify_dependencies",
    "normalize_expression",
    "normalize_equation",
    "are_symbolically_equivalent",
    "compare_equations",
    "compare_equations_numeric",
    "numerical_equivalence",
    "extract_polynomial_coefficients",
    "coefficient_recovery_error",
    "compute_complexity",
]
