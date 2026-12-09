"""Variable selection algorithms for PROJECT COSMOS (Phase 16)."""

from .base import SelectionResult
from .lasso_selector import select_with_lasso
from .elasticnet_selector import select_with_elasticnet
from .mutual_information import select_with_mutual_information
from .permutation_importance import select_with_permutation_importance
from .symbolic_selector import select_with_pysr
from .sindy_selector import select_ode_variables_sindy

__all__ = [
    "SelectionResult",
    "select_with_lasso",
    "select_with_elasticnet",
    "select_with_mutual_information",
    "select_with_permutation_importance",
    "select_with_pysr",
    "select_ode_variables_sindy",
]
