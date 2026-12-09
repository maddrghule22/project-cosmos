"""Catalog of 160 additional Algebraic/Physics laws and 12 additional ODE systems (200 total with base 28)."""

from typing import Callable, Dict, List, Tuple
import numpy as np

from .law_library import AlgebraicLawSpec, ODELawSpec

_SAFE_NP_NS: Dict[str, object] = {
    "__builtins__": {},
    "np": np,
    "pi": float(np.pi),
    "e": float(np.e),
    "sin": np.sin,
    "cos": np.cos,
    "tan": np.tan,
    "exp": np.exp,
    "log": np.log,
    "sqrt": np.sqrt,
    "abs": np.abs,
    "sinh": np.sinh,
    "cosh": np.cosh,
    "tanh": np.tanh,
    "arcsin": np.arcsin,
    "arccos": np.arccos,
    "arctan": np.arctan,
}


def _make_alg_func(expr: str) -> Callable[[Dict[str, np.ndarray]], np.ndarray]:
    code = compile(expr, "<law_catalog>", "eval")

    def _fn(d: Dict[str, np.ndarray]) -> np.ndarray:
        ns = dict(_SAFE_NP_NS)
        ns.update(d)
        return np.asarray(eval(code, ns, {}), dtype=float)  # noqa: S307

    return _fn


