"""Elastic Net variable selector with validation-based hyperparameter tuning."""

from typing import List, Tuple
import numpy as np
from sklearn.linear_model import ElasticNet
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures, StandardScaler

from .base import SelectionResult


def select_with_elasticnet(
    X_train: np.ndarray,
    y_train: np.ndarray,
    X_val: np.ndarray,
    y_val: np.ndarray,
    feature_names: List[str],
    alphas: Tuple[float, ...] = (0.01, 0.05, 0.1, 0.5),
    l1_ratios: Tuple[float, ...] = (0.5, 0.8, 0.95),
    poly_degree: int = 2,
    coef_threshold: float = 1e-2,
) -> SelectionResult:
    """Select active base variables using validation-tuned ElasticNet."""
    best_rmse = float("inf")
    best_model = None
    best_params = {}

    for a in alphas:
        for l1r in l1_ratios:
            pipe = make_pipeline(
                PolynomialFeatures(degree=poly_degree, include_bias=False),
                StandardScaler(),
                ElasticNet(alpha=a, l1_ratio=l1r, max_iter=20000),
            )
            pipe.fit(X_train, y_train)
            pred = pipe.predict(X_val)
            rmse = float(np.sqrt(np.mean((y_val - pred) ** 2)))
            if rmse < best_rmse:
                best_rmse = rmse
                best_model = pipe
                best_params = {"alpha": a, "l1_ratio": l1r}

    poly = best_model.named_steps["polynomialfeatures"]
    enet = best_model.named_steps["elasticnet"]
    powers = poly.powers_
    var_scores = {v: 0.0 for v in feature_names}
    for term_idx, c in enumerate(enet.coef_):
        if abs(c) > coef_threshold:
            for col_idx, p in enumerate(powers[term_idx]):
                if p > 0:
                    var_scores[feature_names[col_idx]] += abs(float(c))

    selected = [v for v, sc in var_scores.items() if sc > 0.0]
    return SelectionResult(
        method="elasticnet",
        selected_variables=selected,
        scores=var_scores,
        metadata={**best_params, "val_rmse": best_rmse},
    )
