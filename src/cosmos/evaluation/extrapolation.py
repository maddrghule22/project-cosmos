"""Algebraic extrapolation benchmarks and baseline vs symbolic evaluation."""

from typing import Callable, Dict, Tuple
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures
from sklearn.svm import SVR

from .generalization_metrics import compute_generalization_metrics
from .ood_splits import algebraic_ood_split


ALGEBRAIC_OOD_BENCHMARKS: Dict[str, Dict] = {
    "polynomial": {
        "expr": "2*x**2 + 3*x + 1",
        "func": lambda x: 2.0 * x**2 + 3.0 * x + 1.0,
        "train_range": (-2.0, 2.0),
        "ood_range": (-5.0, 5.0),
    },
    "trigonometric": {
        "expr": "sin(x)",
        "func": lambda x: np.sin(x),
        "train_range": (-np.pi, np.pi),
        "ood_range": (-4.0 * np.pi, 4.0 * np.pi),
    },
    "exponential": {
        "expr": "exp(-0.5*x)",
        "func": lambda x: np.exp(-0.5 * x),
        "train_range": (0.0, 3.0),
        "ood_range": (-2.0, 8.0),
    },
    "rational": {
        "expr": "1/(x**2 + 1)",
        "func": lambda x: 1.0 / (x**2 + 1.0),
        "train_range": (-2.0, 2.0),
        "ood_range": (-6.0, 6.0),
    },
}


def make_ml_baselines(seed: int = 42, poly_degree: int = 3) -> Dict[str, object]:
    """Return standard ML baseline estimators for extrapolation comparison."""
    return {
        "LinearRegression": LinearRegression(),
        f"PolyDeg{poly_degree}": make_pipeline(PolynomialFeatures(degree=poly_degree), LinearRegression()),
        "RandomForest": RandomForestRegressor(n_estimators=100, random_state=seed),
        "SVR_RBF": SVR(kernel="rbf", C=10.0, gamma="scale"),
    }


def evaluate_ml_extrapolation(
    func: Callable[[np.ndarray], np.ndarray],
    train_range: Tuple[float, float],
    ood_range: Tuple[float, float],
    n_train: int = 300,
    noise_level: float = 0.0,
    missing_rate: float = 0.0,
    seed: int = 42,
) -> Dict[str, Dict[str, float]]:
    """Fit ML baselines on train_range and evaluate on both ID test and OOD splits."""
    splits = algebraic_ood_split(
        n_train=n_train, n_id_test=200, n_ood_test=300,
        train_range=train_range, ood_range=ood_range, seed=seed,
    )
    rng = np.random.default_rng(seed)
    X_train = splits["X_train"]
    X_id = splits["X_id_test"]
    X_ood = splits["X_ood"]

    y_train_clean = func(X_train.ravel())
    sy = max(float(np.std(y_train_clean)), 1e-8)
    y_train = y_train_clean + rng.normal(0.0, noise_level * sy, size=len(X_train))
    y_id = func(X_id.ravel())
    y_ood = func(X_ood.ravel())

    if missing_rate > 0.0:
        keep = rng.random(len(X_train)) >= missing_rate
        if np.sum(keep) < 10:
            keep[:10] = True
        X_train = X_train[keep]
        y_train = y_train[keep]

    results = {}
    for name, model in make_ml_baselines(seed=seed).items():
        model.fit(X_train, y_train)
        results[name] = compute_generalization_metrics(
            y_train, model.predict(X_train),
            y_id, model.predict(X_id),
            y_ood, model.predict(X_ood),
        )
    return results
