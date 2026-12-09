"""Exponential/RC circuit and logistic growth system generators."""

from typing import Any, Dict
from .oscillators import generate_ode_dataset


def generate_rc_decay(**kwargs: Any) -> Dict[str, Any]:
    """Generate O01 exponential decay (RC circuit voltage decay) trajectories."""
    return generate_ode_dataset("O01", **kwargs)


def generate_exponential_growth(**kwargs: Any) -> Dict[str, Any]:
    """Generate O02 exponential growth trajectories."""
    return generate_ode_dataset("O02", **kwargs)


def generate_logistic_growth(**kwargs: Any) -> Dict[str, Any]:
    """Generate O05 logistic growth trajectories."""
    return generate_ode_dataset("O05", **kwargs)
