"""Identify named physical and mathematical laws from discovered equations and variables."""

from typing import Dict, List
import sympy as sp


def _has_vars(vars_lower: set[str], required: set[str]) -> bool:
    return required.issubset(vars_lower)


def identify_scientific_law(
    expression: str,
    variables: List[str],
    target_name: str = "y",
    track: str = "algebraic",
) -> Dict[str, str]:
    """Classify a discovered expression into a named physical or mathematical law."""
    vset = {v.lower() for v in variables}
    tlow = target_name.lower()

    if track == "ode":
        expr_low = expression.lower()
        if "x*y" in expr_low or ("x * y" in expr_low):
            return {
                "law_name": "Lotka-Volterra Predator-Prey Law",
                "law_family": "Nonlinear Coupled ODE",
                "canonical_form": "dx/dt = a*x - b*x*y; dy/dt = c*x*y - d*y",
                "description": "Coupled population dynamics with bilinear interaction.",
            }
        if "x^2" in expr_low or "x**2" in expr_low:
            if "v" in vset:
                return {
                    "law_name": "Van der Pol / Nonlinear Oscillator",
                    "law_family": "Nonlinear 2nd-Order ODE",
                    "canonical_form": "dx/dt = v; dv/dt = mu*(1 - x^2)*v - x",
                    "description": "Self-sustaining nonlinear oscillator with cubic/quadratic damping.",
                }
            return {
                "law_name": "Logistic Growth Law",
                "law_family": "Nonlinear 1st-Order ODE",
                "canonical_form": "dx/dt = r*x*(1 - x/K)",
                "description": "Self-limiting growth toward carrying capacity K.",
            }
        if len(variables) == 2 and "v" in vset and "x" in vset:
            if "*v" in expr_low.split(";")[-1].replace(" ", ""):
                return {
                    "law_name": "Damped Harmonic Oscillator Law",
                    "law_family": "Linear 2nd-Order Dissipative ODE",
                    "canonical_form": "dx/dt = v; dv/dt = -c*v - k*x",
                    "description": "Linear restoring force with viscous damping.",
                }
            return {
                "law_name": "Simple Harmonic Oscillator Law (Hooke's Dynamics)",
                "law_family": "Conservative 2nd-Order ODE",
                "canonical_form": "dx/dt = v; dv/dt = -omega^2 * x",
                "description": "Undamped periodic oscillation conserving mechanical energy.",
            }
        if len(variables) == 1:
            return {
                "law_name": "First-Order Exponential Law (Decay / Growth)",
                "law_family": "Linear 1st-Order ODE",
                "canonical_form": "dx/dt = +/- k*x",
                "description": "Rate of change proportional to current state.",
            }
        return {
            "law_name": "Coupled Linear Dynamical System",
            "law_family": "Linear Autonomous ODE",
            "canonical_form": "dx/dt = A*x",
            "description": "Multi-state linear differential system.",
        }

    # Algebraic & Physical laws
    try:
        syms: dict[str, object] = {v: sp.Symbol(v) for v in variables}
        syms["square"] = lambda x: x**2
        syms["cube"] = lambda x: x**3
        expr = sp.simplify(sp.sympify(expression, locals=syms))
    except Exception:
        expr = None

    evset = {s.name.lower() for s in expr.free_symbols} if expr is not None and expr.free_symbols else vset
    expr_str = str(expr) if expr is not None else expression
    denom_vars_lower: set[str] = set()
    if expr is not None:
        _, denom_expr = sp.fraction(sp.together(expr))
        denom_vars_lower = {s.name.lower() for s in denom_expr.free_symbols}

    # Named physical laws by variable signature + structure
    if _has_vars(evset, {"m", "a"}) and (tlow in ("f", "force", "y")):
        return {
            "law_name": "Newton's Second Law of Motion (Force Law)",
            "law_family": "Classical Mechanics",
            "canonical_form": "F = m * a",
            "description": "Net force equals mass times acceleration.",
        }
    if _has_vars(evset, {"m", "v"}) and ("v**2" in expr_str or "square(v)" in expression):
        return {
            "law_name": "Kinetic Energy Law",
            "law_family": "Classical Mechanics",
            "canonical_form": "K = 0.5 * m * v^2",
            "description": "Translational kinetic energy proportional to mass and squared speed.",
        }
    if _has_vars(evset, {"m1", "m2", "r"}) and (
        "r" in denom_vars_lower or "r**" in expr_str or "/r" in expr_str.replace(" ", "") or "square(r)" in expression.lower()
    ):
        return {
            "law_name": "Newton's Law of Universal Gravitation",
            "law_family": "Gravitation",
            "canonical_form": "F = G * m1 * m2 / r^2",
            "description": "Inverse-square gravitational attraction between two masses.",
        }
    if _has_vars(evset, {"q1", "q2", "r"}):
        return {
            "law_name": "Coulomb's Electrostatic Force Law",
            "law_family": "Electromagnetism",
            "canonical_form": "F = k * q1 * q2 / r^2",
            "description": "Inverse-square electrostatic force between two charges.",
        }
    if _has_vars(evset, {"n", "t", "v"}):
        return {
            "law_name": "Ideal Gas Law",
            "law_family": "Thermodynamics",
            "canonical_form": "P = n * R * T / V",
            "description": "Pressure proportional to moles and temperature, inversely proportional to volume.",
        }
    if _has_vars(evset, {"i", "r"}) and len(evset) == 2:
        return {
            "law_name": "Ohm's Law",
            "law_family": "Electromagnetism / Circuits",
            "canonical_form": "V = I * R",
            "description": "Voltage proportional to current and electrical resistance.",
        }
    if _has_vars(evset, {"l", "g"}) and "sqrt" in expression.lower():
        return {
            "law_name": "Simple Pendulum Period Law",
            "law_family": "Classical Mechanics",
            "canonical_form": "T = 2 * pi * sqrt(L / g)",
            "description": "Oscillation period proportional to square root of length over gravity.",
        }
    if _has_vars(evset, {"m", "r"}) and "sqrt" in expression.lower():
        return {
            "law_name": "Gravitational Escape Velocity Law",
            "law_family": "Astrophysics",
            "canonical_form": "v_e = sqrt(2 * G * M / r)",
            "description": "Minimum speed to escape a gravitational body.",
        }
    if _has_vars(evset, {"a", "t"}) and ("**4" in expr_str):
        return {
            "law_name": "Stefan-Boltzmann Radiation Law",
            "law_family": "Thermodynamics",
            "canonical_form": "P = sigma * A * T^4",
            "description": "Radiated power scales with surface area and fourth power of temperature.",
        }
    if _has_vars(evset, {"k", "x"}) and ("x**2" in expr_str or "square(x)" in expression):
        return {
            "law_name": "Hooke's Elastic Potential Energy Law",
            "law_family": "Classical Mechanics",
            "canonical_form": "U = 0.5 * k * x^2",
            "description": "Potential energy stored in a linear spring.",
        }
    if any("mass" in v or v == "m" for v in evset) and (
        "temp" in tlow or tlow in ("t", "t_h", "hawking_temp")
    ) and any("mass" in dv or dv == "m" for dv in denom_vars_lower):
        return {
            "law_name": "Hawking Radiation Temperature Law",
            "law_family": "Quantum Gravity / Black Hole Thermodynamics",
            "canonical_form": "T_H = hbar * c^3 / (8 * pi * G * k_B * M)",
            "description": "Black hole Hawking temperature is inversely proportional to its mass.",
        }
    if any("mass" in v or v == "m" for v in evset) and (
        "power" in tlow or "lum" in tlow or tlow == "p"
    ) and any("mass" in dv or dv == "m" for dv in denom_vars_lower):
        return {
            "law_name": "Hawking Radiation Luminosity Law",
            "law_family": "Quantum Gravity / Black Hole Thermodynamics",
            "canonical_form": "P = hbar * c^6 / (15360 * pi * G^2 * M^2)",
            "description": "Hawking radiation power scales inversely with the square of black hole mass.",
        }
    if any("mass" in v or v == "m" for v in evset) and ("evap" in tlow or "time" in tlow):
        return {
            "law_name": "Black Hole Hawking Evaporation Time Law",
            "law_family": "Quantum Gravity / Black Hole Thermodynamics",
            "canonical_form": "t_evap = 5120 * pi * G^2 * M^3 / (hbar * c^4)",
            "description": "Black hole evaporation lifetime scales with the cube of its mass.",
        }
    if any("mass" in v or v == "m" for v in evset) and ("schwarzschild" in tlow or "radius" in tlow or tlow == "r_s"):
        return {
            "law_name": "Schwarzschild Radius Law",
            "law_family": "General Relativity / Astrophysics",
            "canonical_form": "r_s = 2 * G * M / c^2",
            "description": "Event horizon radius of a non-rotating black hole scales linearly with mass.",
        }
    if any("temp" in v or v == "t" for v in evset) and ("wavelength" in tlow or "lambda" in tlow):
        return {
            "law_name": "Wien's Displacement Law",
            "law_family": "Thermodynamics / Blackbody Radiation",
            "canonical_form": "lambda_peak = b / T",
            "description": "Peak blackbody emission wavelength is inversely proportional to temperature.",
        }
    if any("temp" in v or v == "t" for v in evset) and (
        "power" in tlow or "flux" in tlow or "irradiance" in tlow or "heat" in tlow
    ) and ("**4" in expr_str):
        return {
            "law_name": "Stefan-Boltzmann Solar / Blackbody Radiation Law",
            "law_family": "Thermodynamics / Astrophysics",
            "canonical_form": "j* = sigma * T^4",
            "description": "Radiated thermal power/flux scales with the fourth power of absolute temperature.",
        }

    # Match against the 400-law catalog by physical variable signature
    if not evset.issubset({"x", "x1", "x2"}):
        from cosmos.generators.law_library import ALGEBRAIC_LAWS

        matches = [
            spec for spec in ALGEBRAIC_LAWS.values()
            if {v.lower() for v in spec.variables} == evset
        ]
        if matches:
            best = matches[0]
            if len(matches) > 1 and expr is not None:
                has_trig = expr.has(sp.sin, sp.cos)
                has_exp_l = expr.has(sp.exp)
                has_log_l = expr.has(sp.log)
                has_div = len(denom_vars_lower) > 0
                for cand in matches:
                    ceq = cand.equation.lower()
                    if has_div and "/" in ceq:
                        best = cand
                        break
                    if has_trig and ("sin" in ceq or "cos" in ceq):
                        best = cand
                        break
                    if has_exp_l and "exp" in ceq:
                        best = cand
                        break
                    if has_log_l and "log" in ceq:
                        best = cand
                        break
            return {
                "law_name": best.name,
                "law_family": best.category,
                "canonical_form": f"{target_name} = {best.equation}",
                "description": f"Matched {best.name} ({best.law_id}) from the 400-law COSMOS catalog.",
            }

    # General mathematical law classification
    if expr is not None:
        has_sin_cos = expr.has(sp.sin, sp.cos)
        has_exp = expr.has(sp.exp)
        has_log = expr.has(sp.log)
        has_sqrt = any(isinstance(n, sp.Pow) and n.exp == sp.Rational(1, 2) for n in sp.preorder_traversal(expr))
        _, denom = sp.fraction(expr)
        has_denom_var = len(denom.free_symbols) > 0

        if has_sin_cos and has_exp:
            return {
                "law_name": "Damped Harmonic / Oscillatory Wave Law",
                "law_family": "Mixed Exponential-Trigonometric",
                "canonical_form": "y = A * exp(-a*x) * sin(w*x)",
                "description": "Exponentially decaying sinusoidal oscillation.",
            }
        if has_sin_cos and expr.is_polynomial(*expr.free_symbols) is False and len(expr.free_symbols) == 1:
            if expr.has(sp.Pow):
                return {
                    "law_name": "Mixed Nonlinear Polynomial-Trigonometric Law",
                    "law_family": "Mixed Nonlinear",
                    "canonical_form": "y = P(x) + a * sin(x)",
                    "description": "Combined polynomial trend and periodic modulation.",
                }
            return {
                "law_name": "Harmonic / Trigonometric Law",
                "law_family": "Periodic Function",
                "canonical_form": "y = A * sin(w*x + phi)",
                "description": "Purely periodic sinusoidal relationship.",
            }
        if has_exp:
            return {
                "law_name": "Exponential Law (Decay / Growth)",
                "law_family": "Exponential",
                "canonical_form": "y = A * exp(k*x)",
                "description": "Exponential scaling with respect to input.",
            }
        if has_log:
            return {
                "law_name": "Logarithmic Scaling Law",
                "law_family": "Logarithmic",
                "canonical_form": "y = a * ln(x + b)",
                "description": "Logarithmic growth relationship.",
            }
        if has_sqrt:
            return {
                "law_name": "Square-Root / Power-1/2 Law",
                "law_family": "Radical",
                "canonical_form": "y = a * sqrt(x + b)",
                "description": "Sublinear square-root scaling.",
            }
        if has_denom_var:
            return {
                "law_name": "Rational / Inverse Law",
                "law_family": "Rational Function",
                "canonical_form": "y = P(x) / Q(x)",
                "description": "Rational dependence with polynomial denominator.",
            }
        if len(expr.free_symbols) == 1:
            sym = next(iter(expr.free_symbols))
            if expr.is_polynomial(sym):
                deg = sp.degree(expr, sym)
                names = {0: "Constant Law", 1: "Linear Law", 2: "Quadratic Polynomial Law", 3: "Cubic Polynomial Law"}
                return {
                    "law_name": names.get(deg, f"Degree-{deg} Polynomial Law"),
                    "law_family": "Polynomial",
                    "canonical_form": f"Degree-{deg} polynomial in {sym}",
                    "description": f"Polynomial relationship of degree {deg}.",
                }
        if len(expr.free_symbols) > 1:
            return {
                "law_name": "Multivariable Algebraic Law",
                "law_family": "Multivariable",
                "canonical_form": f"{target_name} = f({', '.join(sorted(s.name for s in expr.free_symbols))})",
                "description": "Multi-input algebraic physical/mathematical relationship.",
            }

    return {
        "law_name": "General Symbolic Mathematical Law",
        "law_family": "Symbolic",
        "canonical_form": f"{target_name} = {expression}",
        "description": "Discovered symbolic relationship.",
    }
