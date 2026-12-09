"""Unit tests for Phase 20 physics-informed validation."""

import numpy as np
import sympy as sp

from cosmos.physics import (
    BENCHMARK_UNITS,
    evaluate_benchmark_conservation,
    simulate_central_force_2d,
    simulate_damped_oscillator,
    simulate_harmonic_oscillator,
    simulate_pendulum,
    simulate_projectile_2d,
    simulate_rc_discharge,
)
from cosmos.validation import (
    DIMENSIONLESS,
    ENERGY,
    FORCE,
    LENGTH,
    MASS,
    TIME,
    VELOCITY,
    analyze_expression_domain,
    check_equation_dimensions,
    find_equilibria,
    jacobian_stability_analysis,
    oscillator_energy,
    scalar_equilibrium_analysis,
    validate_parameter_constraints,
)
from cosmos.validation.validation_engine import PhysicsValidationEngine


def test_dimensions_and_rules():
    assert FORCE == MASS * LENGTH / TIME.power(2)
    assert ENERGY == FORCE * LENGTH
    assert LENGTH.power(0.5) * LENGTH.power(0.5) == LENGTH

    dims = {"F": FORCE, "m": MASS, "a": LENGTH / TIME.power(2), "v": VELOCITY, "x": LENGTH}
    ok_ma, _ = check_equation_dimensions("F", "m*a", dims)
    bad_mv, _ = check_equation_dimensions("F", "m*v", dims)
    bad_add, _ = check_equation_dimensions("F", "m*a + m*v", dims)
    bad_trig, _ = check_equation_dimensions("x", "x*sin(x)", {"x": LENGTH})
    ok_trig, _ = check_equation_dimensions("th", "sin(th)", {"th": DIMENSIONLESS})
    assert ok_ma is True
    assert bad_mv is False
    assert bad_add is False
    assert bad_trig is False
    assert ok_trig is True

    # RC circuit: [V/(R*C)] == [dV_dt]
    ok_rc, _ = check_equation_dimensions("dV_dt", "-V/(R*C)", BENCHMARK_UNITS["P04_rc_discharge"])
    assert ok_rc is True


def test_conservation_and_dissipation():
    _, st_h = simulate_harmonic_oscillator(x0=1.0, v0=0.5, omega=2.0, t_end=10.0, n_points=400)
    res_h = evaluate_benchmark_conservation("P01_harmonic", st_h, {"omega": 2.0})
    assert res_h["conserved"] is True and res_h["relative_drift"] < 1e-6

    _, st_d = simulate_damped_oscillator(x0=1.0, v0=0.0, c=0.4, k=4.0, t_end=10.0, n_points=400)
    res_d = evaluate_benchmark_conservation("P02_damped", st_d, {"k": 4.0})
    assert res_d["dissipative"] is True and res_d["net_energy_drop"] > 0.5

    _, st_p = simulate_projectile_2d()
    assert evaluate_benchmark_conservation("P03_projectile", st_p, {})["conserved"] is True

    _, st_pen = simulate_pendulum()
    assert evaluate_benchmark_conservation("P05_pendulum", st_pen, {"g": 9.81, "L": 1.0})["conserved"] is True

    _, st_g = simulate_central_force_2d()
    assert evaluate_benchmark_conservation("P06_gravitation", st_g, {})["conserved"] is True


def test_constraints_stability_domain_and_engine():
    c_res = validate_parameter_constraints(
        {"mass": 2.0, "damping": -0.5},
        {"mass": {"minimum": 0.0}, "damping": {"minimum": 0.0}},
    )
    assert c_res["all_valid"] is False

    eqs = find_equilibria(["-2*x"], ["x"])
    assert eqs == [{"x": "0"}]
    stab = scalar_equilibrium_analysis("-2*x", "x", 0)
    assert stab["stability"] == "locally asymptotically stable"
    jac = jacobian_stability_analysis(["v", "-0.4*v - 4.0*x"], ["x", "v"], {"x": 0.0, "v": 0.0})
    assert jac["stability"] == "locally asymptotically stable"

    dom = analyze_expression_domain("1/(x - 2)", "x", (-5, 5))
    assert dom["fully_valid_on_domain"] is False

    engine = PhysicsValidationEngine()
    rep_pass = engine.validate_equation(
        rhs_expr="-V/(R*C)",
        lhs_symbol="dV_dt",
        symbol_dims=BENCHMARK_UNITS["P04_rc_discharge"],
        parameters={"R": 100.0, "C": 0.01},
        parameter_constraints={"R": {"minimum": 0.0, "strict_min": True}, "C": {"minimum": 0.0, "strict_min": True}},
        domain_variable="V",
        domain_range=(-10.0, 10.0),
    )
    assert rep_pass.status == "Pass"
    assert len(simulate_rc_discharge()[1]) == 250
    assert oscillator_energy(np.array([1.0]), np.array([0.0]), 2.0)[0] == 2.0
