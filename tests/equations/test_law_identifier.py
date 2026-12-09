"""Unit tests for scientific law name identification."""

from cosmos.equations.law_identifier import identify_scientific_law


def test_identify_physics_and_math_laws():
    res_fma = identify_scientific_law("1.0001*m*a", ["m", "a"], target_name="f", track="algebraic")
    assert "Newton's Second Law" in res_fma["law_name"]

    res_ke = identify_scientific_law("0.4997*m*v**2", ["m", "v"], target_name="K", track="algebraic")
    assert "Kinetic Energy" in res_ke["law_name"]

    res_quad = identify_scientific_law("2*x**2 + 3*x + 1", ["x"], target_name="y", track="algebraic")
    assert "Quadratic" in res_quad["law_name"]

    res_ode = identify_scientific_law("dx/dt = 1.0*v; dv/dt = -4.0*x", ["x", "v"], track="ode")
    assert "Simple Harmonic Oscillator" in res_ode["law_name"]
