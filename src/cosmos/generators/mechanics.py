"""Classical mechanics and coupled dynamical system generators."""

from typing import Any, Dict
from .oscillators import generate_ode_dataset


def generate_coupled_linear_system(**kwargs: Any) -> Dict[str, Any]:
    """Generate O06 coupled linear system trajectories."""
    return generate_ode_dataset("O06", **kwargs)


def generate_harmonic_oscillator(**kwargs: Any) -> Dict[str, Any]:
    """Generate O03 simple harmonic oscillator trajectories."""
    return generate_ode_dataset("O03", **kwargs)


def generate_damped_oscillator(**kwargs: Any) -> Dict[str, Any]:
    """Generate O04 damped harmonic oscillator trajectories."""
    return generate_ode_dataset("O04", **kwargs)
