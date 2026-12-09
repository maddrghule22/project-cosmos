import numpy as np

from cosmos.models.baselines.algebraic import train_models, select_polynomial_degree, extract_model_complexity
from cosmos.models.baselines.metrics import evaluate_regression


def test_all_seven_algebraic_baselines_fit_and_predict():
    rng = np.random.default_rng(42)
    X = rng.uniform(-3.0, 3.0, size=(200, 1))
    y = 2.0 * (X[:, 0] ** 2) + 3.0 * X[:, 0] + 1.0
    models = train_models(X[:150], y[:150], seed=42, poly_degree=2)
    assert len(models) == 7
    poly_rmse = evaluate_regression(y[150:], models["polynomial"].predict(X[150:]))["rmse"]
    assert poly_rmse < 1e-10
    for name, m in models.items():
        comp = extract_model_complexity(name, m)
        assert comp["complexity_value"] > 0


def test_select_polynomial_degree():
    rng = np.random.default_rng(0)
    X = rng.uniform(-3.0, 3.0, size=(200, 1))
    y = 2.0 * (X[:, 0] ** 2) + 3.0 * X[:, 0] + 1.0
    deg = select_polynomial_degree(X[:150], y[:150], X[150:], y[150:])
    assert deg >= 2
