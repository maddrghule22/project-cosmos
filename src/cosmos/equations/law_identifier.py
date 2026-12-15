"""Identify named physical and mathematical laws from discovered equations and variables."""

from functools import lru_cache
from typing import Dict, FrozenSet, List, Optional, Tuple
import sympy as sp


_VAR_ALIASES: Dict[str, str] = {
    "mass": "m",
    "mass_kg": "m",
    "mass_solar": "m",
    "m_kg": "m",
    "vel": "v",
    "velocity": "v",
    "speed": "v",
    "accel": "a",
    "acceleration": "a",
    "rad": "r",
    "radius": "r",
    "distance": "r",
    "dist": "r",
    "separation": "r",
    "temp": "t",
    "temperature": "t",
    "temperature_k": "t",
    "temp_k": "t",
    "t_k": "t",
    "t_kelvin": "t",
    "time": "t",
    "time_s": "t",
    "press": "p",
    "pressure": "p",
    "power": "p",
    "vol": "v",
    "volume": "v",
    "len": "l",
    "length": "l",
    "inductance": "l",
    "height": "h",
    "depth": "h",
    "gravity": "g",
    "grav": "g",
    "current": "i",
    "intensity": "i",
    "irradiance": "i",
    "resistance": "r",
    "res": "r",
    "voltage": "v",
    "volt": "v",
    "charge": "q",
    "heat": "q",
    "flow": "q",
    "capacitance": "c",
    "area": "a",
    "freq": "f",
    "frequency": "f",
    "force": "f",
    "wavelength": "lam",
    "peak_wavelength": "lam",
    "peak_wavelength_m": "lam",
    "lambda": "lam",
    "angle": "theta",
    "theta_rad": "theta",
    "density": "rho",
    "rho_kg_m3": "rho",
    "viscosity": "eta",
    "moles": "n",
    "refractive_index": "n",
    "energy": "e",
}


def _normalize_var(name: str) -> str:
    low = name.strip().lower()
    if low in _VAR_ALIASES:
        return _VAR_ALIASES[low]
    for prefix, canonical in (
        ("mass_", "m"),
        ("temp_", "t"),
        ("temperature_", "t"),
        ("velocity_", "v"),
        ("speed_", "v"),
        ("radius_", "r"),
        ("distance_", "r"),
        ("wavelength_", "lam"),
        ("frequency_", "f"),
        ("pressure_", "p"),
        ("power_", "p"),
        ("voltage_", "v"),
        ("current_", "i"),
        ("time_", "t"),
    ):
        if low.startswith(prefix):
            return canonical
    return low


def _has_vars(vars_lower: set[str], required: set[str]) -> bool:
    return required.issubset(vars_lower)


def _law(name: str, family: str, canonical: str, description: str) -> Dict[str, str]:
    return {
        "law_name": name,
        "law_family": family,
        "canonical_form": canonical,
        "description": description,
    }


@lru_cache(maxsize=1)
def _get_catalog_index() -> Dict[FrozenSet[str], Tuple[object, ...]]:
    """Pre-index the 400-law algebraic catalog by lowercase variable signature for O(1) lookup."""
    from cosmos.generators.law_library import ALGEBRAIC_LAWS

    buckets: Dict[FrozenSet[str], List[object]] = {}
    for spec in ALGEBRAIC_LAWS.values():
        key = frozenset(v.lower() for v in spec.variables)
        buckets.setdefault(key, []).append(spec)
    return {k: tuple(v) for k, v in buckets.items()}


def _score_catalog_match(
    spec: object,
    target_lower: str,
    has_div: bool,
    has_trig: bool,
    has_exp: bool,
    has_log: bool,
    has_sqrt: bool,
    has_pow2: bool,
    has_pow3: bool = False,
    has_pow4: bool = False,
) -> int:
    ceq = str(getattr(spec, "equation", "")).lower()
    cname = str(getattr(spec, "name", "")).lower()
    cid = str(getattr(spec, "law_id", "")).lower()
    score = 0
    if has_div == ("/" in ceq):
        score += 3
    if has_trig == ("sin" in ceq or "cos" in ceq):
        score += 3
    if has_exp == ("exp" in ceq):
        score += 3
    if has_log == ("log" in ceq):
        score += 3
    if has_sqrt == ("sqrt" in ceq):
        score += 3
    if has_pow2 == ("**2" in ceq or "^2" in ceq):
        score += 2
    if has_pow3 == ("**3" in ceq or "^3" in ceq):
        score += 2
    if has_pow4 == ("**4" in ceq or "^4" in ceq):
        score += 3
    if target_lower and target_lower not in ("y", "target", "output"):
        for token in target_lower.replace("_", " ").split():
            if len(token) >= 3 and (token in cname or token in cid):
                score += 4
    return score


