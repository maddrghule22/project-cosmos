"""Standard physical unit mappings for benchmarks P01-P06."""

from cosmos.validation.dimensions import (
    ACCELERATION,
    CAPACITANCE,
    DIMENSIONLESS,
    FORCE,
    LENGTH,
    MASS,
    RESISTANCE,
    TIME,
    VELOCITY,
    VOLTAGE,
    Dimension,
)

BENCHMARK_UNITS: dict[str, dict[str, Dimension]] = {
    "P01_harmonic": {
        "x": LENGTH,
        "v": VELOCITY,
        "a": ACCELERATION,
        "omega": TIME.power(-1),
        "t": TIME,
    },
    "P02_damped": {
        "x": LENGTH,
        "v": VELOCITY,
        "a": ACCELERATION,
        "c": TIME.power(-1),
        "k": TIME.power(-2),
        "t": TIME,
    },
    "P03_projectile": {
        "x": LENGTH,
        "y": LENGTH,
        "vx": VELOCITY,
        "vy": VELOCITY,
        "ax": ACCELERATION,
        "ay": ACCELERATION,
        "g": ACCELERATION,
        "t": TIME,
    },
    "P04_rc_discharge": {
        "V": VOLTAGE,
        "dV_dt": VOLTAGE / TIME,
        "R": RESISTANCE,
        "C": CAPACITANCE,
        "t": TIME,
    },
    "P05_pendulum": {
        "theta": DIMENSIONLESS,
        "omega_ang": TIME.power(-1),
        "alpha_ang": TIME.power(-2),
        "g": ACCELERATION,
        "L": LENGTH,
        "t": TIME,
    },
    "P06_gravitation": {
        "F": FORCE,
        "G": LENGTH.power(3) / (MASS * TIME.power(2)),
        "M": MASS,
        "m": MASS,
        "r": LENGTH,
    },
}
