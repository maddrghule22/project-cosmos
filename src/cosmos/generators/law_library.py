"""Expanded 400-law library (360 Algebraic/Physics/Math + 40 ODE systems) for PROJECT COSMOS."""

from dataclasses import dataclass
from typing import Callable, Dict, List, Tuple
import numpy as np
import pandas as pd
from scipy.integrate import solve_ivp


@dataclass(frozen=True)
class AlgebraicLawSpec:
    law_id: str
    name: str
    category: str
    equation: str
    variables: List[str]
    domain: Dict[str, Tuple[float, float]]
    unary_operators: List[str]
    func: Callable[[Dict[str, np.ndarray]], np.ndarray]


@dataclass(frozen=True)
class ODELawSpec:
    law_id: str
    name: str
    equation: str
    state_cols: List[str]
    initial_conditions: List[List[float]]
    t_end: float
    rhs: Callable[[float, List[float]], List[float]]


ALGEBRAIC_LAWS: Dict[str, AlgebraicLawSpec] = {
    "L01_linear": AlgebraicLawSpec(
        "L01_linear", "Linear Law", "Polynomial", "3*x + 5", ["x"], {"x": (-5.0, 5.0)}, ["square"],
        lambda d: 3.0 * d["x"] + 5.0,
    ),
    "L02_quadratic": AlgebraicLawSpec(
        "L02_quadratic", "Quadratic Law", "Polynomial", "2*x**2 + 3*x + 1", ["x"], {"x": (-4.0, 4.0)}, ["square"],
        lambda d: 2.0 * d["x"]**2 + 3.0 * d["x"] + 1.0,
    ),
    "L03_cubic": AlgebraicLawSpec(
        "L03_cubic", "Cubic Polynomial", "Polynomial", "0.5*x**3 - 2*x**2 + x + 3", ["x"], {"x": (-3.0, 4.0)}, ["square"],
        lambda d: 0.5 * d["x"]**3 - 2.0 * d["x"]**2 + d["x"] + 3.0,
    ),
    "L04_sine": AlgebraicLawSpec(
        "L04_sine", "Harmonic Sine", "Trigonometric", "sin(x)", ["x"], {"x": (-3.14, 3.14)}, ["sin", "cos"],
        lambda d: np.sin(d["x"]),
    ),
    "L05_damped_wave": AlgebraicLawSpec(
        "L05_damped_wave", "Damped Oscillation", "Mixed", "exp(-0.2*x)*sin(2*x)", ["x"], {"x": (0.0, 6.0)}, ["sin", "cos", "exp"],
        lambda d: np.exp(-0.2 * d["x"]) * np.sin(2.0 * d["x"]),
    ),
    "L06_exp_decay": AlgebraicLawSpec(
        "L06_exp_decay", "Exponential Decay", "Exponential", "exp(-0.5*x)", ["x"], {"x": (0.0, 5.0)}, ["exp"],
        lambda d: np.exp(-0.5 * d["x"]),
    ),
    "L07_rational": AlgebraicLawSpec(
        "L07_rational", "Lorentzian / Rational", "Rational", "1/(x**2 + 1)", ["x"], {"x": (-3.0, 3.0)}, ["square"],
        lambda d: 1.0 / (d["x"]**2 + 1.0),
    ),
    "L08_radical": AlgebraicLawSpec(
        "L08_radical", "Square-Root Law", "Radical", "sqrt(x + 3)", ["x"], {"x": (-2.0, 6.0)}, ["sqrt"],
        lambda d: np.sqrt(d["x"] + 3.0),
    ),
    "L09_logarithm": AlgebraicLawSpec(
        "L09_logarithm", "Logarithmic Law", "Logarithmic", "2*log(x + 2)", ["x"], {"x": (-1.0, 6.0)}, ["log"],
        lambda d: 2.0 * np.log(d["x"] + 2.0),
    ),
    "L10_mixed": AlgebraicLawSpec(
        "L10_mixed", "Mixed Quadratic-Sine", "Mixed", "x**2 + 0.5*sin(x)", ["x"], {"x": (-3.0, 3.0)}, ["square", "sin"],
        lambda d: d["x"]**2 + 0.5 * np.sin(d["x"]),
    ),
    "L11_kinetic_energy": AlgebraicLawSpec(
        "L11_kinetic_energy", "Kinetic Energy (K = 0.5*m*v^2)", "Physics", "0.5*m*v**2", ["m", "v"], {"m": (0.5, 5.0), "v": (0.5, 5.0)}, ["square"],
        lambda d: 0.5 * d["m"] * d["v"]**2,
    ),
    "L12_gravitation": AlgebraicLawSpec(
        "L12_gravitation", "Newtonian Gravity (F = m1*m2/r^2)", "Physics", "m1*m2/r**2", ["m1", "m2", "r"], {"m1": (1.0, 5.0), "m2": (1.0, 5.0), "r": (1.0, 4.0)}, ["square"],
        lambda d: d["m1"] * d["m2"] / (d["r"]**2),
    ),
    "L13_coulomb": AlgebraicLawSpec(
        "L13_coulomb", "Coulomb Electrostatic Force", "Physics", "8.99*q1*q2/r**2", ["q1", "q2", "r"], {"q1": (0.5, 3.0), "q2": (0.5, 3.0), "r": (1.0, 4.0)}, ["square"],
        lambda d: 8.99 * d["q1"] * d["q2"] / (d["r"]**2),
    ),
    "L14_ideal_gas": AlgebraicLawSpec(
        "L14_ideal_gas", "Ideal Gas Law (P = n*T/V)", "Physics", "8.314*n*T/V", ["n", "T", "V"], {"n": (0.5, 3.0), "T": (200.0, 400.0), "V": (1.0, 5.0)}, ["square"],
        lambda d: 8.314 * d["n"] * d["T"] / d["V"],
    ),
    "L15_ohms_law": AlgebraicLawSpec(
        "L15_ohms_law", "Ohm's Law (V = I*R)", "Physics", "I*R", ["I", "R"], {"I": (0.5, 5.0), "R": (1.0, 10.0)}, ["square"],
        lambda d: d["I"] * d["R"],
    ),
    "L16_pendulum_period": AlgebraicLawSpec(
        "L16_pendulum_period", "Pendulum Period (2*pi*sqrt(L/g))", "Physics", "6.2832*sqrt(L/g)", ["L", "g"], {"L": (0.5, 4.0), "g": (5.0, 12.0)}, ["sqrt"],
        lambda d: 2.0 * np.pi * np.sqrt(d["L"] / d["g"]),
    ),
    "L17_escape_velocity": AlgebraicLawSpec(
        "L17_escape_velocity", "Escape Velocity (sqrt(2*M/r))", "Physics", "sqrt(2*M/r)", ["M", "r"], {"M": (1.0, 6.0), "r": (0.5, 4.0)}, ["sqrt"],
        lambda d: np.sqrt(2.0 * d["M"] / d["r"]),
    ),
    "L18_stefan_boltzmann": AlgebraicLawSpec(
        "L18_stefan_boltzmann", "Quartic Radiation (P = A*T^4)", "Physics", "A*T**4", ["A", "T"], {"A": (0.5, 2.0), "T": (1.0, 3.0)}, ["square"],
        lambda d: d["A"] * (d["T"]**4),
    ),
    "L19_hooke_energy": AlgebraicLawSpec(
        "L19_hooke_energy", "Elastic Potential (U = 0.5*k*x^2)", "Physics", "0.5*k*x**2", ["k", "x"], {"k": (1.0, 6.0), "x": (-3.0, 3.0)}, ["square"],
        lambda d: 0.5 * d["k"] * (d["x"]**2),
    ),
    "L20_multivar_poly": AlgebraicLawSpec(
        "L20_multivar_poly", "Multivariable Quadratic", "Multivariable", "x1**2 + 2*x2", ["x1", "x2"], {"x1": (-3.0, 3.0), "x2": (-3.0, 3.0)}, ["square"],
        lambda d: d["x1"]**2 + 2.0 * d["x2"],
    ),
    "L21_hawking_temperature": AlgebraicLawSpec(
        "L21_hawking_temperature", "Hawking Radiation Temperature (T_H ~ 1/M)", "Quantum Gravity / Black Hole", "1.2269e23/mass_kg", ["mass_kg"], {"mass_kg": (1e11, 1e13)}, ["square"],
        lambda d: 1.226901e23 / d["mass_kg"],
    ),
    "L22_hawking_luminosity": AlgebraicLawSpec(
        "L22_hawking_luminosity", "Hawking Radiation Luminosity (P ~ 1/M^2)", "Quantum Gravity / Black Hole", "3.5616e32/mass_kg**2", ["mass_kg"], {"mass_kg": (1e11, 1e13)}, ["square"],
        lambda d: 3.561622e32 / (d["mass_kg"] ** 2),
    ),
    "L23_schwarzschild_radius": AlgebraicLawSpec(
        "L23_schwarzschild_radius", "Schwarzschild Radius (r_s = 2*G*M/c^2)", "General Relativity / Black Hole", "1.4852e-27*mass_kg", ["mass_kg"], {"mass_kg": (1e27, 1e31)}, ["square"],
        lambda d: 1.485232e-27 * d["mass_kg"],
    ),
    "L24_hawking_evaporation_time": AlgebraicLawSpec(
        "L24_hawking_evaporation_time", "Black Hole Evaporation Time (t ~ M^3)", "Quantum Gravity / Black Hole", "2.6654e-24*mass_kg**3", ["mass_kg"], {"mass_kg": (1e11, 1e13)}, ["square"],
        lambda d: 2.665437e-24 * (d["mass_kg"] ** 3),
    ),
    # --- Nanotechnology & Nanoscale Physics (L25 - L31) ---
    "L25_quantum_dot_brus": AlgebraicLawSpec(
        "L25_quantum_dot_brus", "Quantum Dot Bandgap (Brus Equation)", "Nanotechnology", "2.0 + 1.5/R**2 - 0.5/R", ["R"], {"R": (1.0, 6.0)}, ["inv", "square"],
        lambda d: 2.0 + 1.5 / (d["R"] ** 2) - 0.5 / d["R"],
    ),
    "L26_casimir_force": AlgebraicLawSpec(
        "L26_casimir_force", "Casimir Nanoscale Force (F/A ~ -1/d^4)", "Nanotechnology", "-1.0/d**4", ["d"], {"d": (0.8, 3.0)}, ["square"],
        lambda d: -1.0 / (d["d"] ** 4),
    ),
    "L27_lennard_jones": AlgebraicLawSpec(
        "L27_lennard_jones", "Lennard-Jones Interatomic Potential", "Nanotechnology", "4*((1/r)**12 - (1/r)**6)", ["r"], {"r": (1.0, 2.5)}, ["square"],
        lambda d: 4.0 * ((1.0 / d["r"]) ** 12 - (1.0 / d["r"]) ** 6),
    ),
    "L28_gibbs_thomson_nano": AlgebraicLawSpec(
        "L28_gibbs_thomson_nano", "Nanoparticle Melting Point Depression", "Nanotechnology", "1000*(1 - 0.8/d)", ["d"], {"d": (2.0, 20.0)}, ["square"],
        lambda d: 1000.0 * (1.0 - 0.8 / d["d"]),
    ),
    "L29_scherrer_crystallite": AlgebraicLawSpec(
        "L29_scherrer_crystallite", "Scherrer Nanocrystallite Size", "Nanotechnology", "0.9*lam/(beta*cos(theta))", ["lam", "beta", "theta"], {"lam": (0.1, 0.2), "beta": (0.01, 0.05), "theta": (0.1, 0.8)}, ["cos"],
        lambda d: 0.9 * d["lam"] / (d["beta"] * np.cos(d["theta"])),
    ),
    "L30_fowler_nordheim": AlgebraicLawSpec(
        "L30_fowler_nordheim", "Fowler-Nordheim Nanotip Field Emission", "Nanotechnology", "E**2*exp(-2/E)", ["E"], {"E": (0.5, 4.0)}, ["square", "exp"],
        lambda d: (d["E"] ** 2) * np.exp(-2.0 / d["E"]),
    ),
    "L31_knudsen_diffusion": AlgebraicLawSpec(
        "L31_knudsen_diffusion", "Knudsen Nanopore Diffusion", "Nanotechnology", "d_p*sqrt(T/M)/3", ["d_p", "T", "M"], {"d_p": (1.0, 10.0), "T": (200.0, 500.0), "M": (2.0, 44.0)}, ["sqrt"],
        lambda d: d["d_p"] * np.sqrt(d["T"] / d["M"]) / 3.0,
    ),
    # --- Cosmology & Relativistic Astrophysics (L32 - L34) ---
    "L32_relativistic_doppler": AlgebraicLawSpec(
        "L32_relativistic_doppler", "Relativistic Doppler Redshift", "Astrophysics", "sqrt((1 + beta)/(1 - beta)) - 1", ["beta"], {"beta": (0.05, 0.85)}, ["sqrt"],
        lambda d: np.sqrt((1.0 + d["beta"]) / (1.0 - d["beta"])) - 1.0,
    ),
    "L33_friedmann_hubble": AlgebraicLawSpec(
        "L33_friedmann_hubble", "Friedmann Cosmological Expansion", "Astrophysics", "sqrt(rho + lambda_c)", ["rho", "lambda_c"], {"rho": (0.1, 5.0), "lambda_c": (0.1, 2.0)}, ["sqrt"],
        lambda d: np.sqrt(d["rho"] + d["lambda_c"]),
    ),
    "L34_tully_fisher": AlgebraicLawSpec(
        "L34_tully_fisher", "Tully-Fisher Galactic Scaling (L ~ v^4)", "Astrophysics", "0.5*v**4", ["v"], {"v": (1.0, 5.0)}, ["square"],
        lambda d: 0.5 * (d["v"] ** 4),
    ),
}