# Format: (law_id, name, category, equation, variables, domain, unary_operators)
_EXTRA_ALGEBRAIC_SPECS: List[
    Tuple[str, str, str, str, List[str], Dict[str, Tuple[float, float]], List[str]]
] = [
    # --- Classical Mechanics & Dynamics (L21 - L55) ---
    ("L21_newton_second", "Newton's Second Law (F = m*a)", "Classical Mechanics", "m*a", ["m", "a"], {"m": (0.5, 10.0), "a": (0.5, 10.0)}, ["square"]),
    ("L22_momentum", "Linear Momentum (p = m*v)", "Classical Mechanics", "m*v", ["m", "v"], {"m": (0.5, 10.0), "v": (0.5, 20.0)}, ["square"]),
    ("L23_impulse", "Mechanical Impulse (J = F*t)", "Classical Mechanics", "F*t", ["F", "t"], {"F": (1.0, 20.0), "t": (0.1, 5.0)}, ["square"]),
    ("L24_work", "Mechanical Work (W = F*d)", "Classical Mechanics", "F*d", ["F", "d"], {"F": (1.0, 20.0), "d": (0.5, 10.0)}, ["square"]),
    ("L25_work_angle", "Directional Work (W = F*d*cos(theta))", "Classical Mechanics", "F*d*cos(theta)", ["F", "d", "theta"], {"F": (1.0, 10.0), "d": (1.0, 10.0), "theta": (0.0, 1.4)}, ["cos"]),
    ("L26_power_mech", "Mechanical Power (P = F*v)", "Classical Mechanics", "F*v", ["F", "v"], {"F": (1.0, 15.0), "v": (0.5, 10.0)}, ["square"]),
    ("L27_gravitational_pe", "Gravitational Potential Energy (U = m*g*h)", "Classical Mechanics", "9.81*m*h", ["m", "h"], {"m": (0.5, 10.0), "h": (0.5, 20.0)}, ["square"]),
    ("L28_centripetal_accel", "Centripetal Acceleration (a = v^2/r)", "Classical Mechanics", "v**2/r", ["v", "r"], {"v": (1.0, 10.0), "r": (0.5, 5.0)}, ["square"]),
    ("L29_centripetal_force", "Centripetal Force (F = m*v^2/r)", "Classical Mechanics", "m*v**2/r", ["m", "v", "r"], {"m": (0.5, 5.0), "v": (1.0, 8.0), "r": (0.5, 5.0)}, ["square"]),
    ("L30_angular_momentum", "Angular Momentum (L = I*omega)", "Classical Mechanics", "I*omega", ["I", "omega"], {"I": (0.5, 6.0), "omega": (0.5, 10.0)}, ["square"]),
    ("L31_rotational_ke", "Rotational Kinetic Energy (K = 0.5*I*omega^2)", "Classical Mechanics", "0.5*I*omega**2", ["I", "omega"], {"I": (0.5, 6.0), "omega": (0.5, 8.0)}, ["square"]),
    ("L32_torque", "Torque (tau = r*F*sin(theta))", "Classical Mechanics", "r*F*sin(theta)", ["r", "F", "theta"], {"r": (0.2, 3.0), "F": (1.0, 15.0), "theta": (0.2, 2.8)}, ["sin"]),
    ("L33_kinematic_disp", "Uniform Acceleration Displacement (x = v0*t + 0.5*a*t^2)", "Classical Mechanics", "v0*t + 0.5*a*t**2", ["v0", "t", "a"], {"v0": (0.0, 5.0), "t": (0.5, 5.0), "a": (0.5, 4.0)}, ["square"]),
    ("L34_kinematic_vel_sq", "Torricelli Kinematic Speed (v^2 = 2*a*d)", "Classical Mechanics", "sqrt(2*a*d)", ["a", "d"], {"a": (0.5, 8.0), "d": (0.5, 10.0)}, ["sqrt"]),
    ("L35_projectile_range", "Projectile Range (R = v^2*sin(2*theta)/g)", "Classical Mechanics", "v**2*sin(2*theta)/9.81", ["v", "theta"], {"v": (2.0, 15.0), "theta": (0.15, 1.35)}, ["square", "sin"]),
    ("L36_projectile_height", "Projectile Max Height (H = (v*sin(theta))^2/(2*g))", "Classical Mechanics", "(v*sin(theta))**2/(2*9.81)", ["v", "theta"], {"v": (2.0, 15.0), "theta": (0.2, 1.4)}, ["square", "sin"]),
    ("L37_friction_force", "Kinetic Friction (f = mu*N)", "Classical Mechanics", "mu*N", ["mu", "N"], {"mu": (0.05, 0.8), "N": (5.0, 50.0)}, ["square"]),
    ("L38_inclined_plane", "Inclined Plane Gravity Component (F = m*g*sin(theta))", "Classical Mechanics", "9.81*m*sin(theta)", ["m", "theta"], {"m": (0.5, 10.0), "theta": (0.1, 1.4)}, ["sin"]),
    ("L39_hooke_force", "Hooke's Spring Force (F = k*x)", "Classical Mechanics", "k*x", ["k", "x"], {"k": (1.0, 20.0), "x": (-3.0, 3.0)}, ["square"]),
    ("L40_spring_freq", "Spring Angular Frequency (omega = sqrt(k/m))", "Classical Mechanics", "sqrt(k/m)", ["k", "m"], {"k": (1.0, 20.0), "m": (0.5, 5.0)}, ["sqrt"]),
    ("L41_orbital_vel", "Circular Orbital Velocity (v = sqrt(G*M/r))", "Astrophysics", "sqrt(M/r)", ["M", "r"], {"M": (1.0, 10.0), "r": (0.5, 5.0)}, ["sqrt"]),
    ("L42_kepler_third", "Kepler's Third Law Period (T = 2*pi*sqrt(a^3/M))", "Astrophysics", "6.2832*sqrt(a**3/M)", ["a", "M"], {"a": (0.5, 4.0), "M": (1.0, 6.0)}, ["sqrt", "square"]),
    ("L43_drag_force", "Aerodynamic Drag Force (F = 0.5*rho*v^2*A)", "Fluid Mechanics", "0.5*rho*v**2*A", ["rho", "v", "A"], {"rho": (0.5, 2.0), "v": (1.0, 10.0), "A": (0.2, 3.0)}, ["square"]),
    ("L44_stokes_drag", "Stokes Viscous Drag (F = 6*pi*eta*r*v)", "Fluid Mechanics", "18.8496*eta*r*v", ["eta", "r", "v"], {"eta": (0.1, 2.0), "r": (0.1, 1.5), "v": (0.5, 5.0)}, ["square"]),
    ("L45_buoyancy", "Archimedes Buoyant Force (F = rho*V*g)", "Fluid Mechanics", "9.81*rho*V", ["rho", "V"], {"rho": (0.5, 2.0), "V": (0.2, 5.0)}, ["square"]),
    ("L46_moment_inertia_disk", "Solid Disk Moment of Inertia (I = 0.5*m*r^2)", "Classical Mechanics", "0.5*m*r**2", ["m", "r"], {"m": (0.5, 8.0), "r": (0.2, 3.0)}, ["square"]),
    ("L47_moment_inertia_sphere", "Solid Sphere Moment of Inertia (I = 0.4*m*r^2)", "Classical Mechanics", "0.4*m*r**2", ["m", "r"], {"m": (0.5, 8.0), "r": (0.2, 3.0)}, ["square"]),
    ("L48_rocket_thrust", "Rocket Thrust Equation (T = m_dot*v_e)", "Aerospace", "m_dot*v_e", ["m_dot", "v_e"], {"m_dot": (0.5, 10.0), "v_e": (10.0, 50.0)}, ["square"]),
    ("L49_tsiolkovsky", "Tsiolkovsky Rocket Delta-v (dv = v_e*log(m0/mf))", "Aerospace", "v_e*log(m0/mf)", ["v_e", "m0", "mf"], {"v_e": (1.0, 5.0), "m0": (3.0, 10.0), "mf": (1.0, 2.5)}, ["log"]),
    ("L50_doppler_sound", "Acoustic Doppler Shift (f = f0*c/(c - vs))", "Acoustics", "f0*343/(343 - vs)", ["f0", "vs"], {"f0": (100.0, 500.0), "vs": (-50.0, 80.0)}, ["square"]),
    ("L51_coriolis_accel", "Coriolis Acceleration Magnitude (a = 2*omega*v)", "Classical Mechanics", "2*omega*v", ["omega", "v"], {"omega": (0.1, 2.0), "v": (1.0, 10.0)}, ["square"]),
    ("L52_angular_ke_rolling", "Rolling Cylinder Total KE (K = 0.75*m*v^2)", "Classical Mechanics", "0.75*m*v**2", ["m", "v"], {"m": (0.5, 6.0), "v": (0.5, 6.0)}, ["square"]),
    ("L53_elastic_modulus", "Young's Modulus Stress (sigma = E*eps)", "Materials", "E_mod*eps", ["E_mod", "eps"], {"E_mod": (1.0, 10.0), "eps": (0.01, 0.2)}, ["square"]),
    ("L54_strain_energy", "Elastic Strain Energy Density (u = 0.5*E*eps^2)", "Materials", "0.5*E_mod*eps**2", ["E_mod", "eps"], {"E_mod": (1.0, 10.0), "eps": (0.05, 0.5)}, ["square"]),
    ("L55_pendulum_freq", "Simple Pendulum Frequency (f = sqrt(g/L)/(2*pi))", "Classical Mechanics", "sqrt(g/L)/6.2832", ["g", "L"], {"g": (5.0, 12.0), "L": (0.5, 4.0)}, ["sqrt"]),

    # --- Electromagnetism & Circuits (L56 - L85) ---
    ("L56_elec_power_iv", "Electrical Power (P = I*V)", "Electromagnetism", "I_curr*V_volt", ["I_curr", "V_volt"], {"I_curr": (0.5, 10.0), "V_volt": (1.0, 24.0)}, ["square"]),
    ("L57_joule_heating", "Joule Heating Power (P = I^2*R)", "Electromagnetism", "I_curr**2*R", ["I_curr", "R"], {"I_curr": (0.5, 5.0), "R": (1.0, 10.0)}, ["square"]),
    ("L58_power_v2_r", "Voltage-Resistance Power (P = V^2/R)", "Electromagnetism", "V_volt**2/R", ["V_volt", "R"], {"V_volt": (1.0, 12.0), "R": (1.0, 10.0)}, ["square"]),
    ("L59_cap_energy", "Capacitor Stored Energy (U = 0.5*C*V^2)", "Electromagnetism", "0.5*C*V_volt**2", ["C", "V_volt"], {"C": (0.2, 5.0), "V_volt": (1.0, 10.0)}, ["square"]),
    ("L60_ind_energy", "Inductor Stored Energy (U = 0.5*L*I^2)", "Electromagnetism", "0.5*L*I_curr**2", ["L", "I_curr"], {"L": (0.2, 5.0), "I_curr": (0.5, 6.0)}, ["square"]),
    ("L61_rc_time", "RC Time Constant (tau = R*C)", "Electromagnetism", "R*C", ["R", "C"], {"R": (1.0, 10.0), "C": (0.1, 3.0)}, ["square"]),
    ("L62_lc_freq", "LC Resonant Frequency (f = 1/(2*pi*sqrt(L*C)))", "Electromagnetism", "1/(6.2832*sqrt(L*C))", ["L", "C"], {"L": (0.5, 4.0), "C": (0.5, 4.0)}, ["sqrt"]),
    ("L63_parallel_res", "Parallel Resistance (Req = R1*R2/(R1 + R2))", "Electromagnetism", "R1*R2/(R1 + R2)", ["R1", "R2"], {"R1": (1.0, 10.0), "R2": (1.0, 10.0)}, ["square"]),
    ("L64_parallel_cap", "Series Capacitance (Ceq = C1*C2/(C1 + C2))", "Electromagnetism", "C1*C2/(C1 + C2)", ["C1", "C2"], {"C1": (1.0, 10.0), "C2": (1.0, 10.0)}, ["square"]),
    ("L65_lorentz_mag", "Magnetic Lorentz Force (F = q*v*B)", "Electromagnetism", "q*v*B", ["q", "v", "B"], {"q": (0.5, 3.0), "v": (1.0, 8.0), "B": (0.5, 4.0)}, ["square"]),
    ("L66_cyclotron_r", "Cyclotron Radius (r = m*v/(q*B))", "Electromagnetism", "m*v/(q*B)", ["m", "v", "q", "B"], {"m": (0.5, 4.0), "v": (1.0, 6.0), "q": (0.5, 3.0), "B": (0.5, 3.0)}, ["square"]),
    ("L67_elec_field_pt", "Point Charge Electric Field (E = 8.99*q/r^2)", "Electromagnetism", "8.99*q/r**2", ["q", "r"], {"q": (0.5, 5.0), "r": (1.0, 4.0)}, ["square"]),
    ("L68_elec_pot_pt", "Point Charge Electric Potential (V = 8.99*q/r)", "Electromagnetism", "8.99*q/r", ["q", "r"], {"q": (0.5, 5.0), "r": (0.5, 5.0)}, ["square"]),
    ("L69_mag_flux", "Magnetic Flux (Phi = B*A*cos(theta))", "Electromagnetism", "B*A*cos(theta)", ["B", "A", "theta"], {"B": (0.5, 4.0), "A": (0.5, 4.0), "theta": (0.0, 1.3)}, ["cos"]),
    ("L70_wire_resistance", "Wire Resistance (R = rho*L/A)", "Electromagnetism", "rho*L/A", ["rho", "L", "A"], {"rho": (0.5, 3.0), "L": (1.0, 10.0), "A": (0.5, 4.0)}, ["square"]),
    ("L71_parallel_plate_cap", "Parallel Plate Capacitance (C = eps*A/d)", "Electromagnetism", "eps*A/d", ["eps", "A", "d"], {"eps": (1.0, 5.0), "A": (1.0, 8.0), "d": (0.5, 4.0)}, ["square"]),
    ("L72_solenoid_b", "Solenoid Magnetic Field (B = mu0*n*I)", "Electromagnetism", "n*I_curr", ["n", "I_curr"], {"n": (1.0, 10.0), "I_curr": (0.5, 5.0)}, ["square"]),
    ("L73_transformer_v", "Ideal Transformer Voltage (V2 = V1*N2/N1)", "Electromagnetism", "V1*N2/N1", ["V1", "N2", "N1"], {"V1": (5.0, 20.0), "N2": (1.0, 8.0), "N1": (1.0, 8.0)}, ["square"]),
    ("L74_rlc_impedance", "RLC Series Impedance (Z = sqrt(R^2 + X^2))", "Electromagnetism", "sqrt(R**2 + X**2)", ["R", "X"], {"R": (1.0, 10.0), "X": (1.0, 10.0)}, ["sqrt", "square"]),
    ("L75_inductive_react", "Inductive Reactance (XL = 2*pi*f*L)", "Electromagnetism", "6.2832*f*L", ["f", "L"], {"f": (1.0, 10.0), "L": (0.2, 3.0)}, ["square"]),
    ("L76_capacitive_react", "Capacitive Reactance (XC = 1/(2*pi*f*C))", "Electromagnetism", "1/(6.2832*f*C)", ["f", "C"], {"f": (0.5, 5.0), "C": (0.2, 3.0)}, ["square"]),
    ("L77_ampere_wire", "Long Wire Magnetic Field (B = 2*I/r)", "Electromagnetism", "2*I_curr/r", ["I_curr", "r"], {"I_curr": (0.5, 8.0), "r": (0.5, 5.0)}, ["square"]),
    ("L78_hall_voltage", "Hall Voltage (VH = I*B/(n*t))", "Electromagnetism", "I_curr*B/(n*t)", ["I_curr", "B", "n", "t"], {"I_curr": (1.0, 5.0), "B": (0.5, 3.0), "n": (1.0, 4.0), "t": (0.5, 2.0)}, ["square"]),
    ("L79_poynting_flux", "EM Energy Density (u = 0.5*eps*E^2)", "Electromagnetism", "0.5*eps*E_f**2", ["eps", "E_f"], {"eps": (1.0, 4.0), "E_f": (0.5, 6.0)}, ["square"]),
    ("L80_drift_velocity", "Electron Drift Current (I = n*A*v_d)", "Electromagnetism", "n*A*v_d", ["n", "A", "v_d"], {"n": (1.0, 5.0), "A": (0.5, 3.0), "v_d": (0.5, 4.0)}, ["square"]),
    ("L81_wheatstone_v", "Voltage Divider Output (Vout = Vin*R2/(R1 + R2))", "Electromagnetism", "Vin*R2/(R1 + R2)", ["Vin", "R1", "R2"], {"Vin": (5.0, 15.0), "R1": (1.0, 10.0), "R2": (1.0, 10.0)}, ["square"]),
    ("L82_biot_savart_loop", "Loop Center Magnetic Field (B = I/(2*r))", "Electromagnetism", "I_curr/(2*r)", ["I_curr", "r"], {"I_curr": (1.0, 10.0), "r": (0.5, 4.0)}, ["square"]),
    ("L83_motional_emf", "Motional EMF (emf = B*L*v)", "Electromagnetism", "B*L*v", ["B", "L", "v"], {"B": (0.5, 4.0), "L": (0.5, 4.0), "v": (1.0, 8.0)}, ["square"]),
    ("L84_rc_charge", "RC Charging Curve (V = V0*(1 - exp(-t/tau)))", "Electromagnetism", "V0*(1 - exp(-t/tau))", ["V0", "t", "tau"], {"V0": (2.0, 12.0), "t": (0.2, 5.0), "tau": (0.5, 3.0)}, ["exp"]),
    ("L85_rc_discharge", "RC Discharging Curve (V = V0*exp(-t/tau))", "Electromagnetism", "V0*exp(-t/tau)", ["V0", "t", "tau"], {"V0": (2.0, 12.0), "t": (0.2, 5.0), "tau": (0.5, 3.0)}, ["exp"]),

    # --- Thermodynamics & Statistical Physics (L86 - L110) ---
    ("L86_boyles_law", "Boyle's Law (P = k/V)", "Thermodynamics", "k/V", ["k", "V"], {"k": (1.0, 10.0), "V": (0.5, 5.0)}, ["square"]),
    ("L87_charles_law", "Charles's Law (V = k*T)", "Thermodynamics", "k*T", ["k", "T"], {"k": (0.1, 2.0), "T": (100.0, 400.0)}, ["square"]),
    ("L88_carnot_eff", "Carnot Efficiency (eta = 1 - Tc/Th)", "Thermodynamics", "1 - Tc/Th", ["Tc", "Th"], {"Tc": (200.0, 350.0), "Th": (400.0, 800.0)}, ["square"]),
    ("L89_heat_capacity", "Sensible Heat (Q = m*c*dT)", "Thermodynamics", "m*c*dT", ["m", "c", "dT"], {"m": (0.5, 5.0), "c": (1.0, 4.2), "dT": (1.0, 50.0)}, ["square"]),
    ("L90_latent_heat", "Latent Heat Phase Change (Q = m*L)", "Thermodynamics", "m*L", ["m", "L"], {"m": (0.5, 5.0), "L": (10.0, 50.0)}, ["square"]),
    ("L91_fourier_conduction", "Fourier Heat Conduction (q = k*A*dT/dx)", "Thermodynamics", "k*A*dT/dx", ["k", "A", "dT", "dx"], {"k": (0.5, 5.0), "A": (0.5, 4.0), "dT": (5.0, 40.0), "dx": (0.5, 3.0)}, ["square"]),
    ("L92_wien_displacement", "Wien's Displacement Law (lam = 2.898/T)", "Thermodynamics", "2.898/T", ["T"], {"T": (0.5, 5.0)}, ["square"]),
    ("L93_thermal_expansion", "Linear Thermal Expansion (dL = alpha*L0*dT)", "Thermodynamics", "alpha*L0*dT", ["alpha", "L0", "dT"], {"alpha": (0.01, 0.1), "L0": (1.0, 10.0), "dT": (5.0, 50.0)}, ["square"]),
    ("L94_ideal_gas_ke", "Mean Kinetic Energy per Molecule (K = 1.5*kB*T)", "Thermodynamics", "1.5*T", ["T"], {"T": (100.0, 500.0)}, ["square"]),
    ("L95_rms_speed", "RMS Gas Speed (v_rms = sqrt(3*R*T/M))", "Thermodynamics", "sqrt(24.942*T/M)", ["T", "M"], {"T": (200.0, 500.0), "M": (1.0, 40.0)}, ["sqrt"]),
    ("L96_entropy_isothermal", "Isothermal Entropy Change (dS = n*R*log(V2/V1))", "Thermodynamics", "8.314*n*log(V2/V1)", ["n", "V2", "V1"], {"n": (0.5, 3.0), "V2": (2.0, 8.0), "V1": (0.5, 1.8)}, ["log"]),
    ("L97_isothermal_work", "Isothermal Gas Work (W = n*R*T*log(V2/V1))", "Thermodynamics", "8.314*n*T*log(V2/V1)", ["n", "T", "V2", "V1"], {"n": (0.5, 2.0), "T": (200.0, 400.0), "V2": (2.0, 6.0), "V1": (0.5, 1.8)}, ["log"]),
    ("L98_barometric", "Barometric Pressure Formula (P = P0*exp(-h/H))", "Thermodynamics", "P0*exp(-h/H)", ["P0", "h", "H"], {"P0": (80.0, 105.0), "h": (0.5, 10.0), "H": (5.0, 10.0)}, ["exp"]),
    ("L99_adiabatic_p", "Adiabatic Expansion Pressure (P = k/V^1.4)", "Thermodynamics", "k/(V*sqrt(V))", ["k", "V"], {"k": (1.0, 10.0), "V": (0.5, 4.0)}, ["sqrt"]),
    ("L100_van_der_waals", "Van der Waals Pressure (P = R*T/(V - b) - a/V^2)", "Thermodynamics", "8.314*T/(V - 0.1) - 0.5/V**2", ["T", "V"], {"T": (200.0, 400.0), "V": (0.5, 5.0)}, ["square"]),
    ("L101_newton_cooling_alg", "Newton Cooling Profile (T = Tenv + dT*exp(-k*t))", "Thermodynamics", "20 + dT*exp(-0.3*t)", ["dT", "t"], {"dT": (10.0, 80.0), "t": (0.0, 8.0)}, ["exp"]),
    ("L102_planck_rayleigh", "Rayleigh-Jeans Spectral Radiance (B = 2*T/lam^4)", "Thermodynamics", "2*T/lam**4", ["T", "lam"], {"T": (100.0, 500.0), "lam": (1.0, 4.0)}, ["square"]),
    ("L103_boltzmann_factor", "Boltzmann Factor (p = exp(-E/T))", "Thermodynamics", "exp(-E_erg/T)", ["E_erg", "T"], {"E_erg": (0.5, 5.0), "T": (1.0, 5.0)}, ["exp"]),
    ("L104_stefan_net", "Net Radiative Heat Transfer (P = A*(Th^4 - Tc^4))", "Thermodynamics", "A*(Th**4 - Tc**4)", ["A", "Th", "Tc"], {"A": (0.5, 2.0), "Th": (2.0, 4.0), "Tc": (1.0, 1.9)}, ["square"]),
    ("L105_otto_eff", "Otto Cycle Efficiency (eta = 1 - 1/r^0.4)", "Thermodynamics", "1 - 1/sqrt(r)", ["r"], {"r": (2.0, 12.0)}, ["sqrt"]),
    ("L106_sound_speed_gas", "Speed of Sound in Ideal Gas (c = sqrt(gamma*R*T/M))", "Acoustics", "sqrt(11.64*T/M)", ["T", "M"], {"T": (200.0, 450.0), "M": (1.0, 30.0)}, ["sqrt"]),
    ("L107_cop_fridge", "Refrigerator COP (COP = Tc/(Th - Tc))", "Thermodynamics", "Tc/(Th - Tc)", ["Tc", "Th"], {"Tc": (220.0, 290.0), "Th": (310.0, 400.0)}, ["square"]),
    ("L108_enthalpy", "Enthalpy Definition (H = U + P*V)", "Thermodynamics", "U + P*V", ["U", "P", "V"], {"U": (10.0, 50.0), "P": (1.0, 5.0), "V": (1.0, 5.0)}, ["square"]),
    ("L109_gibbs_free", "Gibbs Free Energy (G = H - T*S)", "Thermodynamics", "H - T*S", ["H", "T", "S"], {"H": (20.0, 100.0), "T": (200.0, 400.0), "S": (0.01, 0.2)}, ["square"]),
    ("L110_diffusion_rms", "Brownian Diffusion RMS Distance (x = sqrt(2*D*t))", "Statistical Physics", "sqrt(2*D*t)", ["D", "t"], {"D": (0.2, 3.0), "t": (0.5, 10.0)}, ["sqrt"]),

    # --- Optics, Waves & Quantum Physics (L111 - L135) ---
    ("L111_wave_speed", "Wave Speed Relation (v = f*lam)", "Waves & Optics", "f*lam", ["f", "lam"], {"f": (1.0, 10.0), "lam": (0.5, 5.0)}, ["square"]),
    ("L112_photon_energy", "Planck-Einstein Photon Energy (E = h*f)", "Quantum Physics", "6.626*f", ["f"], {"f": (0.5, 10.0)}, ["square"]),
    ("L113_photon_wav", "Photon Energy vs Wavelength (E = h*c/lam)", "Quantum Physics", "12.4/lam", ["lam"], {"lam": (0.5, 5.0)}, ["square"]),
    ("L114_de_broglie", "de Broglie Wavelength (lam = h/(m*v))", "Quantum Physics", "6.626/(m*v)", ["m", "v"], {"m": (0.5, 5.0), "v": (1.0, 8.0)}, ["square"]),
    ("L115_snell_law", "Snell's Refraction Output (sin_t2 = n1*sin(theta1)/n2)", "Waves & Optics", "n1*sin(theta1)/n2", ["n1", "theta1", "n2"], {"n1": (1.0, 1.5), "theta1": (0.1, 0.7), "n2": (1.3, 2.0)}, ["sin"]),
    ("L116_thin_lens", "Thin Lens Image Distance (di = f*do/(do - f))", "Waves & Optics", "f*do/(do - f)", ["f", "do"], {"f": (1.0, 3.0), "do": (4.0, 12.0)}, ["square"]),
    ("L117_magnification", "Lens Magnification (M = -di/do)", "Waves & Optics", "-di/do", ["di", "do"], {"di": (1.0, 10.0), "do": (1.0, 10.0)}, ["square"]),
    ("L118_malus_law", "Malus Polarization Law (I = I0*cos(theta)^2)", "Waves & Optics", "I0*cos(theta)**2", ["I0", "theta"], {"I0": (1.0, 10.0), "theta": (0.0, 1.5)}, ["cos", "square"]),
    ("L119_bragg_law", "Bragg Diffraction Wavelength (lam = 2*d*sin(theta))", "Waves & Optics", "2*d*sin(theta)", ["d", "theta"], {"d": (0.5, 4.0), "theta": (0.1, 1.3)}, ["sin"]),
    ("L120_inverse_sq_light", "Inverse-Square Illumination (I = P/(4*pi*r^2))", "Waves & Optics", "P/(12.5664*r**2)", ["P", "r"], {"P": (10.0, 100.0), "r": (1.0, 5.0)}, ["square"]),
    ("L121_bohr_energy", "Bohr Hydrogen Energy (E = -13.6/n^2)", "Quantum Physics", "-13.6/n**2", ["n"], {"n": (1.0, 6.0)}, ["square"]),
    ("L122_bohr_radius", "Bohr Orbit Radius (r = 0.529*n^2)", "Quantum Physics", "0.529*n**2", ["n"], {"n": (1.0, 6.0)}, ["square"]),
    ("L123_particle_box", "Particle in a 1D Box Energy (E = n^2/L^2)", "Quantum Physics", "n**2/L**2", ["n", "L"], {"n": (1.0, 5.0), "L": (1.0, 4.0)}, ["square"]),
    ("L124_compton_shift", "Compton Wavelength Shift (dl = 2.43*(1 - cos(theta)))", "Quantum Physics", "2.43*(1 - cos(theta))", ["theta"], {"theta": (0.1, 3.0)}, ["cos"]),
    ("L125_lorentz_gamma", "Relativistic Lorentz Factor (gamma = 1/sqrt(1 - beta^2))", "Relativity", "1/sqrt(1 - beta**2)", ["beta"], {"beta": (0.05, 0.9)}, ["sqrt", "square"]),
    ("L126_relativistic_ke", "Relativistic Kinetic Energy Factor (K = m*(1/sqrt(1-beta^2) - 1))", "Relativity", "m*(1/sqrt(1 - beta**2) - 1)", ["m", "beta"], {"m": (0.5, 5.0), "beta": (0.1, 0.85)}, ["sqrt", "square"]),
    ("L127_mass_energy", "Mass-Energy Equivalence Scaled (E = m*c^2)", "Relativity", "m*c**2", ["m", "c"], {"m": (0.5, 5.0), "c": (1.0, 4.0)}, ["square"]),
    ("L128_photoelectric", "Photoelectric Max KE (K = h*f - phi)", "Quantum Physics", "4.136*f - phi", ["f", "phi"], {"f": (2.0, 8.0), "phi": (1.0, 4.0)}, ["square"]),
    ("L129_schwarzschild", "Schwarzschild Radius Scaled (rs = 2*M)", "Relativity", "2*M", ["M"], {"M": (1.0, 20.0)}, ["square"]),
    ("L130_standing_wave", "String Standing Wave Speed (v = sqrt(T/mu))", "Waves & Optics", "sqrt(T/mu)", ["T", "mu"], {"T": (5.0, 50.0), "mu": (0.1, 2.0)}, ["sqrt"]),
    ("L131_beat_freq", "Acoustic Beat Frequency (fb = abs(f1 - f2))", "Acoustics", "abs(f1 - f2)", ["f1", "f2"], {"f1": (10.0, 30.0), "f2": (10.0, 30.0)}, ["square"]),
    ("L132_rayleigh_criterion", "Angular Resolution Limit (theta = 1.22*lam/D)", "Waves & Optics", "1.22*lam/D", ["lam", "D"], {"lam": (0.4, 0.8), "D": (0.5, 5.0)}, ["square"]),
    ("L133_brewster_angle", "Brewster Angle (theta = arctan(n2/n1))", "Waves & Optics", "arctan(n2/n1)", ["n2", "n1"], {"n2": (1.2, 2.5), "n1": (1.0, 1.3)}, ["square"]),
    ("L134_harmonic_energy", "Quantum Harmonic Oscillator Energy (E = w*(n + 0.5))", "Quantum Physics", "w*(n + 0.5)", ["w", "n"], {"w": (1.0, 5.0), "n": (0.0, 6.0)}, ["square"]),
    ("L135_tunneling_prob", "Quantum Tunneling Decay (T = exp(-2*k*L))", "Quantum Physics", "exp(-2*k*L)", ["k", "L"], {"k": (0.2, 1.5), "L": (0.2, 2.0)}, ["exp"]),

    # --- Fluid Mechanics, Chemistry, Biology & Math (L136 - L180) ---
    ("L136_hydrostatic", "Hydrostatic Pressure (P = P0 + rho*g*h)", "Fluid Mechanics", "101.3 + 9.81*rho*h", ["rho", "h"], {"rho": (0.5, 2.0), "h": (0.5, 10.0)}, ["square"]),
    ("L137_torricelli", "Torricelli Efflux Speed (v = sqrt(2*g*h))", "Fluid Mechanics", "sqrt(19.62*h)", ["h"], {"h": (0.2, 10.0)}, ["sqrt"]),
    ("L138_bernoulli_dyn", "Bernoulli Dynamic Pressure (q = 0.5*rho*v^2)", "Fluid Mechanics", "0.5*rho*v**2", ["rho", "v"], {"rho": (0.5, 2.5), "v": (1.0, 10.0)}, ["square"]),
    ("L139_reynolds", "Reynolds Number (Re = rho*v*D/mu)", "Fluid Mechanics", "rho*v*D/mu", ["rho", "v", "D", "mu"], {"rho": (0.8, 2.0), "v": (1.0, 8.0), "D": (0.2, 2.0), "mu": (0.2, 1.5)}, ["square"]),
    ("L140_poiseuille", "Poiseuille Pipe Flow (Q = dP*r^4/L)", "Fluid Mechanics", "dP*r**4/L", ["dP", "r", "L"], {"dP": (1.0, 10.0), "r": (0.5, 2.0), "L": (1.0, 5.0)}, ["square"]),
    ("L141_continuity", "Fluid Continuity Speed (v2 = v1*A1/A2)", "Fluid Mechanics", "v1*A1/A2", ["v1", "A1", "A2"], {"v1": (1.0, 8.0), "A1": (0.5, 4.0), "A2": (0.5, 4.0)}, ["square"]),
    ("L142_mach_number", "Mach Number (M = v/c)", "Fluid Mechanics", "v/c", ["v", "c"], {"v": (50.0, 500.0), "c": (250.0, 350.0)}, ["square"]),
    ("L143_capillary_rise", "Capillary Rise Height (h = 2*gamma/(rho*g*r))", "Fluid Mechanics", "2*gamma/(9.81*rho*r)", ["gamma", "rho", "r"], {"gamma": (0.5, 3.0), "rho": (0.8, 1.5), "r": (0.1, 1.0)}, ["square"]),
    ("L144_arrhenius", "Arrhenius Reaction Rate (k = A*exp(-Ea/(R*T)))", "Chemistry", "A*exp(-Ea/(8.314*T))", ["A", "Ea", "T"], {"A": (1.0, 10.0), "Ea": (500.0, 2000.0), "T": (250.0, 500.0)}, ["exp"]),
    ("L145_beer_lambert", "Beer-Lambert Absorbance (A = eps*c*l)", "Chemistry", "eps*c*l", ["eps", "c", "l"], {"eps": (0.5, 5.0), "c": (0.1, 2.0), "l": (0.5, 3.0)}, ["square"]),
    ("L146_henderson_hasselbalch", "Henderson-Hasselbalch pH (pH = pKa + log(A/HA))", "Chemistry", "pKa + log(A/HA)", ["pKa", "A", "HA"], {"pKa": (3.0, 8.0), "A": (0.5, 5.0), "HA": (0.5, 5.0)}, ["log"]),
    ("L147_nernst", "Nernst Potential Scaled (E = E0 - 0.0257*log(Q))", "Chemistry", "E0 - 0.0257*log(Q)", ["E0", "Q"], {"E0": (0.5, 2.0), "Q": (0.1, 10.0)}, ["log"]),
    ("L148_raoult_law", "Raoult's Vapor Pressure (P = x_a*P0)", "Chemistry", "x_a*P0", ["x_a", "P0"], {"x_a": (0.1, 0.9), "P0": (10.0, 100.0)}, ["square"]),
    ("L149_osmotic_pressure", "Van 't Hoff Osmotic Pressure (Pi = M*R*T)", "Chemistry", "8.314*M*T", ["M", "T"], {"M": (0.1, 2.0), "T": (270.0, 330.0)}, ["square"]),
    ("L150_radioactive_decay", "Radioactive Decay Law (N = N0*exp(-lam*t))", "Nuclear Physics", "N0*exp(-lam*t)", ["N0", "lam", "t"], {"N0": (10.0, 100.0), "lam": (0.1, 1.0), "t": (0.0, 5.0)}, ["exp"]),
    ("L151_half_life", "Half-Life Relation (t_half = 0.6931/lam)", "Nuclear Physics", "0.6931/lam", ["lam"], {"lam": (0.1, 2.0)}, ["square"]),
    ("L152_michaelis_menten", "Michaelis-Menten Enzyme Kinetics (v = Vmax*S/(Km + S))", "Biochemistry", "Vmax*S/(Km + S)", ["Vmax", "S", "Km"], {"Vmax": (2.0, 10.0), "S": (0.2, 8.0), "Km": (0.5, 3.0)}, ["square"]),
    ("L153_hill_equation", "Hill Cooperative Binding (theta = S^2/(Kd + S^2))", "Biochemistry", "S**2/(Kd + S**2)", ["S", "Kd"], {"S": (0.2, 5.0), "Kd": (0.5, 4.0)}, ["square"]),
    ("L154_hardy_weinberg", "Hardy-Weinberg Heterozygotes (H = 2*p*(1 - p))", "Genetics", "2*p*(1 - p)", ["p"], {"p": (0.05, 0.95)}, ["square"]),
    ("L155_allometric_kleiber", "Kleiber Metabolic Scaling (B = a*M^0.75)", "Biology", "a*M/sqrt(sqrt(M))", ["a", "M"], {"a": (1.0, 5.0), "M": (1.0, 16.0)}, ["sqrt"]),
    ("L156_shannon_binary", "Binary Shannon Entropy (H = -p*log(p) - (1-p)*log(1-p))", "Information Theory", "-p*log(p) - (1-p)*log(1-p)", ["p"], {"p": (0.05, 0.95)}, ["log"]),
    ("L157_cobb_douglas", "Cobb-Douglas Production (Y = A*sqrt(K)*sqrt(L))", "Economics", "A*sqrt(K*L)", ["A", "K", "L"], {"A": (1.0, 5.0), "K": (1.0, 10.0), "L": (1.0, 10.0)}, ["sqrt"]),
    ("L158_compound_interest", "Continuous Compounding (A = P*exp(r*t))", "Economics", "P*exp(r*t)", ["P", "r", "t"], {"P": (10.0, 100.0), "r": (0.02, 0.15), "t": (1.0, 10.0)}, ["exp"]),
    ("L159_gaussian_bell", "Gaussian Bell Curve (y = exp(-x^2/2))", "Mathematics", "exp(-x**2/2)", ["x"], {"x": (-3.0, 3.0)}, ["exp", "square"]),
    ("L160_sigmoid", "Logistic Sigmoid Function (y = 1/(1 + exp(-x)))", "Mathematics", "1/(1 + exp(-x))", ["x"], {"x": (-5.0, 5.0)}, ["exp"]),
    ("L161_tanh_act", "Hyperbolic Tangent (y = tanh(x))", "Mathematics", "tanh(x)", ["x"], {"x": (-3.0, 3.0)}, ["exp"]),
    ("L162_softplus", "Softplus Activation (y = log(1 + exp(x)))", "Mathematics", "log(1 + exp(x))", ["x"], {"x": (-3.0, 4.0)}, ["log", "exp"]),
    ("L163_cosh_catenary", "Catenary Curve (y = cosh(x))", "Mathematics", "cosh(x)", ["x"], {"x": (-2.5, 2.5)}, ["exp"]),
    ("L164_sinh_odd", "Hyperbolic Sine (y = sinh(x))", "Mathematics", "sinh(x)", ["x"], {"x": (-2.5, 2.5)}, ["exp"]),
    ("L165_chebyshev_t3", "Chebyshev Polynomial T3 (y = 4*x^3 - 3*x)", "Mathematics", "4*x**3 - 3*x", ["x"], {"x": (-1.0, 1.0)}, ["square"]),
    ("L166_chebyshev_t4", "Chebyshev Polynomial T4 (y = 8*x^4 - 8*x^2 + 1)", "Mathematics", "8*x**4 - 8*x**2 + 1", ["x"], {"x": (-1.0, 1.0)}, ["square"]),
    ("L167_legendre_p2", "Legendre Polynomial P2 (y = 0.5*(3*x^2 - 1))", "Mathematics", "0.5*(3*x**2 - 1)", ["x"], {"x": (-1.0, 1.0)}, ["square"]),
    ("L168_legendre_p3", "Legendre Polynomial P3 (y = 0.5*(5*x^3 - 3*x))", "Mathematics", "0.5*(5*x**3 - 3*x)", ["x"], {"x": (-1.0, 1.0)}, ["square"]),
    ("L169_hermite_h3", "Hermite Polynomial H3 (y = 8*x^3 - 12*x)", "Mathematics", "8*x**3 - 12*x", ["x"], {"x": (-2.0, 2.0)}, ["square"]),
    ("L170_sinc_wave", "Normalized Sinc Wave (y = sin(x)/x)", "Mathematics", "sin(x)/x", ["x"], {"x": (0.2, 8.0)}, ["sin"]),
    ("L171_chirp_wave", "Frequency-Modulated Chirp (y = sin(x^2))", "Signal Processing", "sin(x**2)", ["x"], {"x": (0.0, 3.0)}, ["sin", "square"]),
    ("L172_circle_area", "Circle Area Law (A = pi*r^2)", "Geometry", "3.14159*r**2", ["r"], {"r": (0.5, 5.0)}, ["square"]),
    ("L173_sphere_vol", "Sphere Volume Law (V = 4*pi*r^3/3)", "Geometry", "4.18879*r**3", ["r"], {"r": (0.5, 4.0)}, ["square"]),
    ("L174_cone_vol", "Cone Volume Law (V = pi*r^2*h/3)", "Geometry", "1.0472*r**2*h", ["r", "h"], {"r": (0.5, 4.0), "h": (1.0, 6.0)}, ["square"]),
    ("L175_pythagorean", "Euclidean Hypotenuse (c = sqrt(a^2 + b^2))", "Geometry", "sqrt(a**2 + b**2)", ["a", "b"], {"a": (1.0, 8.0), "b": (1.0, 8.0)}, ["sqrt", "square"]),
    ("L176_heron_norm", "3D Euclidean Norm (r = sqrt(x^2 + y_c^2 + z^2))", "Geometry", "sqrt(x**2 + y_c**2 + z**2)", ["x", "y_c", "z"], {"x": (0.5, 5.0), "y_c": (0.5, 5.0), "z": (0.5, 5.0)}, ["sqrt", "square"]),
    ("L177_bilinear_saddle", "Hyperbolic Saddle Surface (z = x1*x2)", "Multivariable", "x1*x2", ["x1", "x2"], {"x1": (-4.0, 4.0), "x2": (-4.0, 4.0)}, ["square"]),
    ("L178_rosenbrock", "Rosenbrock Banana Function (y = (1-x1)^2 + 10*(x2-x1^2)^2)", "Optimization", "(1 - x1)**2 + 10*(x2 - x1**2)**2", ["x1", "x2"], {"x1": (-1.5, 1.5), "x2": (-1.0, 2.0)}, ["square"]),
    ("L179_himmelblau_part", "Coupled Quartic Potential (y = (x1^2 + x2 - 11)^2)", "Optimization", "(x1**2 + x2 - 11)**2", ["x1", "x2"], {"x1": (-3.0, 3.0), "x2": (-3.0, 3.0)}, ["square"]),
    ("L180_sin_product", "2D Standing Wave (y = sin(x1)*cos(x2))", "Multivariable", "sin(x1)*cos(x2)", ["x1", "x2"], {"x1": (-3.14, 3.14), "x2": (-3.14, 3.14)}, ["sin", "cos"]),
]