def _identify_ode_law(expression: str, variables: List[str]) -> Dict[str, str]:
    vset = {v.lower() for v in variables}
    expr_low = expression.lower()
    compact = expr_low.replace(" ", "")

    if {"x", "y", "z"}.issubset(vset) and ("x*y" in compact or "x*z" in compact):
        return _law(
            "Lorenz Chaotic Attractor System",
            "Chaotic 3D Nonlinear ODE",
            "dx/dt = sigma*(y - x); dy/dt = x*(rho - z) - y; dz/dt = x*y - beta*z",
            "Deterministic chaotic convection system with bilinear couplings.",
        )
    if {"s", "i"}.issubset(vset) and "s*i" in compact:
        return _law(
            "SIR / SIS Epidemic Compartmental Model",
            "Epidemiological Nonlinear ODE",
            "dS/dt = -beta*S*I; dI/dt = beta*S*I - gamma*I",
            "Infectious disease transmission with bilinear susceptible-infected contact rate.",
        )
    if "x*y" in compact or ("x * y" in expr_low):
        return _law(
            "Lotka-Volterra Predator-Prey Law",
            "Nonlinear Coupled ODE",
            "dx/dt = a*x - b*x*y; dy/dt = c*x*y - d*y",
            "Coupled population dynamics with bilinear interaction.",
        )
    if "sin(" in compact and "v" in vset:
        return _law(
            "Nonlinear Simple Pendulum Dynamics",
            "Nonlinear 2nd-Order ODE",
            "dtheta/dt = omega; domega/dt = -(g/L)*sin(theta)",
            "Large-angle gravitational pendulum with sinusoidal restoring torque.",
        )
    if "x^2" in compact or "x**2" in compact:
        if "v" in vset:
            return _law(
                "Van der Pol / Nonlinear Oscillator",
                "Nonlinear 2nd-Order ODE",
                "dx/dt = v; dv/dt = mu*(1 - x^2)*v - x",
                "Self-sustaining nonlinear oscillator with cubic/quadratic damping.",
            )
        return _law(
            "Logistic Growth Law",
            "Nonlinear 1st-Order ODE",
            "dx/dt = r*x*(1 - x/K)",
            "Self-limiting growth toward carrying capacity K.",
        )
    if "omega^3" in compact or "omega**3" in compact:
        return _law(
            "Pulsar Magnetic Dipole Spin-Down Law",
            "Astrophysics / Relativistic Magnetosphere ODE",
            "domega/dt = -k * omega^3",
            "Rotational angular frequency decays via magnetic dipole radiation torque.",
        )
    if len(variables) == 2 and "v" in vset and "x" in vset:
        if "*v" in compact.split(";")[-1]:
            return _law(
                "Damped Harmonic Oscillator Law",
                "Linear 2nd-Order Dissipative ODE",
                "dx/dt = v; dv/dt = -c*v - k*x",
                "Linear restoring force with viscous damping.",
            )
        return _law(
            "Simple Harmonic Oscillator Law (Hooke's Dynamics)",
            "Conservative 2nd-Order ODE",
            "dx/dt = v; dv/dt = -omega^2 * x",
            "Undamped periodic oscillation conserving mechanical energy.",
        )
    if len(variables) == 1:
        if "t" in vset or "temp" in "".join(vset):
            return _law(
                "Newton's Law of Cooling (ODE)",
                "Linear 1st-Order Thermal ODE",
                "dT/dt = -k*(T - T_env)",
                "Rate of temperature change proportional to thermal gradient.",
            )
        return _law(
            "First-Order Exponential Law (Decay / Growth)",
            "Linear 1st-Order ODE",
            "dx/dt = +/- k*x",
            "Rate of change proportional to current state.",
        )
    return _law(
        "Coupled Linear Dynamical System",
        "Linear Autonomous ODE",
        "dx/dt = A*x",
        "Multi-state linear differential system.",
    )


