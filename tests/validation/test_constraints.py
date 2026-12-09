from cosmos.validation.constraints import validate_parameter_constraints


def test_negative_decay_constant_fails_and_unknown_reported():
    res = validate_parameter_constraints(
        parameters={"k": -0.5},
        constraints={"k": "positive", "m": "positive"},
    )
    by_param = {r["parameter"]: r for r in res}
    assert by_param["k"]["status"] == "failed"
    assert by_param["m"]["status"] == "unknown"
