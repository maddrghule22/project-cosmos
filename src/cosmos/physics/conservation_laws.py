"""Benchmark conservation-law evaluators."""

from typing import Dict
import numpy as np

from cosmos.validation.conservation import (
    angular_momentum_2d,
    check_conservation,
    check_energy_dissipation,
    oscillator_energy,
    pendulum_energy,
)


def evaluate_benchmark_conservation(
    benchmark_id: str,
    states: np.ndarray,
    params: Dict[str, float],
) -> Dict[str, float | bool]:
    """Evaluate benchmark-appropriate conservation or dissipation behavior."""
    if benchmark_id == "P01_harmonic":
        e = oscillator_energy(states[:, 0], states[:, 1], omega=params["omega"])
        return check_conservation(e)
    if benchmark_id == "P02_damped":
        omega = np.sqrt(params["k"])
        e = oscillator_energy(states[:, 0], states[:, 1], omega=omega)
        return check_energy_dissipation(e)
    if benchmark_id == "P03_projectile":
        return check_conservation(states[:, 2])  # horizontal velocity / momentum per unit mass
    if benchmark_id == "P05_pendulum":
        e = pendulum_energy(states[:, 0], states[:, 1], g=params["g"], L=params["L"])
        return check_conservation(e)
    if benchmark_id == "P06_gravitation":
        lz = angular_momentum_2d(states[:, :2], states[:, 2:])
        return check_conservation(lz)
    return {"conserved": True, "relative_drift": 0.0}