ODE_LAWS: Dict[str, ODELawSpec] = {
    "D01_exp_decay": ODELawSpec(
        "D01_exp_decay", "Exponential Decay", "dx/dt = -0.5*x", ["x"],
        [[1.0], [2.5], [4.0]], 8.0, lambda t, y: [-0.5 * y[0]],
    ),
    "D02_exp_growth": ODELawSpec(
        "D02_exp_growth", "Exponential Growth", "dx/dt = 0.3*x", ["x"],
        [[0.5], [1.0], [1.5]], 5.0, lambda t, y: [0.3 * y[0]],
    ),
    "D03_harmonic": ODELawSpec(
        "D03_harmonic", "Simple Harmonic Oscillator", "dx/dt = v; dv/dt = -4*x", ["x", "v"],
        [[1.0, 0.0], [0.0, 2.0], [1.5, -1.0]], 10.0, lambda t, y: [y[1], -4.0 * y[0]],
    ),
    "D04_damped": ODELawSpec(
        "D04_damped", "Damped Harmonic Oscillator", "dx/dt = v; dv/dt = -0.4*v - 4*x", ["x", "v"],
        [[1.0, 0.0], [0.0, 2.0], [1.5, -1.0]], 10.0, lambda t, y: [y[1], -0.4 * y[1] - 4.0 * y[0]],
    ),
    "D05_logistic": ODELawSpec(
        "D05_logistic", "Logistic Growth", "dx/dt = x*(1 - x/5)", ["x"],
        [[0.5], [1.5], [3.0]], 10.0, lambda t, y: [y[0] * (1.0 - y[0] / 5.0)],
    ),
    "D06_lotka_volterra": ODELawSpec(
        "D06_lotka_volterra", "Lotka-Volterra Predator-Prey", "dx/dt = 1.0*x - 0.5*x*y; dy/dt = 0.5*x*y - 0.8*y", ["x", "y"],
        [[1.5, 1.0], [2.0, 1.5], [1.0, 2.0]], 12.0, lambda t, y: [1.0 * y[0] - 0.5 * y[0] * y[1], 0.5 * y[0] * y[1] - 0.8 * y[1]],
    ),
    "D07_van_der_pol": ODELawSpec(
        "D07_van_der_pol", "Van der Pol Oscillator", "dx/dt = v; dv/dt = 0.8*(1 - x^2)*v - x", ["x", "v"],
        [[1.0, 0.0], [0.0, 1.5], [-1.5, 0.5]], 12.0, lambda t, y: [y[1], 0.8 * (1.0 - y[0]**2) * y[1] - y[0]],
    ),
    "D08_coupled_linear": ODELawSpec(
        "D08_coupled_linear", "Coupled Linear System", "dx/dt = -0.5*x + y; dy/dt = -x - 0.2*y", ["x", "y"],
        [[1.0, 0.0], [0.0, 1.5], [1.0, -1.0]], 10.0, lambda t, y: [-0.5 * y[0] + y[1], -y[0] - 0.2 * y[1]],
    ),
    "D09_pulsar_spindown": ODELawSpec(
        "D09_pulsar_spindown", "Pulsar Magnetic Dipole Spin-Down", "domega/dt = -0.2*omega^3", ["omega"],
        [[2.0], [3.0], [4.0]], 6.0, lambda t, y: [-0.2 * (y[0] ** 3)],
    ),
}

