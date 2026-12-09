import sympy as sp

from cosmos.equations.normalization import normalize_equation, compare_equations, compare_equations_numeric
from cosmos.equations.complexity import compute_complexity


def test_normalize_and_compare_equivalent():
    x = sp.Symbol("x")
    ground_truth = 2 * x**2 + 3 * x + 1
    discovered = "1 + 3*x + 2*x**2"
    norm = normalize_equation(discovered)
    assert compare_equations(norm, ground_truth) is True
    assert compute_complexity(norm) > 0


def test_numeric_comparison_with_float_tolerance():
    assert compare_equations_numeric(
        "2.0001*x**2 + 2.9999*x + 1.0001",
        "2*x**2 + 3*x + 1",
        domain={"x": (-5.0, 5.0)},
        rtol=1e-2,
        atol=1e-2,
    ) is True
