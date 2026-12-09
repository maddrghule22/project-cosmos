from cosmos.equations.coefficients import extract_polynomial_coefficients, coefficient_recovery_error


def test_extract_and_compare_coefficients():
    res = extract_polynomial_coefficients("2*x**2 + 3*x + 1", "x")
    assert res["degree"] == 2
    assert res["coefficients"] == [2.0, 3.0, 1.0]
    err = coefficient_recovery_error([2.0, 3.0, 1.0], [2.0, 3.0, 1.0])
    assert err == 0.0
