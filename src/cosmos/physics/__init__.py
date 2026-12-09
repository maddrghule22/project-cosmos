"""Physical benchmark systems, units, and conservation laws (P01-P06)."""

from .units import BENCHMARK_UNITS
from .oscillators import simulate_harmonic_oscillator, simulate_damped_oscillator, simulate_pendulum
from .mechanics import simulate_projectile_2d
from .circuits import simulate_rc_discharge
from .gravitation import simulate_central_force_2d
from .conservation_laws import evaluate_benchmark_conservation

__all__ = [
    "BENCHMARK_UNITS",
    "simulate_harmonic_oscillator",
    "simulate_damped_oscillator",
    "simulate_pendulum",
    "simulate_projectile_2d",
    "simulate_rc_discharge",
    "simulate_central_force_2d",
    "evaluate_benchmark_conservation",
]
