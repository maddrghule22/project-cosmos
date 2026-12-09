from cosmos.equations.numerical_equivalence import numerical_equivalence
from cosmos.validation.domains import validate_domain


def test_sine_identity_numerical_equivalence():
    res = numerical_equivalence("sin(x)**2 + cos(x)**2", "1", variable="x", lower=-5, upper=5)
    assert res["equivalent_on_sampled_domain"] is True
    assert res["maximum_absolute_error"] < 1e-12


def test_division_by_zero_domain_issue_detected():
    dom = validate_domain("1 / (x - 1)", {"x": (0.0, 2.0)}, n_points=101)
    assert dom["domain_valid"] is False
    assert dom["invalid_points"] >= 1
