import sympy as sp

from cosmos.equations.normalization import normalize_expression, are_symbolically_equivalent


def test_reordered_and_factored_polynomial_equivalence():
    x = sp.Symbol("x")
    a = 2 * x**2 + 3 * x + 1
    b = 1 + 3 * x + 2 * x**2
    c = (2 * x + 1) * (x + 1)
    assert are_symbolically_equivalent(a, b) is True
    assert are_symbolically_equivalent(a, c) is True
    assert str(normalize_expression(b)) == str(normalize_expression(a))


def test_different_coefficient_not_equivalent():
    assert are_symbolically_equivalent("2*x**2 + 3*x + 1", "2*x**2 + 3.01*x + 1") is False