def _identify_pde_law(expression: str) -> Dict[str, str]:
    compact = expression.lower().replace(" ", "")
    has_ux = "du/dx" in compact
    has_uxx = "d2u/dx2" in compact
    has_uyy = "d2u/dy2" in compact
    has_uux = "u*du/dx" in compact
    has_u2 = "u^2" in compact or "u**2" in compact
    if has_uxx and has_uyy:
        return _law(
            "2D Heat / Reaction-Diffusion PDE",
            "2D Spatiotemporal Parabolic PDE",
            "du/dt = alpha * (d2u/dx2 + d2u/dy2)",
            "Two-dimensional spatial diffusion / Laplacian evolution.",
        )
    if has_uux and has_uxx:
        return _law(
            "Viscous Burgers' Equation",
            "Nonlinear Advection-Diffusion PDE",
            "du/dt = -u * du/dx + nu * d2u/dx2",
            "Nonlinear convective steepening balanced by viscous diffusion.",
        )
    if has_uux:
        return _law(
            "Inviscid Burgers' / Nonlinear Advection PDE",
            "Nonlinear Hyperbolic PDE",
            "du/dt = -u * du/dx",
            "Nonlinear convective transport without linear wave dispersion.",
        )
    if has_uxx and has_u2:
        return _law(
            "Fisher-KPP Reaction-Diffusion Equation",
            "Nonlinear Reaction-Diffusion PDE",
            "du/dt = D * d2u/dx2 + r * u * (1 - u)",
            "Spatial diffusion coupled with logistic reaction growth.",
        )
    if has_ux and has_uxx:
        return _law(
            "Advection-Diffusion Equation",
            "Linear Transport PDE",
            "du/dt = -c * du/dx + D * d2u/dx2",
            "Combined directional transport and diffusive spreading.",
        )
    if has_uxx:
        return _law(
            "1D Heat / Diffusion Equation",
            "Parabolic Linear PDE",
            "du/dt = alpha * d2u/dx2",
            "Thermal or concentration diffusion proportional to spatial curvature.",
        )
    if has_ux:
        return _law(
            "1D Linear Advection Equation",
            "Hyperbolic Transport PDE",
            "du/dt = -c * du/dx",
            "Pure wave/quantity transport at constant speed c.",
        )
    return _law(
        "Partial Differential Equation (PDE)",
        "Spatiotemporal PDE",
        expression,
        "Discovered spatiotemporal governing PDE.",
    )


