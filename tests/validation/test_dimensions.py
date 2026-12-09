from cosmos.validation.dimensions import (
    MASS, LENGTH, TIME, VELOCITY, ACCELERATION, FORCE, check_dimensional_consistency
)


def test_newtons_second_law_consistent():
    res = check_dimensional_consistency(FORCE, "m * a", {"m": MASS, "a": ACCELERATION})
    assert res["dimensionally_consistent"] is True


def test_mass_plus_acceleration_invalid():
    res = check_dimensional_consistency(FORCE, "m + a", {"m": MASS, "a": ACCELERATION})
    assert res["dimensionally_consistent"] is False
    assert "Incompatible dimensions" in res["error"]
