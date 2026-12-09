"""ODE discovery modules (weak-form, sparse STLSQ, and ensemble)."""

from .weak_form import estimate_decay_constant_weak, WeakFormODEDiscovery
from .sparse_discovery import SparseODEDiscovery, stlsq
from .ensemble import run_ensemble_ode

__all__ = [
    "estimate_decay_constant_weak",
    "WeakFormODEDiscovery",
    "SparseODEDiscovery",
    "stlsq",
    "run_ensemble_ode",
]
