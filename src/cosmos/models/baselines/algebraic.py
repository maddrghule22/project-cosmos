"""Track A: Seven traditional ML baselines for algebraic regression."""

from typing import Any, Dict, List, Optional, Tuple
import numpy as np
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Lasso, LinearRegression, Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures, StandardScaler
from sklearn.svm import SVR

from .metrics import evaluate_regression


def build_models(
    seed: int = 42,
    poly_degree: int = 2,
    impute_missing: bool = False,
) -> Dict[str, Any]:
    """Build all 7 traditional ML baseline pipelines."""
    def _pipe(*steps):
        if impute_missing:
            return make_pipeline(SimpleImputer(strategy="median"), *steps)
        return make_pipeline(*steps)

    return {
        "linear": _pipe(StandardScaler(), LinearRegression()),
        "polynomial": _pipe(
            PolynomialFeatures(degree=poly_degree, include_bias=False),
            StandardScaler(),
            LinearRegression(),
        ),
        "ridge": _pipe(
            PolynomialFeatures(degree=poly_degree, include_bias=False),
            StandardScaler(),
            Ridge(alpha=1.0),
        ),
        "lasso": _pipe(
            PolynomialFeatures(degree=poly_degree, include_bias=False),
            StandardScaler(),
            Lasso(alpha=0.001, max_iter=20000),
        ),
        "random_forest": _pipe(
            RandomForestRegressor(n_estimators=100, max_depth=12, random_state=seed, n_jobs=-1)
        ) if impute_missing else RandomForestRegressor(
            n_estimators=100, max_depth=12, random_state=seed, n_jobs=-1
        ),
        "svr": _pipe(StandardScaler(), SVR(kernel="rbf", C=10.0, epsilon=0.01)),
        "gradient_boosting": _pipe(
            GradientBoostingRegressor(n_estimators=100, max_depth=3, learning_rate=0.05, random_state=seed)
        ) if impute_missing else GradientBoostingRegressor(
            n_estimators=100, max_depth=3, learning_rate=0.05, random_state=seed
        ),
    }


def train_models(
    X_train: np.ndarray,
    y_train: np.ndarray,
    seed: int = 42,
    poly_degree: int = 2,
    impute_missing: bool = False,
) -> Dict[str, Any]:
    """Fit all 7 baseline models on training data."""
    results = {}
    for name, model in build_models(seed=seed, poly_degree=poly_degree, impute_missing=impute_missing).items():
        model.fit(X_train, y_train)
        results[name] = model
    return results


def select_polynomial_degree(
    X_train: np.ndarray,
    y_train: np.ndarray,
    X_val: np.ndarray,
    y_val: np.ndarray,
    degrees: Tuple[int, ...] = (1, 2, 3, 4, 5),
) -> int:
    """Select polynomial degree (1..5) strictly on validation RMSE."""
    best_deg = degrees[0]
    best_rmse = np.inf
    for d in degrees:
        pipe = make_pipeline(PolynomialFeatures(degree=d, include_bias=False), StandardScaler(), LinearRegression())
        pipe.fit(X_train, y_train)
        rmse = evaluate_regression(y_val, pipe.predict(X_val))["rmse"]
        if rmse < best_rmse:
            best_rmse = rmse
            best_deg = d
    return best_deg


def extract_model_complexity(name: str, model: Any, threshold: float = 1e-3) -> Dict[str, Any]:
    """Report model-specific complexity without conflating trees/SVs with symbolic complexity."""
    est = model.steps[-1][1] if hasattr(model, "steps") else model
    if hasattr(est, "coef_"):
        coefs = np.asarray(est.coef_, dtype=float).ravel()
        nnz = int(np.sum(np.abs(coefs) > threshold))
        return {"complexity_type": "nonzero_terms", "complexity_value": nnz, "total_params": int(coefs.size)}
    if hasattr(est, "estimators_"):
        # RandomForest or GradientBoosting
        if isinstance(est, RandomForestRegressor):
            nodes = sum(t.tree_.node_count for t in est.estimators_)
            return {"complexity_type": "total_tree_nodes", "complexity_value": int(nodes), "n_trees": len(est.estimators_)}
        nodes = sum(t.tree_.node_count for t in est.estimators_.ravel())
        return {"complexity_type": "total_tree_nodes", "complexity_value": int(nodes), "n_trees": int(est.estimators_.size)}
    if hasattr(est, "support_"):
        return {"complexity_type": "support_vectors", "complexity_value": int(len(est.support_))}
    return {"complexity_type": "unknown", "complexity_value": -1}
