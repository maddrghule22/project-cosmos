"""SINDy / Weak-Form ODE variable and term selector."""

from typing import List
import numpy as np
import pandas as pd

from cosmos.discovery.ode.weak_form import WeakFormODEDiscovery
from .base import SelectionResult


def select_ode_variables_sindy(
    train_df: pd.DataFrame,
    state_cols: List[str],
    true_state_count: int,
    threshold: float = 0.1,
) -> SelectionResult:
    """Fit WeakFormODEDiscovery with extra irrelevant sensor channels and identify active variables."""
    model = WeakFormODEDiscovery(degree=2, threshold=threshold).fit(train_df, state_cols)
    # Inspect active terms in the governing equations of the true states (rows 0..true_state_count-1)
    powers = model.library.powers_
    active_cols = set()
    active_terms = []
    for row_idx in range(true_state_count):
        for term_idx, coef in enumerate(model.coef_matrix_[row_idx]):
            if abs(coef) > 1e-6:
                active_terms.append((state_cols[row_idx], model.feature_names[term_idx], float(coef)))
                for col_idx, p in enumerate(powers[term_idx]):
                    if p > 0:
                        active_cols.add(state_cols[col_idx])

    selected = [c for c in state_cols if c in active_cols]
    return SelectionResult(
        method="weak_sindy_ode",
        selected_variables=selected,
        scores={c: (1.0 if c in active_cols else 0.0) for c in state_cols},
        metadata={"active_terms": active_terms, "coef_matrix": model.coef_matrix_.tolist()},
    )
