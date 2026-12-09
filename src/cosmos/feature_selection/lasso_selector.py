"""Lasso variable selector with validation-based alpha tuning."""

from typing import List, Tuple
import numpy as np
from sklearn.linear_model import Lasso
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures, StandardScaler

from .base import SelectionResult


def select_with_lasso(
    X_train: np.ndarray,
    y_train: np.ndarray,
    X_val: np.ndarray,
    y_val: np.ndarray,
    feature_names: List[str],
    alphas: Tuple[float, ...] = (0.005, 0.01, 0.05, 0.1, 0.5),
    poly_degree: int = 2,
    coef_threshold: float = 1e-2,
) -> SelectionResult:
    """Select active base variables using validation-tuned Lasso over degree-2 features."""
    best_rmse = float("inf")
    best_model = None
    best_alpha = alphas[0]

    for a in alphas:
        pipe = make_pipeline(
            PolynomialFeatures(degree=poly_degree, include_bias=False),
            StandardScaler(),
            Lasso(alpha=a, max_iter=20000),
        )
        pipe.fit(X_train, y_train)
        pred = pipe.predict(X_val)
        rmse = float(np.sqrt(np.mean((y_val - pred) ** 2)))
        if rmse < best_rmse:
            best_rmse = rmse
            best_model = pipe
            best_alpha = a

    poly = best_model.named_steps["polynomialfeatures"]
    lasso = best_model.named_steps["lasso"]
    powers = poly.powers_  # shape (n_poly_terms, n_base_features)
    var_scores = {v: 0.0 for v in feature_names}
    for term_idx, c in enumerate(lasso.coef_):
        if abs(c) > coef_threshold:
            for col_idx, p in enumerate(powers[term_idx]):
                if p > 0:
                    var_scores[feature_names[col_idx]] += abs(float(c))

    selected = [v for v, sc in var_scores.items() if sc > 0.0]
    return SelectionResult(
        method="lasso",
        selected_variables=selected,
        scores=var_scores,
        metadata={"best_alpha": best_alpha, "val_rmse": best_rmse},
    )
