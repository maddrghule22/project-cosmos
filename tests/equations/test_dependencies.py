from cosmos.equations.analyzer import identify_dependencies


def test_missing_variable_identified_as_irrelevant():
    res = identify_dependencies("3*x1 + 2*x2**2", ["x1", "x2", "x3", "x4", "x5"])
    assert res["relevant_variables"] == ["x1", "x2"]
    assert res["irrelevant_variables"] == ["x3", "x4", "x5"]