from .law_catalog_200 import EXTRA_ALGEBRAIC_LAWS, EXTRA_ODE_LAWS  # noqa: E402
from .law_catalog_400 import MORE_ALGEBRAIC_LAWS, MORE_ODE_LAWS  # noqa: E402

ALGEBRAIC_LAWS.update(EXTRA_ALGEBRAIC_LAWS)
ALGEBRAIC_LAWS.update(MORE_ALGEBRAIC_LAWS)
ODE_LAWS.update(EXTRA_ODE_LAWS)
ODE_LAWS.update(MORE_ODE_LAWS)


def sample_algebraic_law(
    law_id: str,
    n_samples: int = 300,
    noise_level: float = 0.02,
    n_dummy: int = 1,
    seed: int = 42,
) -> tuple[pd.DataFrame, AlgebraicLawSpec]:
    spec = ALGEBRAIC_LAWS[law_id]
    rng = np.random.default_rng(seed)
    data = {v: rng.uniform(spec.domain[v][0], spec.domain[v][1], size=n_samples) for v in spec.variables}
    y_clean = np.asarray(spec.func(data), dtype=float)
    sy = max(float(np.std(y_clean)), 1e-8)
    y_obs = y_clean + rng.normal(0.0, noise_level * sy, size=n_samples)
    df = pd.DataFrame(data)
    for i in range(1, n_dummy + 1):
        df[f"dummy_{i}"] = rng.normal(0.0, 1.0, size=n_samples)
    df["y"] = y_obs
    return df, spec


def sample_ode_law(
    law_id: str,
    n_points: int = 250,
    noise_level: float = 0.02,
    seed: int = 42,
) -> tuple[pd.DataFrame, ODELawSpec]:
    spec = ODE_LAWS[law_id]
    rng = np.random.default_rng(seed)
    t_eval = np.linspace(0.0, spec.t_end, n_points)
    frames = []
    for tid, y0 in enumerate(spec.initial_conditions):
        sol = solve_ivp(spec.rhs, (0.0, spec.t_end), y0, t_eval=t_eval, method="DOP853", rtol=1e-9, atol=1e-11)
        row = {"trajectory_id": tid, "time": sol.t}
        for idx, col in enumerate(spec.state_cols):
            arr = sol.y[idx]
            row[col] = arr + rng.normal(0.0, noise_level * max(float(np.std(arr)), 1e-8), size=len(arr))
        frames.append(pd.DataFrame(row))
    return pd.concat(frames, ignore_index=True), spec