EXTRA_ALGEBRAIC_LAWS: Dict[str, AlgebraicLawSpec] = {
    lid: AlgebraicLawSpec(lid, name, cat, eq, vars_, dom, uops, _make_alg_func(eq))
    for lid, name, cat, eq, vars_, dom, uops in _EXTRA_ALGEBRAIC_SPECS
}

EXTRA_ODE_LAWS: Dict[str, ODELawSpec] = {
    "D09_newton_cooling": ODELawSpec(
        "D09_newton_cooling", "Newton's Law of Cooling", "dx/dt = -0.3*(x - 20)", ["x"],
        [[80.0], [50.0], [10.0]], 12.0, lambda t, y: [-0.3 * (y[0] - 20.0)],
    ),
    "D10_duffing_oscillator": ODELawSpec(
        "D10_duffing_oscillator", "Duffing Nonlinear Oscillator", "dx/dt = v; dv/dt = -x - 0.5*x^3 - 0.1*v", ["x", "v"],
        [[1.5, 0.0], [0.0, 1.5], [-1.0, 0.5]], 12.0, lambda t, y: [y[1], -y[0] - 0.5 * y[0]**3 - 0.1 * y[1]],
    ),
    "D11_pendulum_nonlinear": ODELawSpec(
        "D11_pendulum_nonlinear", "Nonlinear Simple Pendulum", "dx/dt = v; dv/dt = -2.0*sin(x)", ["x", "v"],
        [[1.0, 0.0], [2.0, 0.0], [0.5, 1.0]], 10.0, lambda t, y: [y[1], -2.0 * float(np.sin(y[0]))],
    ),
    "D12_rayleigh_oscillator": ODELawSpec(
        "D12_rayleigh_oscillator", "Rayleigh Self-Excited Oscillator", "dx/dt = v; dv/dt = 0.5*(1 - v^2)*v - x", ["x", "v"],
        [[1.0, 0.0], [0.2, 0.5], [-1.0, 0.5]], 12.0, lambda t, y: [y[1], 0.5 * (1.0 - y[1]**2) * y[1] - y[0]],
    ),
    "D13_gompertz_growth": ODELawSpec(
        "D13_gompertz_growth", "Gompertz Growth Model", "dx/dt = -0.4*x*ln(x/10)", ["x"],
        [[0.5], [2.0], [5.0]], 10.0, lambda t, y: [-0.4 * y[0] * float(np.log(max(y[0], 1e-6) / 10.0))],
    ),
    "D14_brusselator": ODELawSpec(
        "D14_brusselator", "Brusselator Chemical Oscillator", "dx/dt = 1 + x^2*y - 2.5*x; dy/dt = 1.5*x - x^2*y", ["x", "y"],
        [[1.0, 1.0], [0.5, 2.0], [2.0, 1.0]], 15.0,
        lambda t, y: [1.0 + (y[0]**2) * y[1] - 2.5 * y[0], 1.5 * y[0] - (y[0]**2) * y[1]],
    ),
    "D15_fitzhugh_nagumo": ODELawSpec(
        "D15_fitzhugh_nagumo", "FitzHugh-Nagumo Neuron Model", "dv/dt = v - v^3/3 - w + 0.5; dw/dt = 0.08*(v + 0.7 - 0.8*w)", ["v", "w"],
        [[-1.0, -0.5], [0.0, 0.0], [1.0, 0.5]], 25.0,
        lambda t, y: [y[0] - (y[0]**3) / 3.0 - y[1] + 0.5, 0.08 * (y[0] + 0.7 - 0.8 * y[1])],
    ),
    "D16_selkov_glycolysis": ODELawSpec(
        "D16_selkov_glycolysis", "Sel'kov Glycolysis Oscillator", "dx/dt = -x + 0.1*y + x^2*y; dy/dt = 0.6 - 0.1*y - x^2*y", ["x", "y"],
        [[0.5, 1.0], [1.2, 0.8], [0.8, 1.5]], 20.0,
        lambda t, y: [-y[0] + 0.1 * y[1] + (y[0]**2) * y[1], 0.6 - 0.1 * y[1] - (y[0]**2) * y[1]],
    ),
    "D17_sir_epidemic": ODELawSpec(
        "D17_sir_epidemic", "SIR Epidemic Dynamics (S-I)", "dS/dt = -0.4*S*I; dI/dt = 0.4*S*I - 0.15*I", ["S", "I"],
        [[0.95, 0.05], [0.90, 0.10], [0.85, 0.15]], 25.0,
        lambda t, y: [-0.4 * y[0] * y[1], 0.4 * y[0] * y[1] - 0.15 * y[1]],
    ),
    "D18_competition_lv": ODELawSpec(
        "D18_competition_lv", "Two-Species Competitive Lotka-Volterra", "dx/dt = x*(1 - 0.5*x - 0.3*y); dy/dt = y*(1 - 0.2*x - 0.6*y)", ["x", "y"],
        [[0.5, 0.5], [2.0, 0.5], [0.5, 2.0]], 12.0,
        lambda t, y: [y[0] * (1.0 - 0.5 * y[0] - 0.3 * y[1]), y[1] * (1.0 - 0.2 * y[0] - 0.6 * y[1])],
    ),
    "D19_lorenz_attractor": ODELawSpec(
        "D19_lorenz_attractor", "Lorenz Chaotic Attractor", "dx/dt = 10*(y-x); dy/dt = x*(28-z)-y; dz/dt = x*y - 2.667*z", ["x", "y", "z"],
        [[1.0, 1.0, 1.0], [-2.0, 1.0, 5.0]], 8.0,
        lambda t, y: [10.0 * (y[1] - y[0]), y[0] * (28.0 - y[2]) - y[1], y[0] * y[1] - (8.0 / 3.0) * y[2]],
    ),
    "D20_rossler_attractor": ODELawSpec(
        "D20_rossler_attractor", "Rossler Chaotic Attractor", "dx/dt = -y - z; dy/dt = x + 0.2*y; dz/dt = 0.2 + z*(x - 5.7)", ["x", "y", "z"],
        [[1.0, 0.0, 0.0], [0.0, 1.0, 0.5]], 15.0,
        lambda t, y: [-y[1] - y[2], y[0] + 0.2 * y[1], 0.2 + y[2] * (y[0] - 5.7)],
    ),
}