def identify_scientific_law(
    expression: str,
    variables: List[str],
    target_name: str = "y",
    track: str = "algebraic",
    use_catalog: bool = True,
) -> Dict[str, str]:
    """Classify a discovered expression into a named physical or mathematical law."""
    if track == "ode":
        return _identify_ode_law(expression, variables)
    if track == "pde":
        return _identify_pde_law(expression)

    vset = {v.lower() for v in variables}
    tlow = target_name.lower()

    # Parse expression safely
    try:
        syms: dict[str, object] = {v: sp.Symbol(v) for v in variables}
        syms["inv"] = lambda x: 1 / x
        syms["square"] = lambda x: x**2
        syms["cube"] = lambda x: x**3
        expr = sp.simplify(sp.sympify(expression, locals=syms))
    except Exception:
        expr = None

    raw_evset = {s.name.lower() for s in expr.free_symbols} if expr is not None and expr.free_symbols else vset
    evset = {_normalize_var(v) for v in raw_evset}
    expr_str = str(expr) if expr is not None else expression
    expr_low = expression.lower()

    denom_vars_raw: set[str] = set()
    if expr is not None:
        _, denom_expr = sp.fraction(sp.together(expr))
        denom_vars_raw = {s.name.lower() for s in denom_expr.free_symbols}
    denom_vars_norm = {_normalize_var(v) for v in denom_vars_raw}

    has_sin_cos = expr.has(sp.sin, sp.cos) if expr is not None else ("sin" in expr_low or "cos" in expr_low)
    has_exp = expr.has(sp.exp) if expr is not None else ("exp" in expr_low)
    has_log = expr.has(sp.log) if expr is not None else ("log" in expr_low)
    has_sqrt = (
        any(isinstance(n, sp.Pow) and n.exp == sp.Rational(1, 2) for n in sp.preorder_traversal(expr))
        if expr is not None
        else ("sqrt" in expr_low)
    )
    has_div = len(denom_vars_raw) > 0
    has_pow2 = ("**2" in expr_str or "square(" in expr_low)
    has_pow3 = ("**3" in expr_str or "cube(" in expr_low)
    has_pow4 = ("**4" in expr_str)

    # ------------------------------------------------------------------
    # Named Physical Laws (checked with both raw & normalized signatures)
    # ------------------------------------------------------------------
    # Black Hole Thermodynamics & Relativity
    if "m" in evset and ("temp" in tlow or tlow in ("t", "t_h", "hawking_temp")) and "m" in denom_vars_norm:
        return _law(
            "Hawking Radiation Temperature Law",
            "Quantum Gravity / Black Hole Thermodynamics",
            "T_H = hbar * c^3 / (8 * pi * G * k_B * M)",
            "Black hole Hawking temperature is inversely proportional to its mass.",
        )
    if "m" in evset and ("power" in tlow or "lum" in tlow or tlow == "p") and "m" in denom_vars_norm:
        return _law(
            "Hawking Radiation Luminosity Law",
            "Quantum Gravity / Black Hole Thermodynamics",
            "P = hbar * c^6 / (15360 * pi * G^2 * M^2)",
            "Hawking radiation power scales inversely with the square of black hole mass.",
        )
    if "m" in evset and ("evap" in tlow or "lifetime" in tlow or "time" in tlow):
        return _law(
            "Black Hole Hawking Evaporation Time Law",
            "Quantum Gravity / Black Hole Thermodynamics",
            "t_evap = 5120 * pi * G^2 * M^3 / (hbar * c^4)",
            "Black hole evaporation lifetime scales with the cube of its mass.",
        )
    if "m" in evset and ("schwarzschild" in tlow or "radius" in tlow or tlow == "r_s"):
        return _law(
            "Schwarzschild Radius Law",
            "General Relativity / Astrophysics",
            "r_s = 2 * G * M / c^2",
            "Event horizon radius of a non-rotating black hole scales linearly with mass.",
        )
    if _has_vars(evset, {"m", "c"}) and ("**2" in expr_str or "square" in expr_low):
        return _law(
            "Einstein Mass-Energy Equivalence",
            "Special Relativity",
            "E = m * c^2",
            "Rest energy is proportional to mass times the speed of light squared.",
        )

    # Thermodynamics, Solar & Blackbody Radiation
    if "t" in evset and ("wavelength" in tlow or "lambda" in tlow or "lam" in tlow) and "t" in denom_vars_norm:
        return _law(
            "Wien's Displacement Law",
            "Thermodynamics / Blackbody Radiation",
            "lambda_peak = b / T",
            "Peak blackbody emission wavelength is inversely proportional to temperature.",
        )
    if _has_vars(evset, {"a", "t"}) and "**4" in expr_str:
        return _law(
            "Stefan-Boltzmann Radiation Law",
            "Thermodynamics",
            "P = sigma * A * T^4",
            "Radiated power scales with surface area and fourth power of temperature.",
        )
    if "t" in evset and ("power" in tlow or "flux" in tlow or "irradiance" in tlow or "heat" in tlow) and "**4" in expr_str:
        return _law(
            "Stefan-Boltzmann Solar / Blackbody Radiation Law",
            "Thermodynamics / Astrophysics",
            "j* = sigma * T^4",
            "Radiated thermal power/flux scales with the fourth power of absolute temperature.",
        )
    if _has_vars(evset, {"n", "t", "v"}):
        return _law(
            "Ideal Gas Law",
            "Thermodynamics",
            "P = n * R * T / V",
            "Pressure proportional to moles and temperature, inversely proportional to volume.",
        )
    if _has_vars(evset, {"m", "c", "t"}) and ("heat" in tlow or tlow == "q"):
        return _law(
            "Sensible Heat Transfer Law (Calorimetry)",
            "Thermodynamics",
            "Q = m * c * Delta_T",
            "Thermal energy transferred scales linearly with mass, specific heat, and temperature change.",
        )
    if has_exp and ("t" in evset) and ("temp" in tlow or "cool" in tlow):
        return _law(
            "Newton's Law of Cooling / Thermal Relaxation",
            "Thermodynamics",
            "T(t) = T_env + (T_0 - T_env) * exp(-k * t)",
            "Exponential thermal relaxation toward ambient temperature.",
        )

    # Classical Mechanics & Gravitation
    if _has_vars(evset, {"m", "a"}) and (tlow in ("f", "force", "y") or "force" in tlow):
        return _law(
            "Newton's Second Law of Motion (Force Law)",
            "Classical Mechanics",
            "F = m * a",
            "Net force equals mass times acceleration.",
        )
    if _has_vars(evset, {"m", "v"}) and has_pow2 and not has_div:
        return _law(
            "Kinetic Energy Law",
            "Classical Mechanics",
            "K = 0.5 * m * v^2",
            "Translational kinetic energy proportional to mass and squared speed.",
        )
    if _has_vars(evset, {"m", "v", "r"}) and has_pow2 and "r" in denom_vars_norm:
        return _law(
            "Centripetal Force Law",
            "Classical Mechanics",
            "F_c = m * v^2 / r",
            "Inward radial force required to maintain circular motion.",
        )
    if _has_vars(evset, {"m1", "m2", "r"}) and ("r" in denom_vars_norm or "r**" in expr_str or "/r" in expr_str.replace(" ", "") or "square(r)" in expr_low):
        return _law(
            "Newton's Law of Universal Gravitation",
            "Gravitation",
            "F = G * m1 * m2 / r^2",
            "Inverse-square gravitational attraction between two masses.",
        )
    if _has_vars(evset, {"l", "g"}) and has_sqrt:
        return _law(
            "Simple Pendulum Period Law",
            "Classical Mechanics",
            "T = 2 * pi * sqrt(L / g)",
            "Oscillation period proportional to square root of length over gravity.",
        )
    if _has_vars(evset, {"m", "r"}) and has_sqrt:
        return _law(
            "Gravitational Escape / Orbital Velocity Law",
            "Astrophysics",
            "v_e = sqrt(2 * G * M / r)",
            "Characteristic gravitational speed scales with sqrt(M / r).",
        )
    if _has_vars(evset, {"k", "x"}) and has_pow2:
        return _law(
            "Hooke's Elastic Potential Energy Law",
            "Classical Mechanics",
            "U = 0.5 * k * x^2",
            "Potential energy stored in a linear spring.",
        )
    if _has_vars(evset, {"m", "g", "h"}) or (_has_vars(evset, {"m", "h"}) and not has_div and ("energy" in tlow or tlow in ("u", "e", "pe"))):
        return _law(
            "Gravitational Potential Energy Law",
            "Classical Mechanics",
            "U = m * g * h",
            "Potential energy near a planetary surface proportional to mass, gravity, and height.",
        )
    if _has_vars(evset, {"rho", "g", "h"}) or (_has_vars(evset, {"g", "h"}) and not has_div and ("press" in tlow or tlow == "p")):
        return _law(
            "Hydrostatic Pressure Law",
            "Fluid Mechanics",
            "P = rho * g * h",
            "Fluid pressure increases linearly with density, gravity, and depth.",
        )

    # Electromagnetism, Optics & Quantum
    if _has_vars(evset, {"q1", "q2", "r"}):
        return _law(
            "Coulomb's Electrostatic Force Law",
            "Electromagnetism",
            "F = k * q1 * q2 / r^2",
            "Inverse-square electrostatic force between two charges.",
        )
    if _has_vars(evset, {"i", "r"}) and len(evset) == 2 and not has_pow2:
        return _law(
            "Ohm's Law",
            "Electromagnetism / Circuits",
            "V = I * R",
            "Voltage proportional to current and electrical resistance.",
        )
    if _has_vars(evset, {"i", "r"}) and len(evset) == 2 and has_pow2:
        return _law(
            "Joule Heating / Electrical Power Law",
            "Electromagnetism / Circuits",
            "P = I^2 * R",
            "Dissipated electrical power scales with current squared times resistance.",
        )
    if _has_vars(evset, {"c", "v"}) and has_pow2 and ("energy" in tlow or tlow in ("u", "e", "y")):
        return _law(
            "Capacitor Stored Energy Law",
            "Electromagnetism / Circuits",
            "U = 0.5 * C * V^2",
            "Electrostatic energy stored in a capacitor.",
        )
    if _has_vars(evset, {"f", "lam"}) and not has_div:
        return _law(
            "Wave Speed Relation",
            "Waves & Optics",
            "v = f * lambda",
            "Wave propagation speed equals frequency times wavelength.",
        )
    if "m" in evset and "v" in evset and ("lam" in tlow or "wavelength" in tlow) and has_div:
        return _law(
            "de Broglie Matter-Wave Law",
            "Quantum Mechanics",
            "lambda = h / (m * v)",
            "Quantum matter wavelength is inversely proportional to momentum.",
        )

    # ------------------------------------------------------------------
    # O(1) Lookup against the 360-law Algebraic Catalog
    # ------------------------------------------------------------------
    if use_catalog and not raw_evset.issubset({"x", "x1", "x2"}):
        index = _get_catalog_index()
        matches = index.get(frozenset(raw_evset)) or index.get(frozenset(evset))
        if matches:
            best = max(
                matches,
                key=lambda cand: _score_catalog_match(
                    cand, tlow, has_div, has_sin_cos, has_exp, has_log, has_sqrt, has_pow2, has_pow3, has_pow4
                ),
            )
            return _law(
                best.name,
                best.category,
                f"{target_name} = {best.equation}",
                f"Matched {best.name} ({best.law_id}) from the COSMOS law catalog.",
            )

    # ------------------------------------------------------------------
    # General Mathematical Law Classification
    # ------------------------------------------------------------------
    if expr is not None:
        if has_sin_cos and has_exp:
            return _law(
                "Damped Harmonic / Oscillatory Wave Law",
                "Mixed Exponential-Trigonometric",
                "y = A * exp(-a*x) * sin(w*x)",
                "Exponentially decaying sinusoidal oscillation.",
            )
        if has_sin_cos and expr.is_polynomial(*expr.free_symbols) is False and len(expr.free_symbols) == 1:
            if expr.has(sp.Pow):
                return _law(
                    "Mixed Nonlinear Polynomial-Trigonometric Law",
                    "Mixed Nonlinear",
                    "y = P(x) + a * sin(x)",
                    "Combined polynomial trend and periodic modulation.",
                )
            return _law(
                "Harmonic / Trigonometric Law",
                "Periodic Function",
                "y = A * sin(w*x + phi)",
                "Purely periodic sinusoidal relationship.",
            )
        if has_exp:
            return _law(
                "Exponential Law (Decay / Growth)",
                "Exponential",
                "y = A * exp(k*x)",
                "Exponential scaling with respect to input.",
            )
        if has_log:
            return _law(
                "Logarithmic Scaling Law",
                "Logarithmic",
                "y = a * ln(x + b)",
                "Logarithmic growth relationship.",
            )
        if has_sqrt:
            return _law(
                "Square-Root / Power-1/2 Law",
                "Radical",
                "y = a * sqrt(x + b)",
                "Sublinear square-root scaling.",
            )
        if has_div:
            return _law(
                "Rational / Inverse Law",
                "Rational Function",
                "y = P(x) / Q(x)",
                "Rational dependence with polynomial denominator.",
            )
        if len(expr.free_symbols) == 1:
            sym = next(iter(expr.free_symbols))
            if expr.is_polynomial(sym):
                deg = sp.degree(expr, sym)
                names = {0: "Constant Law", 1: "Linear Law", 2: "Quadratic Polynomial Law", 3: "Cubic Polynomial Law"}
                return _law(
                    names.get(deg, f"Degree-{deg} Polynomial Law"),
                    "Polynomial",
                    f"Degree-{deg} polynomial in {sym}",
                    f"Polynomial relationship of degree {deg}.",
                )
        if len(expr.free_symbols) > 1:
            return _law(
                "Multivariable Algebraic Law",
                "Multivariable",
                f"{target_name} = f({', '.join(sorted(s.name for s in expr.free_symbols))})",
                "Multi-input algebraic physical/mathematical relationship.",
            )

    return _law(
        "General Symbolic Mathematical Law",
        "Symbolic",
        f"{target_name} = {expression}",
        "Discovered symbolic relationship.",
    )
