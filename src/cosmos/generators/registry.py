"""Trusted equation registry for PROJECT COSMOS."""

from .benchmark_registry import (
    ALGEBRAIC_BENCHMARKS,
    ODE_BENCHMARKS,
    AlgebraicBenchmarkSpec,
    ODEBenchmarkSpec,
    get_algebraic_spec,
    get_ode_spec,
)

__all__ = [
    "ALGEBRAIC_BENCHMARKS",
    "ODE_BENCHMARKS",
    "AlgebraicBenchmarkSpec",
    "ODEBenchmarkSpec",
    "get_algebraic_spec",
    "get_ode_spec",
]
