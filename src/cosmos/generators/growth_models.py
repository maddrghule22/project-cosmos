"""Growth model ODE generators (exponential decay, exponential growth, logistic growth)."""

from typing import Any, Dict
from .oscillators import generate_ode_dataset


def generate_exponential_decay(**kwargs: Any) -> Dict[str, Any]:
    return generate_ode_dataset("O01", **kwargs)


def generate_exponential_growth(**kwargs: Any) -> Dict[str, Any]:
    return generate_ode_dataset("O02", **kwargs)


def generate_logistic_growth(**kwargs: Any) -> Dict[str, Any]:
    return generate_ode_dataset("O05", **kwargs)
