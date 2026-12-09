"""Benchmark physical model specifications (P01-P06)."""

from dataclasses import dataclass
from typing import Dict, List


@dataclass(frozen=True)
class PhysicalModelSpec:
    benchmark_id: str
    name: str
    lhs_symbol: str
    ground_truth_rhs: str
    assumptions: List[str]
    parameter_constraints: Dict[str, Dict[str, float | bool]]
    expected_conservation: str  # "conserved", "dissipative", or "none"


PHYSICAL_MODEL_SPECS: Dict[str, PhysicalModelSpec] = {
    "P01_harmonic": PhysicalModelSpec(
        benchmark_id="P01_harmonic",
        name="Ideal Harmonic Oscillator",
        lhs_symbol="a",
        ground_truth_rhs="-omega**2 * x",
        assumptions=["no damping", "no external forcing", "linear restoring force"],
        parameter_constraints={"omega": {"minimum": 0.0, "strict_min": True}},
        expected_conservation="conserved",
    ),
    "P02_damped": PhysicalModelSpec(
        benchmark_id="P02_damped",
        name="Passive Damped Oscillator",
        lhs_symbol="a",
        ground_truth_rhs="-c*v - k*x",
        assumptions=["passive damping", "linear spring"],
        parameter_constraints={
            "c": {"minimum": 0.0, "strict_min": False},
            "k": {"minimum": 0.0, "strict_min": True},
        },
        expected_conservation="dissipative",
    ),
    "P03_projectile": PhysicalModelSpec(
        benchmark_id="P03_projectile",
        name="Ideal 2D Projectile Motion",
        lhs_symbol="ay",
        ground_truth_rhs="-g",
        assumptions=["no air resistance", "uniform gravity"],
        parameter_constraints={"g": {"minimum": 0.0, "strict_min": True}},
        expected_conservation="conserved",
    ),
    "P04_rc_discharge": PhysicalModelSpec(
        benchmark_id="P04_rc_discharge",
        name="RC Discharging Circuit",
        lhs_symbol="dV_dt",
        ground_truth_rhs="-V / (R * C)",
        assumptions=["passive linear R and C", "no voltage source"],
        parameter_constraints={
            "R": {"minimum": 0.0, "strict_min": True},
            "C": {"minimum": 0.0, "strict_min": True},
        },
        expected_conservation="none",
    ),
    "P05_pendulum": PhysicalModelSpec(
        benchmark_id="P05_pendulum",
        name="Ideal Simple Pendulum",
        lhs_symbol="alpha_ang",
        ground_truth_rhs="-(g / L) * sin(theta)",
        assumptions=["rigid massless rod", "no friction"],
        parameter_constraints={
            "g": {"minimum": 0.0, "strict_min": True},
            "L": {"minimum": 0.0, "strict_min": True},
        },
        expected_conservation="conserved",
    ),
    "P06_gravitation": PhysicalModelSpec(
        benchmark_id="P06_gravitation",
        name="Newtonian Central-Force Gravitation",
        lhs_symbol="F",
        ground_truth_rhs="-G * M * m / r**2",
        assumptions=["point masses", "central force"],
        parameter_constraints={
            "G": {"minimum": 0.0, "strict_min": True},
            "M": {"minimum": 0.0, "strict_min": True},
            "m": {"minimum": 0.0, "strict_min": True},
        },
        expected_conservation="conserved",
    ),
}
