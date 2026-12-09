"""Synthetic benchmark generators for PROJECT COSMOS."""

from .benchmark_registry import ALGEBRAIC_BENCHMARKS, ODE_BENCHMARKS, get_algebraic_spec, get_ode_spec
from .algebraic import generate_algebraic_dataset, save_algebraic_dataset
from .oscillators import generate_ode_dataset, save_ode_dataset

__all__ = [
    "ALGEBRAIC_BENCHMARKS",
    "ODE_BENCHMARKS",
    "get_algebraic_spec",
    "get_ode_spec",
    "generate_algebraic_dataset",
    "save_algebraic_dataset",
    "generate_ode_dataset",
    "save_ode_dataset",
]
