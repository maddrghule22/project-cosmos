from cosmos.equations.analyzer import analyze_expression


def test_analyze_polynomial_expression():
    res = analyze_expression("2*x**2 + 3*x + 1")
    assert res["variables"] == ["x"]
    assert set(["Add", "Mul", "Pow"]).issubset(res["operators"])
    assert res["complexity"] > 0
    assert res["tree_depth"] >= 3
